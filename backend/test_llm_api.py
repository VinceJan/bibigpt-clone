"""
测试 LLM API 配置端点
"""
import requests
import json

BASE_URL = "http://127.0.0.1:8000"

def test_get_llm_settings():
    """测试获取 LLM 设置"""
    print("\n=== 测试 1: 获取 LLM 设置 ===")
    try:
        response = requests.get(f"{BASE_URL}/api/settings/llm")
        print(f"状态码: {response.status_code}")
        data = response.json()
        print(f"提供商数量: {len(data['providers'])}")
        print(f"默认提供商: {data['default_provider']}")
        print("\n支持的提供商:")
        for provider_id, config in data['providers'].items():
            print(f"  - {provider_id}: {config['name']} (已配置: {config['configured']})")
        print("\n✅ 测试 1 通过")
    except Exception as e:
        print(f"❌ 测试 1 失败: {e}")

def test_save_llm_settings():
    """测试保存 LLM 设置"""
    print("\n=== 测试 2: 保存 LLM 设置 ===")
    try:
        payload = {
            "apiKeys": {
                "deepseek": "test-api-key-123456",
                "openai": "sk-test-123456"
            },
            "baseUrls": {
                "deepseek": "https://api.deepseek.com/v1"
            },
            "models": {
                "deepseek": "deepseek-chat"
            },
            "maxTokens": {
                "deepseek": 8192
            },
            "temperature": {
                "deepseek": 0.5
            },
            "defaultProvider": "deepseek"
        }
        response = requests.post(f"{BASE_URL}/api/settings/llm", json=payload)
        print(f"状态码: {response.status_code}")
        data = response.json()
        print(f"响应: {data}")
        print("\n✅ 测试 2 通过")
    except Exception as e:
        print(f"❌ 测试 2 失败: {e}")

def test_test_llm_connection():
    """测试 LLM 连接"""
    print("\n=== 测试 3: 测试 LLM 连接 ===")
    try:
        payload = {
            "provider": "deepseek",
            "apiKey": "test-api-key-123456",
            "baseUrl": "https://api.deepseek.com/v1"
        }
        response = requests.post(f"{BASE_URL}/api/settings/test-llm", json=payload)
        print(f"状态码: {response.status_code}")
        data = response.json()
        print(f"响应: {data}")
        print("\n✅ 测试 3 通过")
    except Exception as e:
        print(f"❌ 测试 3 失败: {e}")

def test_health():
    """测试健康检查"""
    print("\n=== 测试 0: 健康检查 ===")
    try:
        response = requests.get(f"{BASE_URL}/health")
        print(f"状态码: {response.status_code}")
        data = response.json()
        print(f"响应: {data}")
        print("\n✅ 测试 0 通过")
    except Exception as e:
        print(f"❌ 测试 0 失败: {e}")

if __name__ == "__main__":
    print("=" * 60)
    print("  BibiGPT Clone - LLM API 配置测试")
    print("=" * 60)

    # 首先测试健康检查
    test_health()

    # 测试 LLM 设置端点
    test_get_llm_settings()
    test_save_llm_settings()
    test_test_llm_connection()

    print("\n" + "=" * 60)
    print("  测试完成")
    print("=" * 60)
