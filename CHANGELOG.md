# CHANGELOG - BibiGPT Clone

本文档记录 BibiGPT Clone 项目的所有重要变更、功能添加和问题修复。

---

## [1.0.0] - 2026-01-18

### 🎉 重要里程碑
- ✅ **项目首次发布** - 完整的 BibiGPT Clone 实现
- ✅ **真实实现完成** - 所有核心功能均为真实实现，无假数据

### ✨ 新增功能

#### 核心功能
- 🎬 **多平台视频支持**
  - 支持 Bilibili 视频字幕提取
  - 支持 YouTube 视频字幕提取
  - 支持 TikTok 视频（Whisper 降级）
  - 支持 Twitter 视频（Whisper 降级）

- 📝 **AI 内容总结（真实实现）**
  - 一句话总结
  - 大纲笔记（带时间戳）
  - 思维导图（Mermaid 格式）
  - 关键词提取
  - Emoji 摘要

- 🤖 **16+ LLM 提供商支持**
  - OpenAI (GPT-4o, GPT-4o-mini, GPT-4-turbo)
  - Anthropic (Claude Sonnet 4, Claude 3.5 Sonnet)
  - DeepSeek (DeepSeek Chat, DeepSeek Coder)
  - Groq (Llama 3.1 70B, 8B)
  - Together AI (Llama 3.1 70B, 8B)
  - Cohere (Command R Plus, Command R)
  - Mistral AI (Mistral Large, Medium, Small)
  - Perplexity AI (Llama 3.1 Sonar)
  - OpenRouter (多种模型支持)
  - 智谱 AI (GLM-4, GLM-4 Flash)
  - Moonshot AI (Moonshot v1 系列)
  - 百川智能 (Baichuan 4)
  - MiniMax (abab6.5s-chat)
  - 阶跃星辰 (step-1v-32k)
  - SiliconFlow (DeepSeek V3, Llama 3.1)
  - Xinference (本地部署支持)

- 💾 **字幕下载功能**
  - SRT 格式下载
  - TXT 格式下载
  - JSON 格式下载（带元数据）
  - VTT 格式下载

- 📋 **任务管理系统**
  - 实时进度追踪
  - 任务状态管理
  - 任务详情查看
  - 任务删除功能

#### 技术实现
- 🔍 **真实字幕提取**
  - 使用 `youtube-transcript-api` 提取 YouTube 字幕
  - 使用 `bilibili-api` 提取 Bilibili 字幕
  - 支持手动和自动字幕
  - 自动语言检测

- 🤖 **真实 LLM API 调用**
  - 使用用户配置的 API 密钥
  - 支持异步处理
  - 结构化 JSON 响应解析
  - 错误处理和重试机制

- 🔗 **连接测试功能**
  - 实际调用 API 端点
  - 支持 OpenAI、Anthropic 和 OpenAI 兼容提供商
  - 清晰的错误提示（API 密钥无效、速率限制等）

#### 前端功能
- 🎨 **主页面**
  - 视频 URL 输入（支持多行）
  - 示例视频链接
  - 快速开始按钮

- ⚙️ **设置页面**
  - 16+ LLM 提供商配置
  - API 密钥输入
  - 基础 URL 配置
  - 模型选择
  - 最大 Token 数设置
  - 温度参数设置
  - 连接测试功能
  - 自定义提供商支持（自由输入模型名）

- 📋 **任务页面**
  - 任务列表展示
  - 进度条显示
  - 任务状态图标
  - 任务详情模态框
  - 字幕下载按钮（仅完成任务显示）

#### 后端功能
- 🌐 **FastAPI 后端**
  - RESTful API 设计
  - CORS 配置
  - GZip 压缩
  - 自动重载（开发模式）

- 📂 **字幕下载端点**
  - `GET /api/video/subtitle/{task_id}?format=srt`
  - `GET /api/video/subtitle/{task_id}?format=txt`
  - `GET /api/video/subtitle/{task_id}?format=json`
  - `GET /api/video/subtitle/{task_id}?format=vtt`

### 🐛 问题修复

#### 依赖问题
- ✅ 修复 `python-multipart` 未安装问题
- ✅ 修复 `pyyaml` 版本冲突问题
- ✅ 修复 `bilibili-api` 依赖问题
- ✅ 修复 `aiohttp` 版本冲突问题
- ✅ 修复 `lxml` 构建失败问题

#### 前端问题
- ✅ 修复文字颜色对比度不足问题
  - 文字颜色改为 `text-gray-800`（深灰色）
  - 背景改为 `bg-white`（白色）
  - 增强按钮边框和背景对比度

- ✅ 修复按钮点击无反应问题
  - 添加 `handleVideoSubmit()` 函数
  - 添加 `handleQuickStart()` 函数
  - 添加 `handleSettings()` 函数
  - 添加 `handleExampleClick()` 函数

#### 后端问题
- ✅ 修复 API 端点 422 错误
  - 修改 `/api/video/process-urls` 参数类型
  - 从 `list[str]` 改为 `dict`
  - 正确解析请求体

- ✅ 修复 LLM 配置限制
  - 更新 `DEFAULT_LLM_PROVIDER` 类型限制
  - 支持所有 16+ 提供商
  - 在 `config.py` 中添加所有提供商配置

- ✅ 修复连接测试逻辑
  - 从简单长度检查改为真实 API 调用
  - 支持 OpenAI、Anthropic 和 OpenAI 兼容提供商

### 📚 文档更新

#### README.md
- ✅ 添加版本信息（v1.0.0）和更新日期
- ✅ 添加真实实现说明
- ✅ 添加 16+ LLM 提供商支持说明
- ✅ 添加字幕下载功能说明
- ✅ 添加任务管理系统说明

#### QUICKSTART.md
- ✅ 补充所有 16+ LLM 提供商配置
- ✅ 添加依赖安装问题解决章节
  - PyYAML 编译失败解决方案
  - lxml 构建失败解决方案
  - bilibili-api 依赖冲突解决方案
  - aiohttp 版本冲突解决方案
  - python-multipart 未安装解决方案

#### USAGE.md
- ✅ 删除过时的"下一步优化建议"章节
- ✅ 添加"已完成功能状态"章节
- ✅ 补充所有 16+ 提供商配置示例
- ✅ 添加字幕下载功能使用说明
- ✅ 更新 API 端点列表
- ✅ 添加技术栈总结

#### 新增文件
- ✅ **CHANGELOG.md** - 版本变更记录文档

### 🏗️ 架构改进

- 📦 统一的 LLM 抽象接口设计
  - `LLMInterface` 抽象类
  - 支持多种提供商的适配器模式
  - 统一的 `chat()` 方法调用

- 🔌 运行时配置管理
  - 支持前端实时更新配置
  - 配置持久化到 .env 文件
  - 环境变量优先级

- 🎯 真实视频处理器
  - `VideoProcessor` 类实现
  - 集成字幕提取和 LLM 调用
  - 进度追踪和状态更新

### 🔒 安全改进

- ✅ API 密钥通过前端配置（不硬编码）
- ✅ 连接测试不暴露完整密钥
- ✅ 错误信息不泄露敏感数据

### 📦 依赖更新

#### 新增依赖
- `youtube-transcript-api` - YouTube 字幕提取
- `bilibili-api` - Bilibili 字幕提取
- `pysubs2` - 字幕格式转换
- `anthropic` - Anthropic API 客户端
- `python-multipart` - 文件上传支持
- `pydantic-settings` - Pydantic 配置管理

#### 依赖版本
- `fastapi==0.115.0`
- `uvicorn[standard]==0.32.0`
- `openai==1.55.0`
- `anthropic==0.42.0`
- `pydantic==2.10.1`
- `pydantic-settings==2.6.1`

### 🧪 开发体验改进

- ✅ 后端支持自动重载（修改代码后自动重启）
- ✅ 详细的 API 文档（Swagger UI）
- ✅ 清晰的错误消息提示
- ✅ 任务进度实时更新

### ⚠️ 已知问题

- TikTok 和 Twitter 需要使用 Whisper 进行语音转录（较慢）
- 没有 API 密钥时，无法进行 LLM 调用
- 某些视频平台可能需要登录才能获取字幕

### 🚀 性能优化

- 异步处理所有视频请求
- 连接测试支持并发
- 任务进度更新使用内存存储（快速访问）

### 📝 未来计划

- [ ] Docker 部署支持
- [ ] 向量数据库集成（Chroma）
- [ ] RAG 视频问答功能
- [ ] 用户认证和历史记录
- [ ] 多语言支持
- [ ] 批量视频处理优化
- [ ] 文件上传处理
- [ ] 流式响应支持
- [ ] 导出功能（Markdown、PDF、PNG）
- [ ] Whisper 模型选择优化

---

## 版本规范

### 版本号格式
- **主版本**：不兼容的 API 变更
- **次版本**：向下兼容的功能新增
- **修订版本**：向下兼容的问题修复

### 变更类型
- ✨ 新增功能
- 🐛 问题修复
- 📚 文档更新
- 🏗️ 架构改进
- 🔒 安全改进
- 📦 依赖更新
- 🧪 开发体验改进
- ⚠️ 已知问题
- 🚀 性能优化
- 📝 未来计划

---

## 贡献指南

查看项目根目录的 README.md 了解如何为项目做出贡献。

---

## 许可证

本项目采用 MIT License 开源许可证。

---

**祝您使用愉快！** 🎉
