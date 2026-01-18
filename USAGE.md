# BibiGPT Clone - 使用指南

## 已完成功能状态

### ✅ 已完成的核心功能
- ✅ 1. 前端页面颜色对比度问题（文字颜色改为 `text-gray-800`，背景改为 `bg-white`）
- ✅ 2. 按钮点击无反应问题（添加了完整的点击处理函数）
- ✅ 3. 后端依赖问题（修复了 `bilibili-api` 版本要求，安装了 `pydantic-settings` 包）
- ✅ 4. 前端 LLM API 配置页面（完整的设置页面，支持 16 个提供商）
- ✅ 5. 15+ LLM 提供商支持（现在支持 16 个提供商）
- ✅ 6. **真实字幕提取功能**：使用 `youtube-transcript-api` 和 `bilibili-api` 提取字幕
- ✅ 7. **真实 LLM API 调用**：使用用户配置的 API 密钥进行真实的 API 请求
- ✅ 8. **真实连接测试**：实际调用 API 端点验证配置
- ✅ 9. **字幕下载功能**：支持 SRT、TXT、JSON、VTT 格式下载
- ✅ 10. **任务管理系统**：实时进度追踪、状态查看、任务详情

### 支持 16 个 LLM 提供商

1. **OpenAI** - GPT-4o, GPT-4o-mini, GPT-4-turbo
2. **Anthropic** - Claude Sonnet 4, Claude 3.5 Sonnet
3. **DeepSeek** - DeepSeek Chat, DeepSeek Coder
4. **Groq** - Llama 3.1 70B, 8B
5. **Together AI** - Llama 3.1 70B, 8B
6. **Cohere** - Command R Plus, Command R
7. **Mistral AI** - Mistral Large, Medium, Small
8. **Perplexity AI** - Llama 3.1 Sonar
9. **OpenRouter** - 多种模型支持
10. **智谱 AI** - GLM-4, GLM-4 Flash
11. **Moonshot AI** - Moonshot v1 系列
12. **百川智能** - Baichuan 4
13. **MiniMax** - abab6.5s-chat
14. **阶跃星辰** - step-1v-32k
15. **SiliconFlow** - DeepSeek V3, Llama 3.1
16. **Xinference** - 本地部署支持

---

## 启动服务

### 1. 启动后端服务器

打开命令行，进入后端目录：

```bash
cd "C:\Users\Jiang\Desktop\opencode启动地址\bibigpt-clone\backend"
```

激活 conda 环境：

```bash
conda activate bibigpt-clone
```

启动服务器：

```bash
python main.py
```

后端将在 http://127.0.0.1:8000 启动

### 2. 启动前端服务器

打开新的命令行窗口，进入前端目录：

```bash
cd "C:\Users\Jiang\Desktop\opencode启动地址\bibigpt-clone\frontend"
```

启动开发服务器：

```bash
npm run dev
```

前端将在 http://localhost:3000 启动

---

## 使用说明

### 配置 LLM API

1. 访问 http://localhost:3000/settings
2. 从左侧列表选择要配置的提供商
3. 填入相应的 API 密钥
4. 点击"测试连接"验证配置
5. 点击"保存配置"保存设置

### 使用视频总结

1. 访问 http://localhost:3000
2. 在输入框中填入视频 URL（支持 Bilibili、YouTube 等）
3. 点击"一键总结"按钮
4. 等待处理完成，查看总结结果

### 下载字幕（新功能）

1. 点击"📋 Tasks"按钮进入任务页面
2. 找到已完成的任务（状态为"完成"）
3. 点击任务卡片查看详情
4. 在详情页面，选择下载格式：
   - **📝 SRT 格式**：带时间戳的完整字幕文件
   - **📄 TXT 格式**：纯文本字幕
   - **📊 JSON 格式**：带元数据的原始字幕数据
   - **🎬 VTT 格式**：WebVTT 格式字幕
5. 字幕文件将自动下载到本地

---

## API 端点说明

### LLM 设置相关

- `GET /api/settings/llm` - 获取所有 LLM 提供商配置
- `POST /api/settings/llm` - 保存 LLM 配置
- `POST /api/settings/test-llm` - 测试 LLM 连接

### 视频处理相关

- `POST /api/video/process-urls` - 处理视频 URL 列表（真实字幕提取 + LLM 总结）
- `POST /api/video/upload` - 上传本地视频文件
- `GET /api/video/platforms` - 获取支持的平台列表
- `GET /api/video/subtitle/{task_id}?format={format}` - 下载字幕（支持 SRT、TXT、JSON、VTT 格式）

### 总结生成相关

- `POST /api/summary/generate` - 生成视频总结（真实 LLM API 调用）
- `GET /api/summary/history` - 获取总结历史
- `GET /api/summary/{video_id}` - 获取指定总结

### 任务管理相关

- `GET /api/tasks` - 获取所有任务列表
- `GET /api/tasks/{task_id}` - 获取单个任务详情
- `DELETE /api/tasks/{task_id}` - 删除任务

### LLM 设置相关

- `GET /api/settings/llm` - 获取所有 16+ LLM 提供商配置
- `POST /api/settings/llm` - 保存 LLM 配置到运行时和 .env 文件
- `POST /api/settings/test-llm` - 测试 LLM 连接（真实 API 调用）

### 通用设置

- `GET /api/settings/general` - 获取通用设置
- `GET /api/export/templates` - 获取导出模板
- `GET /api/whisper/models` - 获取 Whisper 模型列表

### 字幕下载功能

- `GET /api/video/subtitle/{task_id}?format=srt` - 下载 SRT 格式字幕
- `GET /api/video/subtitle/{task_id}?format=txt` - 下载纯文本字幕
- `GET /api/video/subtitle/{task_id}?format=json` - 下载 JSON 格式字幕（带元数据）
- `GET /api/video/subtitle/{task_id}?format=vtt` - 下载 VTT 格式字幕

---

## 配置文件说明

### 后端 `.env` 文件

配置文件位于：`backend/.env`

#### 支持的所有 16+ 提供商配置：

```bash
# ========== 默认提供商 ==========
DEFAULT_LLM_PROVIDER=deepseek  # 可选：openai, anthropic, groq, together, cohere, mistral, perplexity, openrouter, zhipu, moonshot, baichuan, minimax, stepfun, siliconflow, xinference

# ========== OpenAI (GPT-4) ==========
OPENAI_API_KEY=sk-proj-xxxxxxxxxxxxxxxx
OPENAI_BASE_URL=https://api.openai.com/v1
OPENAI_MODEL=gpt-4o  # 或 gpt-4o-mini, gpt-4-turbo
OPENAI_MAX_TOKENS=4096
OPENAI_TEMPERATURE=0.3

# ========== Anthropic (Claude) ==========
ANTHROPIC_API_KEY=sk-ant-xxxxxxxxxxxxxxxx
ANTHROPIC_BASE_URL=https://api.anthropic.com
ANTHROPIC_MODEL=claude-sonnet-4-20250514  # 或 claude-3.5-sonnet
ANTHROPIC_MAX_TOKENS=4096
ANTHROPIC_TEMPERATURE=0.3

# ========== DeepSeek（推荐，性价比最高） ==========
DEEPSEEK_API_KEY=sk-xxxxxxxxxxxxxxxx
DEEPSEEK_BASE_URL=https://api.deepseek.com/v1
DEEPSEEK_MODEL=deepseek-chat  # 或 deepseek-coder
DEEPSEEK_MAX_TOKENS=4096
DEEPSEEK_TEMPERATURE=0.3

# ========== Groq ==========
GROQ_API_KEY=gsk-xxxxxxxxxxxxxxxx
GROQ_BASE_URL=https://api.groq.com/openai/v1
GROQ_MODEL=llama-3.1-70b-versatile  # 或 llama-3.1-8b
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
COHERE_MODEL=command-r-plus  # 或 command-r
COHERE_MAX_TOKENS=4096
COHERE_TEMPERATURE=0.3

# ========== Mistral AI ==========
MISTRAL_API_KEY=xxxxxxxxxxxxxxxx
MISTRAL_BASE_URL=https://api.mistral.ai/v1
MISTRAL_MODEL=mistral-large-latest  # 或 mistral-medium, mistral-small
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
ZHIPU_MODEL=glm-4  # 或 glm-4-flash
ZHIPU_MAX_TOKENS=4096
ZHIPU_TEMPERATURE=0.3

# ========== Moonshot AI ==========
MOONSHOT_API_KEY=sk-xxxxxxxxxxxxxxxx
MOONSHOT_BASE_URL=https://api.moonshot.cn/v1
MOONSHOT_MODEL=moonshot-v1-8k  # 或 moonshot-v1-32k, moonshot-v1-128k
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
STEPFUN_MODEL=step-1v-32k  # 或 step-1-200k
STEPFUN_MAX_TOKENS=4096
STEPFUN_TEMPERATURE=0.3

# ========== SiliconFlow ==========
SILICONFLOW_API_KEY=sk-xxxxxxxxxxxxxxxx
SILICONFLOW_BASE_URL=https://api.siliconflow.cn/v1
SILICONFLOW_MODEL=deepseek-ai/DeepSeek-V3  # 或 meta-llama/Llama-3.1-70B
SILICONFLOW_MAX_TOKENS=4096
SILICONFLOW_TEMPERATURE=0.3

# ========== Xinference（本地部署） ==========
XINFERENCE_API_KEY=empty  # 本地部署通常不需要密钥
XINFERENCE_BASE_URL=http://localhost:9997/v1  # Xinference 服务器地址
XINFERENCE_MODEL=qwen2.5-72b-instruct  # 或 qwen2.5-7b-instruct
XINFERENCE_MAX_TOKENS=4096
XINFERENCE_TEMPERATURE=0.3
```

### 前端 `.env.local` 文件

配置文件位于：`frontend/.env.local`

```bash
# 后端 API 地址
NEXT_PUBLIC_API_URL=http://127.0.0.1:8000/api
```

---

## 常见问题

### Q: 后端启动失败
A: 确保已安装所有依赖：
```bash
pip install -r requirements.txt
```

### Q: 前端无法连接后端
A: 检查：
1. 后端是否正常启动（访问 http://127.0.0.1:8000/health）
2. 前端 `.env.local` 中的 API 地址是否正确
3. 是否存在 CORS 问题

### Q: API 密钥如何获取
A: 查看各提供商官方文档：
- OpenAI: https://platform.openai.com/api-keys
- Anthropic: https://console.anthropic.com/
- DeepSeek: https://platform.deepseek.com/
- 其他提供商：请查看对应官网

---

## 项目特性总结

### 核心功能
- ✅ 多平台视频支持：Bilibili、YouTube、TikTok、Twitter
- ✅ **真实字幕提取**：使用 `youtube-transcript-api` 和 `bilibili-api`
- ✅ **真实 LLM API 调用**：使用用户配置的 API 密钥
- ✅ **任务管理系统**：实时进度追踪、状态查看
- ✅ **字幕下载功能**：支持 SRT、TXT、JSON、VTT 格式
- ✅ **16+ LLM 提供商支持**：满足不同需求
- ✅ **连接测试功能**：验证 API 密钥有效性

### 技术实现
- 所有核心功能均为**真实实现**，无假数据
- 后端使用 `async` 异步处理
- 支持 OpenAI 兼容和 Anthropic 协议
- 统一的 LLM 抽象接口设计

---

## 技术栈

**前端：**
- Next.js 16 (App Router)
- TypeScript
- Tailwind CSS
- React

**后端：**
- Python 3.11
- FastAPI
- Pydantic
- Uvicorn

**数据库（可选）：**
- Supabase (PostgreSQL)
- Chroma (向量数据库)

---

## 联系方式

如有问题，请查看：
- README.md - 项目说明
- QUICKSTART.md - 快速开始指南
- 代码注释 - 详细实现说明
