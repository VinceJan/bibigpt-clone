"""
性能优化模块
包含缓存、异步处理、错误重试等功能
"""
import asyncio
import hashlib
import json
from typing import Optional, Callable, Any, TypeVar, Dict
from functools import wraps
from tenacity import (
    retry,
    stop_after_attempt,
    wait_exponential,
    retry_if_exception_type,
)
import logging
from pathlib import Path
import aiofiles

logger = logging.getLogger(__name__)

# 泛型类型变量
T = TypeVar('T')


# =====================================================
# 1. 缓存装饰器
# =====================================================

class SimpleCache:
    """简单的内存缓存"""

    def __init__(self, max_size: int = 1000, ttl: int = 3600):
        self.cache: Dict[str, tuple[Any, float]] = {}
        self.max_size = max_size
        self.ttl = ttl

    def _is_expired(self, timestamp: float) -> bool:
        """检查缓存是否过期"""
        return (asyncio.get_event_loop().time() - timestamp) > self.ttl

    def get(self, key: str) -> Optional[Any]:
        """获取缓存"""
        if key in self.cache:
            value, timestamp = self.cache[key]
            if not self._is_expired(timestamp):
                return value
            else:
                # 删除过期缓存
                del self.cache[key]
        return None

    def set(self, key: str, value: Any):
        """设置缓存"""
        self.cache[key] = (value, asyncio.get_event_loop().time())

        # 检查缓存大小
        if len(self.cache) > self.max_size:
            # 删除最旧的 10% 缓存
            keys_to_remove = sorted(
                self.cache.keys(),
                key=lambda k: self.cache[k][1]
            )[:int(self.max_size * 0.1)]
            for k in keys_to_remove:
                del self.cache[k]

    def clear(self):
        """清除所有缓存"""
        self.cache.clear()

    def get_stats(self) -> Dict:
        """获取缓存统计"""
        return {
            "size": len(self.cache),
            "max_size": self.max_size,
            "ttl": self.ttl,
        }


# 全局缓存实例
_transcript_cache = SimpleCache(max_size=100, ttl=7200)  # 字幕缓存，2 小时
_summary_cache = SimpleCache(max_size=500, ttl=3600)   # 总结缓存，1 小时
_llm_response_cache = SimpleCache(max_size=1000, ttl=1800)  # LLM 响应缓存，30 分钟


def cache_response(cache: SimpleCache, ttl: int = None):
    """
    响应缓存装饰器

    Args:
        cache: 缓存实例
        ttl: 缓存生存时间（秒），None 表示使用缓存默认值
    """
    def decorator(func: Callable[..., T]) -> Callable[..., T]:
        @wraps(func)
        async def wrapper(*args, **kwargs) -> T:
            # 生成缓存键
            cache_key = _generate_cache_key(func.__name__, args, kwargs)

            # 尝试从缓存获取
            cached_value = cache.get(cache_key)
            if cached_value is not None:
                logger.info(f"缓存命中: {func.__name__}")
                return cached_value

            # 执行函数
            result = await func(*args, **kwargs)

            # 存入缓存
            cache.set(cache_key, result)
            logger.info(f"缓存更新: {func.__name__}")

            return result

        return wrapper
    return decorator


def _generate_cache_key(func_name: str, args: tuple, kwargs: dict) -> str:
    """生成缓存键"""
    # 简化缓存键生成
    key_parts = [func_name]
    for arg in args:
        if isinstance(arg, (str, int, float, bool)):
            key_parts.append(str(arg))
        else:
            key_parts.append(hashlib.md5(str(arg).encode()).hexdigest()[:8])

    for k, v in sorted(kwargs.items()):
        key_parts.append(f"{k}={v}")

    return ":".join(key_parts)


# =====================================================
# 2. 文件缓存装饰器（持久化缓存）
# =====================================================

class FileCache:
    """文件系统缓存"""

    def __init__(self, cache_dir: str = "cache"):
        self.cache_dir = Path(cache_dir)
        self.cache_dir.mkdir(exist_ok=True)

    def get(self, key: str) -> Optional[Any]:
        """从文件读取缓存"""
        cache_file = self.cache_dir / f"{key}.json"

        if not cache_file.exists():
            return None

        try:
            with open(cache_file, 'r', encoding='utf-8') as f:
                data = json.load(f)

            # 检查 TTL
            if data.get('expires_at', 0) > asyncio.get_event_loop().time():
                return data.get('value')

            # 清除过期文件
            cache_file.unlink()
            return None

        except Exception as e:
            logger.error(f"读取缓存失败: {key}, {str(e)}")
            return None

    def set(self, key: str, value: Any, ttl: int = 3600):
        """写入文件缓存"""
        cache_file = self.cache_dir / f"{key}.json"

        data = {
            'value': value,
            'expires_at': asyncio.get_event_loop().time() + ttl,
            'created_at': asyncio.get_event_loop().time(),
        }

        try:
            with open(cache_file, 'w', encoding='utf-8') as f:
                json.dump(data, f, ensure_ascii=False)

        except Exception as e:
            logger.error(f"写入缓存失败: {key}, {str(e)}")

    def clear(self):
        """清除所有缓存文件"""
        for file in self.cache_dir.glob("*.json"):
            file.unlink()

    def get_stats(self) -> Dict:
        """获取缓存统计"""
        files = list(self.cache_dir.glob("*.json"))
        return {
            "cache_dir": str(self.cache_dir),
            "file_count": len(files),
            "total_size": sum(f.stat().st_size for f in files),
        }


def file_cache(cache_dir: str = "cache", ttl: int = 3600):
    """
    文件缓存装饰器

    Args:
        cache_dir: 缓存目录
        ttl: 缓存生存时间（秒）
    """
    cache = FileCache(cache_dir)

    def decorator(func: Callable[..., T]) -> Callable[..., T]:
        @wraps(func)
        async def wrapper(*args, **kwargs) -> T:
            # 生成缓存键
            cache_key = _generate_cache_key(func.__name__, args, kwargs)

            # 尝试从缓存获取
            cached_value = cache.get(cache_key)
            if cached_value is not None:
                logger.info(f"文件缓存命中: {func.__name__}")
                return cached_value

            # 执行函数
            result = await func(*args, **kwargs)

            # 存入缓存
            cache.set(cache_key, result, ttl=ttl)
            logger.info(f"文件缓存更新: {func.__name__}")

            return result

        return wrapper
    return decorator


# =====================================================
# 3. 重试装饰器
# =====================================================

def retry_with_backoff(
    max_attempts: int = 3,
    base_delay: float = 1.0,
    max_delay: float = 10.0,
    exceptions: tuple = (Exception,),
):
    """
    带指数退避的重试装饰器

    Args:
        max_attempts: 最大尝试次数
        base_delay: 基础延迟（秒）
        max_delay: 最大延迟（秒）
        exceptions: 需要重试的异常类型
    """
    def decorator(func: Callable[..., T]) -> Callable[..., T]:
        @retry(
            stop=stop_after_attempt(max_attempts),
            wait=wait_exponential(multiplier=2, min=base_delay, max=max_delay),
            retry=retry_if_exception_type(exceptions),
            before_sleep=lambda retry_state: logger.warning(
                f"重试 {retry_state.attempt_number}/{max_attempts}: {func.__name__}"
            ),
        )
        @wraps(func)
        async def wrapper(*args, **kwargs) -> T:
            return await func(*args, **kwargs)

        return wrapper
    return decorator


# =====================================================
# 4. 异步批处理
# =====================================================

async def process_batch(
    items: list[Any],
    process_func: Callable[[Any], T],
    batch_size: int = 10,
    show_progress: bool = False
) -> list[T]:
    """
    异步批处理

    Args:
        items: 要处理的项目列表
        process_func: 处理函数（异步）
        batch_size: 每批处理的项目数
        show_progress: 是否显示进度

    Returns:
        处理结果列表
    """
    results = []

    total_batches = (len(items) + batch_size - 1) // batch_size

    for i in range(0, len(items), batch_size):
        batch = items[i:i + batch_size]
        batch_num = i // batch_size + 1

        if show_progress:
            logger.info(f"处理批次 {batch_num}/{total_batches} ({len(batch)} 个项目)")

        # 并行处理当前批次
        batch_results = await asyncio.gather(
            *[process_func(item) for item in batch],
            return_exceptions=True
        )

        # 过滤错误并收集结果
        for j, result in enumerate(batch_results):
            if isinstance(result, Exception):
                logger.error(f"处理失败: {items[i + j]}, {str(result)}")
            else:
                results.append(result)

        if show_progress:
            logger.info(f"批次 {batch_num}/{total_batches} 完成，已处理 {len(results)}/{len(items)} 个项目")

    return results


# =====================================================
# 5. 速率限制
# =====================================================

class RateLimiter:
    """速率限制器"""

    def __init__(self, max_calls: int, time_window: float = 60.0):
        self.max_calls = max_calls
        self.time_window = time_window
        self.calls: list[float] = []

    async def acquire(self, block: bool = True) -> bool:
        """
        获取调用许可

        Args:
            block: 是否阻塞等待

        Returns:
            是否成功获取许可
        """
        now = asyncio.get_event_loop().time()

        # 清除过期的调用记录
        self.calls = [call_time for call_time in self.calls if now - call_time < self.time_window]

        # 检查是否超过限制
        if len(self.calls) < self.max_calls:
            self.calls.append(now)
            return True

        if not block:
            return False

        # 计算等待时间
        oldest_call = self.calls[0]
        wait_time = self.time_window - (now - oldest_call) + 0.1

        logger.warning(f"速率限制：等待 {wait_time:.2f} 秒")
        await asyncio.sleep(wait_time)

        # 重新尝试
        return await self.acquire(block=True)

    def get_stats(self) -> Dict:
        """获取速率限制统计"""
        now = asyncio.get_event_loop().time()
        recent_calls = len([call_time for call_time in self.calls if now - call_time < self.time_window])

        return {
            "max_calls": self.max_calls,
            "time_window": self.time_window,
            "recent_calls": recent_calls,
            "remaining": self.max_calls - recent_calls,
        }


def rate_limit(max_calls: int, time_window: float = 60.0):
    """
    速率限制装饰器

    Args:
        max_calls: 时间窗口内最大调用次数
        time_window: 时间窗口（秒）
    """
    limiter = RateLimiter(max_calls, time_window)

    def decorator(func: Callable[..., T]) -> Callable[..., T]:
        @wraps(func)
        async def wrapper(*args, **kwargs) -> T:
            await limiter.acquire()
            return await func(*args, **kwargs)

        return wrapper
    return decorator


# =====================================================
# 6. 错误处理和日志
# =====================================================

class ErrorTracker:
    """错误追踪器"""

    def __init__(self):
        self.errors: list[Dict] = []

    def track(self, error: Exception, context: Optional[Dict] = None):
        """追踪错误"""
        error_info = {
            "type": type(error).__name__,
            "message": str(error),
            "context": context,
            "timestamp": asyncio.get_event_loop().time(),
        }
        self.errors.append(error_info)
        logger.error(f"错误追踪: {error_info}")

    def get_recent_errors(self, limit: int = 10) -> list[Dict]:
        """获取最近的错误"""
        return self.errors[-limit:]

    def get_error_stats(self) -> Dict:
        """获取错误统计"""
        error_types = {}
        for error in self.errors:
            error_type = error["type"]
            error_types[error_type] = error_types.get(error_type, 0) + 1

        return {
            "total_errors": len(self.errors),
            "error_types": error_types,
            "recent_errors": self.get_recent_errors(),
        }


# 全局错误追踪器
error_tracker = ErrorTracker()


def handle_errors(func: Callable[..., T]) -> Callable[..., T]:
    """
    错误处理装饰器

    Args:
        func: 要装饰的函数
    """
    @wraps(func)
    async def wrapper(*args, **kwargs) -> T:
        try:
            return await func(*args, **kwargs)
        except Exception as e:
            error_tracker.track(e, {"function": func.__name__})
            raise

    return wrapper


# =====================================================
# 7. 性能监控
# =====================================================

class PerformanceMonitor:
    """性能监控器"""

    def __init__(self):
        self.metrics: Dict[str, list[float]] = {}

    def record(self, name: str, duration: float):
        """记录性能指标"""
        if name not in self.metrics:
            self.metrics[name] = []

        self.metrics[name].append(duration)

        # 只保留最近 100 条记录
        if len(self.metrics[name]) > 100:
            self.metrics[name] = self.metrics[name][-100:]

    def get_stats(self, name: str) -> Optional[Dict]:
        """获取性能统计"""
        if name not in self.metrics or not self.metrics[name]:
            return None

        durations = self.metrics[name]

        return {
            "name": name,
            "count": len(durations),
            "min": min(durations),
            "max": max(durations),
            "avg": sum(durations) / len(durations),
            "median": sorted(durations)[len(durations) // 2],
        }


def monitor_performance(func: Callable[..., T]) -> Callable[..., T]:
    """
    性能监控装饰器

    Args:
        func: 要装饰的函数
    """
    monitor = PerformanceMonitor()

    @wraps(func)
    async def wrapper(*args, **kwargs) -> T:
        import time
        start_time = time.perf_counter()

        result = await func(*args, **kwargs)

        duration = time.perf_counter() - start_time
        monitor.record(func.__name__, duration)

        if duration > 5.0:
            logger.warning(f"性能警告: {func.__name__} 耗时 {duration:.2f} 秒")

        return result

    return wrapper
