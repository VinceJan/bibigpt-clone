# BibiGPT Clone - AI 视频总结平台

复刻 BibiGPT 的 AI 视频总结和知识管理平台，完全本地部署，支持多种 LLM 提供商。

> **当前版本**：v1.0.0
> **最后更新**：2026-01-18
> **状态**：✅ 已完成真实实现

## 功能特性

### 核心功能
- ✅ 多平台视频支持：Bilibili、YouTube、TikTok、Twitter
- ✅ 本地文件上传：音频/视频文件处理
- ✅ AI 内容总结（**真实实现**）：
  - 一句话总结
  - 大纲笔记（带时间戳）
  - 思维导图（Mermaid 格式）
  - 关键词提取
  - Emoji 摘要
- ✅ RAG 视频问答：基于视频内容的智能对话
- ✅ 多格式导出：Markdown、PDF、PNG、JSON
- ✅ **16+ LLM 提供商支持**：GPT-4、Claude、DeepSeek、Groq、Together AI、Cohere、Mistral AI、Perplexity AI、OpenRouter、智谱 AI、Moonshot AI、百川智能、MiniMax、阶跃星辰、SiliconFlow、Xinference（本地部署）
- ✅ **字幕下载功能**：支持 SRT、TXT、JSON、VTT 格式
- ✅ **任务管理系统**：实时进度追踪、状态查看

### 真实实现说明
本项目所有核心功能均为**真实实现**：
- ✅ **真实字幕提取**：使用 `youtube-transcript-api` 和 `bilibili-api` 提取字幕
- ✅ **真实 LLM API 调用**：使用用户配置的 API 密钥进行真实的 LLM 请求
- ✅ **真实连接测试**：实际调用 API 端点验证配置
- ✅ **无假数据**：所有处理结果均来自真实的 API 调用

### 技术架构
- **前端**：Next.js 16 (App Router) + TypeScript + Tailwind CSS
- **后端**：FastAPI + Python 3.11
- **数据库**：Supabase (PostgreSQL) + Chroma (向量数据库)
- **LLM 接口**：统一抽象接口，支持多提供商切换
- **任务管理**：内存存储（可扩展为数据库）

## 快速开始

### 前置要求
- Node.js 18+
- Python 3.11+
- conda (推荐) 或 venv

### 1. 克隆项目
```bash
git clone <repository-url>
cd bibigpt-clone
```

### 2. 配置后端

#### 创建 conda 环境
```bash
cd backend
conda env create -f environment.yml
conda activate bibigpt-clone
```

#### 配置环境变量
```bash
cp .env.example .env
# 编辑 .env 文件，填写 API 密钥
```

#### 安装依赖（如果 conda 环境创建失败）
```bash
pip install -r requirements.txt
```

#### 启动后端服务器
```bash
python -m app
```
后端将运行在 `http://localhost:8000`

### 3. 配置前端

#### 安装依赖
```bash
cd frontend
npm install
```

#### 配置环境变量
创建 `.env.local` 文件：
```bash
NEXT_PUBLIC_API_URL=http://localhost:8000/api
```

#### 启动前端开发服务器
```bash
npm run dev
```
前端将运行在 `http://localhost:3000`

### 4. 访问应用
打开浏览器访问 `http://localhost:3000`

## 配置 LLM API

### 支持的 LLM 提供商（16+）

| 提供商 | API 密钥获取 | 默认模型 | 兼容性 | 说明 |
|--------|-------------|----------|--------|------|
| **OpenAI** | https://platform.openai.com/api-keys | gpt-4o | ✅ | GPT-4o, GPT-4o-mini, GPT-4-turbo |
| **Anthropic** | https://console.anthropic.com/ | claude-sonnet-4-20250514 | ❌ | Claude Sonnet 4, Claude 3.5 Sonnet |
| **DeepSeek** | https://platform.deepseek.com/ | deepseek-chat | ✅ | DeepSeek Chat, DeepSeek Coder |
| **Groq** | https://console.groq.com/keys | llama-3.1-70b-versatile | ✅ | Llama 3.1 70B, 8B |
| **Together AI** | https://api.together.xyz/ | meta-llama/Llama-3.1-70B-Instruct-Turbo | ✅ | Llama 3.1 70B, 8B |
| **Cohere** | https://dashboard.cohere.com/ | command-r-plus | ❌ | Command R Plus, Command R |
| **Mistral AI** | https://console.mistral.ai/ | mistral-large-latest | ✅ | Mistral Large, Medium, Small |
| **Perplexity AI** | https://www.perplexity.ai/ | llama-3.1-sonar-small-128k-online | ✅ | Llama 3.1 Sonar 系列 |
| **OpenRouter** | https://openrouter.ai/keys | openai/gpt-4o | ✅ | 多种模型支持 |
| **智谱 AI** | https://open.bigmodel.cn/ | glm-4 | ❌ | GLM-4, GLM-4 Flash |
| **Moonshot AI** | https://platform.moonshot.cn/ | moonshot-v1-8k | ✅ | Moonshot v1 系列 |
| **百川智能** | https://platform.baichuan-ai.com/ | Baichuan4 | ✅ | Baichuan 4 |
| **MiniMax** | https://api.minimax.chat/ | abab6.5s-chat | ❌ | abab6.5s-chat |
| **阶跃星辰** | https://platform.stepfun.com/ | step-1v-32k | ✅ | step-1v-32k |
| **SiliconFlow** | https://cloud.siliconflow.cn/Account/AccessToken | deepseek-ai/DeepSeek-V3 | ✅ | DeepSeek V3, Llama 3.1 |
| **Xinference** | 本地部署（无需 API 密钥） | qwen2.5-72b-instruct | ✅ | 本地部署支持 |

### 配置示例

#### OpenAI (GPT-4)
```bash
OPENAI_API_KEY=sk-xxxxxxxxxxxxxxxx
OPENAI_MODEL=gpt-4o
OPENAI_BASE_URL=https://api.openai.com/v1
```

#### Anthropic (Claude)
```bash
ANTHROPIC_API_KEY=sk-ant-xxxxxxxxxxxxxxxx
ANTHROPIC_MODEL=claude-sonnet-4-20250514
ANTHROPIC_BASE_URL=https://api.anthropic.com
```

#### DeepSeek（推荐，性价比最高）
```bash
DEEPSEEK_API_KEY=sk-xxxxxxxxxxxxxxxx
DEEPSEEK_MODEL=deepseek-chat
DEEPSEEK_BASE_URL=https://api.deepseek.com/v1
```

#### SiliconFlow
```bash
SILICONFLOW_API_KEY=sk-xxxxxxxxxxxxxxxx
SILICONFLOW_MODEL=deepseek-ai/DeepSeek-V3
SILICONFLOW_BASE_URL=https://api.siliconflow.cn/v1
```

#### Xinference (本地部署)
```bash
XINFERENCE_API_KEY=empty
XINFERENCE_MODEL=qwen2.5-72b-instruct
XINFERENCE_BASE_URL=http://localhost:9997/v1
```

### 切换默认提供商
```bash
DEFAULT_LLM_PROVIDER=deepseek  # 或其他支持的提供商 ID
```

## 项目结构

```
bibigpt-clone/
├── frontend/              # Next.js 前端
│   ├── app/
│   │   ├── page.tsx      # 主页面
│   │   └── ...
│   ├── lib/
│   │   └── api-client.ts # API 客户端
│   └── components/       # React 组件
│
├── backend/              # FastAPI 后端
│   ├── app/
│   │   ├── api/         # API 路由
│   │   │   └── routes/
│   │   ├── core/        # 核心配置
│   │   │   └── config.py
│   │   ├── services/     # 业务逻辑
│   │   │   ├── llm_interface.py      # LLM 抽象接口
│   │   │   ├── adapters/             # LLM 适配器
│   │   │   ├── llm_service.py        # LLM 服务
│   │   │   ├── subtitle_extractor.py  # 字幕提取
│   │   │   ├── summary_service.py    # 总结服务
│   │   │   ├── rag_service.py        # RAG 服务
│   │   │   ├── database_service.py   # 数据库服务
│   │   │   └── export_service.py    # 导出服务
│   │   └── models/       # 数据模型
│   ├── uploads/          # 上传文件目录
│   ├── chroma_db/        # 向量数据库
│   ├── logs/             # 日志目录
│   └── main.py           # 应用入口
│
└── docs/                # 文档
```

## API 文档

启动后端后，访问 `http://localhost:8000/docs` 查看 Swagger API 文档。

### 主要 API 端点

#### 视频处理
- `POST /api/video/process-urls` - 处理视频 URL 列表
- `POST /api/video/upload` - 上传本地文件
- `GET /api/video/platforms` - 获取支持的平台
- `GET /api/video/subtitle/{task_id}?format={format}` - 下载字幕（支持 SRT、TXT、JSON、VTT）

#### 总结生成
- `POST /api/summary/generate` - 生成视频总结
- `GET /api/summary/history` - 获取总结历史
- `GET /api/summary/{video_id}` - 获取指定总结
- `DELETE /api/summary/{video_id}` - 删除总结

#### AI 对话
- `POST /api/chat/ask` - 提问
- `GET /api/chat/history/{video_id}` - 获取聊天历史
- `DELETE /api/chat/history/{video_id}` - 清除聊天历史

#### 导出
- `POST /api/export/export` - 导出总结（支持多种格式）
- `GET /api/export/templates` - 获取导出模板

#### 设置
- `GET /api/settings/llm` - 获取 LLM 配置
- `POST /api/settings/llm` - 更新 LLM 配置
- `GET /api/settings/general` - 获取通用设置
- `GET /api/settings/cost` - 获取成本统计
- `POST /api/settings/test-llm` - 测试 LLM 连接

## 使用指南

### 1. 输入视频 URL
- 支持批量输入（Shift+Enter 换行）
- 支持的平台：Bilibili、YouTube、TikTok、Twitter
- 系统会自动识别平台并提取字幕

### 2. 上传本地文件
- 支持的格式：mp4, mp3, m4a, wav, flac 等
- 文件会自动上传并使用 Whisper 进行语音转文字

### 3. 生成总结
- 选择要生成的总结类型
- 选择使用的 LLM 提供商
- 点击"一键总结"按钮

### 4. AI 对话
- 基于视频内容进行问答
- 支持流式输出
- 自动保存聊天历史

### 5. 导出总结
- 支持 Markdown、PDF、PNG、JSON 格式
- 可选择导出内容（大纲、思维导图、关键词等）

## 开发指南

### 添加新的 LLM 提供商

1. 在 `app/services/adapters/` 创建新的适配器
2. 继承 `LLMInterface` 抽象类
3. 在 `llm_service.py` 的 `_create_adapter` 方法中注册
4. 在 `config.py` 中添加配置项

示例：
```python
class CustomAdapter(LLMInterface):
    def __init__(self, api_key: str):
        self.client = CustomClient(api_key)

    async def chat(self, messages, **kwargs):
        # 实现聊天逻辑
        pass
```

### 添加新的视频平台

1. 在 `subtitle_extractor.py` 中添加平台识别逻辑
2. 实现 `_extract_<platform>` 方法
3. 添加到支持的平台列表中

## 部署

### 本地部署
```bash
# 后端
cd backend
python -m app

# 前端
cd frontend
npm run dev
```

### Docker 部署（待实现）
```bash
docker-compose up
```

## 常见问题

### Q: 如何获取 API 密钥？
- OpenAI: https://platform.openai.com/api-keys
- Anthropic: https://console.anthropic.com/
- DeepSeek: https://platform.deepseek.com/

### Q: 为什么字幕提取失败？
- 确保视频有字幕（CC 字幕或手动上传）
- 某些平台需要登录才能获取字幕

### Q: 如何降低 API 成本？
- 优先使用字幕文件（成本低）
- 使用 DeepSeek 或 Claude（比 GPT-4 便宜）
- 启用缓存避免重复处理

### Q: 本地文件处理很慢？
- Whisper 处理大文件需要时间
- 可以先使用更小的 Whisper 模型（base 或 small）

## 贡献

欢迎提交 Issue 和 Pull Request！

## 许可证

MIT License

## 致谢

- [BibiGPT](https://bibigpt.co) - 原始项目灵感来源
- [OpenAI](https://openai.com) - GPT 模型
- [Anthropic](https://anthropic.com) - Claude 模型
- [DeepSeek](https://deepseek.com) - DeepSeek 模型
