# BibiGPT Clone - 快速启动指南

## 🎉 项目已完成！

恭喜！BibiGPT Clone 项目已成功创建，包含所有核心功能。

---

## 📂 项目结构

```
bibigpt-clone/
├── frontend/              # Next.js 前端 (端口 3000)
│   ├── app/
│   │   ├── page.tsx          # 主页面
│   │   └── layout.tsx        # 根布局
│   ├── components/
│   │   └── FileUpload.tsx     # 文件上传组件
│   ├── lib/
│   │   └── api-client.ts       # API 客户端
│   └── package.json
│
├── backend/               # FastAPI 后端 (端口 8000)
│   ├── app/
│   │   ├── api/routes/        # RESTful API
│   │   ├── services/          # 业务逻辑
│   │   │   ├── adapters/      # LLM 适配器
│   │   │   ├── llm_interface.py
│   │   │   ├── llm_service.py
│   │   │   ├── subtitle_extractor.py
│   │   │   ├── summary_service.py
│   │   │   ├── rag_service.py
│   │   │   ├── vector_store_service.py
│   │   │   ├── whisper_service.py
│   │   │   └── export_service.py
│   │   ├── core/             # 配置和日志
│   │   └── scripts/          # 数据库脚本
│   ├── environment.yml        # Conda 环境配置
│   ├── requirements.txt       # Python 依赖
│   └── test_api.py           # API 测试脚本
│
├── docs/
│   └── supabase-init.sql    # 数据库初始化脚本
│
├── install.sh              # Linux/Mac 安装脚本
├── install.bat             # Windows 安装脚本
└── README.md               # 项目文档
```

---

## 🚀 快速启动

### 方式 1：使用安装脚本（推荐）

**Linux/Mac:**
```bash
cd bibigpt-clone
./install.sh
```

**Windows:**
```cmd
cd bibigpt-clone
install.bat
```

### 方式 2：手动安装

#### 1️⃣ 安装后端

```bash
# 创建 conda 环境
cd backend
conda env create -f environment.yml
conda activate bibigpt-clone

# 配置环境变量
cp .env.example .env
# 编辑 .env 文件，填写 API 密钥

# 安装 Python 依赖
pip install -r requirements.txt
```

**依赖安装问题解决：**

如果遇到依赖安装问题，请尝试以下解决方案：

**问题 1：PyYAML 编译失败**
```bash
# 解决方案：使用预编译版本
pip install --no-deps pyyaml
# 或使用 conda 安装
conda install pyyaml -c conda-forge
```

**问题 2：lxml 构建失败**
```bash
# 解决方案：使用 conda 安装
conda install -y lxml -c conda-forge
# 或安装 Microsoft Visual C++ Build Tools
# https://visualstudio.microsoft.com/visual-cpp-build-tools/
```

**问题 3：bilibili-api 依赖冲突**
```bash
# 解决方案：使用 --no-deps 跳过依赖检查
pip install --no-deps bilibili-api
# 然后单独安装依赖
pip install aiohttp beautifulsoup4 lxml urllib3
```

**问题 4：aiohttp 版本冲突**
```bash
# 解决方案：重新安装兼容版本
pip uninstall aiohttp beautifulsoup4 lxml urllib3
pip install "aiohttp>=3.7.4" "beautifulsoup4>=4.9.3" "lxml>=4.6.1" "urllib3>=1.26.3"
```

**问题 5：python-multipart 未安装**
```bash
# 解决方案：安装 python-multipart
pip install python-multipart
# 或
conda install python-multipart
```

**.env 配置示例：**
```bash
# ========== 默认提供商 ==========
DEFAULT_LLM_PROVIDER=deepseek  # 可选：openai, anthropic, groq, together, cohere, mistral, perplexity, openrouter, zhipu, moonshot, baichuan, minimax, stepfun, siliconflow, xinference

# ========== OpenAI (GPT-4) ==========
OPENAI_API_KEY=sk-proj-xxxxxxxxxxxxxxxx
OPENAI_BASE_URL=https://api.openai.com/v1
OPENAI_MODEL=gpt-4o  # 可选：gpt-4o-mini, gpt-4-turbo
OPENAI_MAX_TOKENS=4096
OPENAI_TEMPERATURE=0.3

# ========== Anthropic (Claude) ==========
ANTHROPIC_API_KEY=sk-ant-xxxxxxxxxxxxxxxx
ANTHROPIC_BASE_URL=https://api.anthropic.com
ANTHROPIC_MODEL=claude-sonnet-4-20250514  # 可选：claude-3-5-sonnet
ANTHROPIC_MAX_TOKENS=4096
ANTHROPIC_TEMPERATURE=0.3

# ========== DeepSeek（推荐，性价比最高）==========
DEEPSEEK_API_KEY=sk-xxxxxxxxxxxxxxxx
DEEPSEEK_BASE_URL=https://api.deepseek.com/v1
DEEPSEEK_MODEL=deepseek-chat  # 可选：deepseek-coder
DEEPSEEK_MAX_TOKENS=4096
DEEPSEEK_TEMPERATURE=0.3

# ========== Groq ==========
GROQ_API_KEY=gsk-xxxxxxxxxxxxxxxx
GROQ_BASE_URL=https://api.groq.com/openai/v1
GROQ_MODEL=llama-3.1-70b-versatile  # 可选：llama-3.1-8b
GROQ_MAX_TOKENS=4096
GROQ_TEMPERATURE=0.3

# ========== Together AI ==========
TOGETHER_API_KEY=xxxxxxxxxxxxxxxx
TOGETHER_BASE_URL=https://api.together.xyz/v1
TOGETHER_MODEL=meta-llama/Llama-3.1-70B-Instruct-Turbo
TOGETHER_MAX_TOKENS=4096
TOGETHER_TEMPERATURE=0.3

# ========== Cohere ==========
COHERE_API_KEY=xxxxxxxxxxxxxxxx
COHERE_BASE_URL=https://api.cohere.com/v1
COHERE_MODEL=command-r-plus  # 可选：command-r
COHERE_MAX_TOKENS=4096
COHERE_TEMPERATURE=0.3

# ========== Mistral AI ==========
MISTRAL_API_KEY=xxxxxxxxxxxxxxxx
MISTRAL_BASE_URL=https://api.mistral.ai/v1
MISTRAL_MODEL=mistral-large-latest  # 可选：mistral-medium, mistral-small
MISTRAL_MAX_TOKENS=4096
MISTRAL_TEMPERATURE=0.3

# ========== Perplexity AI ==========
PERPLEXITY_API_KEY=pplx-xxxxxxxxxxxxxxxx
PERPLEXITY_BASE_URL=https://api.perplexity.ai
PERPLEXITY_MODEL=llama-3.1-sonar-small-128k-online
PERPLEXITY_MAX_TOKENS=4096
PERPLEXITY_TEMPERATURE=0.3

# ========== OpenRouter ==========
OPENROUTER_API_KEY=sk-or-xxxxxxxxxxxxxxxx
OPENROUTER_BASE_URL=https://openrouter.ai/api/v1
OPENROUTER_MODEL=openai/gpt-4o  # 支持多种模型
OPENROUTER_MAX_TOKENS=4096
OPENROUTER_TEMPERATURE=0.3

# ========== 智谱 AI ==========
ZHIPU_API_KEY=xxxxxxxxxxxxxxxx
ZHIPU_BASE_URL=https://open.bigmodel.cn/api/paas/v4
ZHIPU_MODEL=glm-4  # 可选：glm-4-flash
ZHIPU_MAX_TOKENS=4096
ZHIPU_TEMPERATURE=0.3

# ========== Moonshot AI ==========
MOONSHOT_API_KEY=sk-xxxxxxxxxxxxxxxx
MOONSHOT_BASE_URL=https://api.moonshot.cn/v1
MOONSHOT_MODEL=moonshot-v1-8k  # 可选：moonshot-v1-32k, moonshot-v1-128k
MOONSHOT_MAX_TOKENS=4096
MOONSHOT_TEMPERATURE=0.3

# ========== 百川智能 ==========
BAICHUAN_API_KEY=sk-xxxxxxxxxxxxxxxx
BAICHUAN_BASE_URL=https://api.baichuan-ai.com/v1
BAICHUAN_MODEL=Baichuan4
BAICHUAN_MAX_TOKENS=4096
BAICHUAN_TEMPERATURE=0.3

# ========== MiniMax ==========
MINIMAX_API_KEY=xxxxxxxxxxxxxxxx
MINIMAX_BASE_URL=https://api.minimax.chat/v1
MINIMAX_MODEL=abab6.5s-chat
MINIMAX_MAX_TOKENS=4096
MINIMAX_TEMPERATURE=0.3

# ========== 阶跃星辰 ==========
STEPFUN_API_KEY=sk-xxxxxxxxxxxxxxxx
STEPFUN_BASE_URL=https://api.stepfun.com/v1
STEPFUN_MODEL=step-1v-32k  # 可选：step-1-200k
STEPFUN_MAX_TOKENS=4096
STEPFUN_TEMPERATURE=0.3

# ========== SiliconFlow ==========
SILICONFLOW_API_KEY=sk-xxxxxxxxxxxxxxxx
SILICONFLOW_BASE_URL=https://api.siliconflow.cn/v1
SILICONFLOW_MODEL=deepseek-ai/DeepSeek-V3  # 可选：meta-llama/Llama-3.1-70B
SILICONFLOW_MAX_TOKENS=4096
SILICONFLOW_TEMPERATURE=0.3

# ========== Xinference（本地部署）==========
XINFERENCE_API_KEY=empty  # 本地部署通常不需要密钥
XINFERENCE_BASE_URL=http://localhost:9997/v1  # Xinference 服务器地址
XINFERENCE_MODEL=qwen2.5-72b-instruct  # 可选：qwen2.5-7b-instruct
XINFERENCE_MAX_TOKENS=4096
XINFERENCE_TEMPERATURE=0.3
```

#### 2️⃣ 初始化数据库（可选）

```bash
# 如果使用 Supabase
python -m app.scripts.init_database

# 或者手动在 Supabase Dashboard 执行 SQL 脚本
# 脚本位置: docs/supabase-init.sql
```

#### 3️⃣ 启动后端

```bash
# 方式 1：直接运行 Python 模块
python -m app

# 方式 2：使用 uvicorn
uvicorn app:app --host 127.0.0.1 --port 8000 --reload

# 方式 3：使用 uvicorn 命令
uvicorn app:app --reload
```

后端将运行在：**http://localhost:8000**

访问 API 文档：**http://localhost:8000/docs**

#### 4️⃣ 安装前端依赖

```bash
cd frontend
npm install
```

#### 5️⃣ 配置前端环境变量

```bash
# 创建 .env.local 文件
echo "NEXT_PUBLIC_API_URL=http://localhost:8000/api" > .env.local
```

#### 6️⃣ 启动前端

```bash
npm run dev
```

前端将运行在：**http://localhost:3000**

---

## 🧪 测试项目

### 运行 API 测试

```bash
cd backend
python test_api.py
```

测试将验证以下端点：
- ✅ 健康检查
- ✅ 支持的平台列表
- ✅ 视频 URL 处理
- ✅ 总结生成
- ✅ AI 对话
- ✅ LLM 设置
- ✅ 成本统计
- ✅ 导出模板
- ✅ Whisper 模型列表

测试结果将保存到：`test_results.json`

---

## 📝 核心功能使用指南

### 1. 输入视频 URL

1. 打开前端应用：http://localhost:3000
2. 在文本框中粘贴视频 URL（支持批量）
3. 支持的平台：
   - YouTube: `https://www.youtube.com/watch?v=...`
   - Bilibili: `https://www.bilibili.com/video/BV...`
   - TikTok: `https://www.tiktok.com/@user/video/...`
   - Twitter: `https://x.com/user/status/...`
4. 点击"一键总结"按钮

### 2. 上传本地文件

1. 点击"上传"标签
2. 拖拽文件到上传区域
3. 支持的格式：mp4, mp3, m4a, wav, flac, aac 等
4. 等待上传完成

### 3. 生成 AI 总结

总结类型包括：
- 💡 一句话总结
- 📝 大纲笔记（带时间戳）
- 🧠 思维导图（Mermaid 格式）
- 🔑 关键词提取
- 😀 Emoji 摘要

### 4. AI 视频问答

1. 进入对话界面
2. 输入问题，例如："视频中的第二个观点是什么？"
3. AI 将基于视频内容回答
4. 支持多轮对话

### 5. 导出总结

支持的格式：
- Markdown (.md)
- PDF (.pdf)
- PNG（思维导图图片）
- JSON (.json)

---

## 🔧 配置 LLM API

### OpenAI (GPT-4)

获取 API 密钥：https://platform.openai.com/api-keys

```bash
OPENAI_API_KEY=sk-...
OPENAI_MODEL=gpt-4o  # 或 gpt-4-turbo
```

### Anthropic (Claude)

获取 API 密钥：https://console.anthropic.com/

```bash
ANTHROPIC_API_KEY=sk-ant-...
ANTHROPIC_MODEL=claude-sonnet-4-20250514  # 或 claude-3-5-sonnet
```

### DeepSeek

获取 API 密钥：https://platform.deepseek.com/

```bash
DEEPSEEK_API_KEY=sk-...
DEEPSEEK_MODEL=deepseek-chat
```

### 切换默认提供商

```bash
DEFAULT_LLM_PROVIDER=deepseek  # 或 openai/anthropic
```

---

## 💰 成本优化建议

1. **使用字幕优先策略**
   - 有字幕的视频成本接近 $0
   - Whisper ASR 成本约为 $0.006/分钟

2. **选择性价比高的模型**
   - DeepSeek: ~$0.001/1K tokens（最便宜）
   - Claude 3.5: ~$0.003/1K tokens
   - GPT-4: ~$0.03/1K tokens

3. **启用缓存**
   - 缓存字幕提取结果
   - 缓存 LLM 响应
   - 缓存向量检索结果

4. **批量处理**
   - 合并多个请求减少 API 调用次数

---

## 🛠️ 开发指南

### 添加新的 LLM 提供商

1. 在 `backend/app/services/adapters/` 创建新适配器
2. 继承 `LLMInterface` 抽象类
3. 实现 `chat()` 和 `get_embedding()` 方法
4. 在 `llm_service.py` 中注册

### 添加新的视频平台

1. 在 `subtitle_extractor.py` 中添加平台识别逻辑
2. 实现 `_extract_<platform>` 方法
3. 添加到平台列表

### 添加新的导出格式

1. 在 `export_service.py` 中实现新的导出方法
2. 在 `export.py` 路由中添加端点
3. 在前端添加导出按钮

---

## 🐛 常见问题

### Q1: 如何获取 API 密钥？

**OpenAI**: https://platform.openai.com/api-keys
**Anthropic**: https://console.anthropic.com/
**DeepSeek**: https://platform.deepseek.com/

### Q2: 为什么字幕提取失败？

- 确保视频有字幕（CC 字幕或手动上传）
- 某些平台需要登录才能获取字幕
- 检查网络连接

### Q3: Whisper 处理很慢怎么办？

- 使用更小的模型（base 或 small）
- 使用 GPU 加速（设置 `WHISPER_DEVICE=cuda`）
- 先提取字幕，避免 ASR

### Q4: 如何部署到生产环境？

**前端（Vercel）:**
```bash
cd frontend
vercel
```

**后端（Railway）:**
```bash
cd backend
railway up
```

**自托管（Docker）:**
```bash
docker-compose up
```

---

## 📚 技术文档

- [FastAPI 文档](https://fastapi.tiangolo.com/)
- [Next.js 文档](https://nextjs.org/docs)
- [Supabase 文档](https://supabase.com/docs)
- [Chroma 文档](https://docs.trychroma.com/)

---

## 🎊 下一步

1. ✅ 配置 API 密钥
2. ✅ 启动后端和前端
3. ✅ 测试核心功能
4. ✅ 开始使用！

---

## 📞 支持

如有问题，请查看：
- 项目文档：`README.md`
- API 文档：`http://localhost:8000/docs`
- 测试结果：`backend/test_results.json`

---

**享受使用 BibiGPT Clone！** 🎉
