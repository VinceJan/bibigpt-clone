-- =====================================================
-- BibiGPT Clone - Supabase 数据库初始化脚本
-- =====================================================
-- 运行方式：在 Supabase SQL Editor 中执行此脚本
-- =====================================================

-- 启用 UUID 扩展（如果尚未启用）
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";

-- =====================================================
-- 1. 用户设置表 (user_settings)
-- =====================================================
CREATE TABLE IF NOT EXISTS user_settings (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id UUID DEFAULT uuid_generate_v4(), -- 本地使用时随机生成

    -- LLM 配置
    default_llm_provider VARCHAR(50) NOT NULL DEFAULT 'openai',
    openai_api_key TEXT,
    openai_model VARCHAR(100) DEFAULT 'gpt-4o',
    anthropic_api_key TEXT,
    anthropic_model VARCHAR(100) DEFAULT 'claude-sonnet-4-20250514',
    deepseek_api_key TEXT,
    deepseek_model VARCHAR(100) DEFAULT 'deepseek-chat',

    -- 通用设置
    enable_cost_tracking BOOLEAN DEFAULT true,
    max_daily_budget DECIMAL(10, 2) DEFAULT 10.0,
    rate_limit_per_minute INTEGER DEFAULT 10,

    -- Whisper 配置
    whisper_model VARCHAR(50) DEFAULT 'large-v3',
    whisper_language VARCHAR(10) DEFAULT 'zh',

    -- 创建和更新时间
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- =====================================================
-- 2. 视频表 (videos)
-- =====================================================
CREATE TABLE IF NOT EXISTS videos (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),

    -- 视频信息
    video_id VARCHAR(500) NOT NULL UNIQUE, -- 视频 ID（来自平台）
    platform VARCHAR(50) NOT NULL, -- youtube/bilibili/tiktok/twitter
    url TEXT NOT NULL, -- 原始 URL
    title TEXT, -- 视频标题
    thumbnail_url TEXT, -- 缩略图 URL

    -- 元数据
    duration INTEGER, -- 视频时长（秒）
    upload_date TIMESTAMP WITH TIME ZONE, -- 视频上传日期
    view_count INTEGER, -- 观看数
    author TEXT, -- 作者
    channel TEXT, -- 频道/账号名称

    -- 字幕信息
    transcript TEXT, -- 字幕文本
    transcript_source VARCHAR(50) DEFAULT 'auto', -- auto/manual/whisper
    has_subtitles BOOLEAN DEFAULT true,

    -- 创建和更新时间
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- 添加索引以优化查询
CREATE INDEX idx_videos_platform ON videos(platform);
CREATE INDEX idx_videos_created_at ON videos(created_at DESC);

-- =====================================================
-- 3. 总结表 (summaries)
-- =====================================================
CREATE TABLE IF NOT EXISTS summaries (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),

    -- 关联视频
    video_id UUID NOT NULL REFERENCES videos(id) ON DELETE CASCADE,

    -- 总结数据（JSON 格式）
    one_sentence TEXT, -- 一句话总结
    outline JSONB, -- 大纲笔记
    mindmap TEXT, -- 思维导图（Mermaid 格式）
    keywords TEXT[], -- 关键词数组
    emoji_summary TEXT, -- Emoji 摘要

    -- 生成信息
    provider VARCHAR(50) NOT NULL, -- 使用的 LLM 提供商
    model VARCHAR(100), -- 使用的模型
    cost DECIMAL(10, 4), -- API 调用成本（美元）
    input_tokens INTEGER, -- 输入 token 数
    output_tokens INTEGER, -- 输出 token 数

    -- 状态
    status VARCHAR(50) DEFAULT 'completed', -- pending/processing/completed/failed
    error_message TEXT, -- 错误信息（如果失败）

    -- 创建和更新时间
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- 添加索引以优化查询
CREATE INDEX idx_summaries_video_id ON summaries(video_id);
CREATE INDEX idx_summaries_created_at ON summaries(created_at DESC);
CREATE INDEX idx_summaries_provider ON summaries(provider);

-- =====================================================
-- 4. 聊天历史表 (chat_history)
-- =====================================================
CREATE TABLE IF NOT EXISTS chat_history (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),

    -- 关联视频
    video_id UUID NOT NULL REFERENCES videos(id) ON DELETE CASCADE,

    -- 消息内容
    role VARCHAR(20) NOT NULL, -- user/assistant/system
    content TEXT NOT NULL,

    -- RAG 相关信息
    retrieved_chunks JSONB, -- 检索到的相关文本片段
    sources TEXT[], -- 引用的来源

    -- 创建时间
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- 添加索引以优化查询
CREATE INDEX idx_chat_history_video_id ON chat_history(video_id);
CREATE INDEX idx_chat_history_created_at ON chat_history(created_at DESC);

-- =====================================================
-- 5. 成本统计表 (cost_tracking)
-- =====================================================
CREATE TABLE IF NOT EXISTS cost_tracking (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),

    -- 调用信息
    provider VARCHAR(50) NOT NULL,
    model VARCHAR(100) NOT NULL,
    operation_type VARCHAR(50) NOT NULL, -- chat/embedding/summary

    -- Token 使用
    input_tokens INTEGER DEFAULT 0,
    output_tokens INTEGER DEFAULT 0,
    total_tokens INTEGER DEFAULT 0,

    -- 成本
    cost DECIMAL(10, 4) NOT NULL,

    -- 时间
    date DATE NOT NULL DEFAULT CURRENT_DATE,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- 添加索引以优化查询
CREATE INDEX idx_cost_tracking_provider ON cost_tracking(provider);
CREATE INDEX idx_cost_tracking_date ON cost_tracking(date DESC);

-- =====================================================
-- 6. 导出记录表 (exports)
-- =====================================================
CREATE TABLE IF NOT EXISTS exports (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),

    -- 关联总结
    summary_id UUID REFERENCES summaries(id) ON DELETE CASCADE,

    -- 导出信息
    format VARCHAR(20) NOT NULL, -- markdown/pdf/png/json
    file_path TEXT, -- 导出的文件路径（如果本地存储）
    file_size INTEGER, -- 文件大小（字节）

    -- 创建时间
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- 添加索引以优化查询
CREATE INDEX idx_exports_summary_id ON exports(summary_id);
CREATE INDEX idx_exports_created_at ON exports(created_at DESC);

-- =====================================================
-- 触发器：自动更新 updated_at 字段
-- =====================================================

-- 创建或替换更新时间触发器函数
CREATE OR REPLACE FUNCTION update_updated_at_column()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = NOW();
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

-- 为所有表添加触发器
CREATE TRIGGER update_user_settings_updated_at
    BEFORE UPDATE ON user_settings
    FOR EACH ROW
    EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_videos_updated_at
    BEFORE UPDATE ON videos
    FOR EACH ROW
    EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_summaries_updated_at
    BEFORE UPDATE ON summaries
    FOR EACH ROW
    EXECUTE FUNCTION update_updated_at_column();

-- =====================================================
-- 视图：视频总结统计
-- =====================================================
CREATE OR REPLACE VIEW video_summary_stats AS
SELECT
    v.id AS video_id,
    v.video_id AS platform_video_id,
    v.platform,
    v.title,
    v.url,
    v.created_at AS video_created_at,
    s.id AS summary_id,
    s.provider,
    s.model,
    s.cost,
    s.status,
    s.created_at AS summary_created_at,
    COUNT(ch.id) AS chat_message_count
FROM videos v
LEFT JOIN summaries s ON v.id = s.video_id
LEFT JOIN chat_history ch ON v.id = ch.video_id
GROUP BY v.id, s.id;

-- =====================================================
-- Row Level Security (RLS) 策略
-- =====================================================
-- 对于本地个人使用，可以禁用 RLS
ALTER TABLE user_settings ENABLE ROW LEVEL SECURITY;
ALTER TABLE videos ENABLE ROW LEVEL SECURITY;
ALTER TABLE summaries ENABLE ROW LEVEL SECURITY;
ALTER TABLE chat_history ENABLE ROW LEVEL SECURITY;

-- 允许所有操作（本地使用场景）
CREATE POLICY "Allow all access to user_settings" ON user_settings
    FOR ALL USING (true);

CREATE POLICY "Allow all access to videos" ON videos
    FOR ALL USING (true);

CREATE POLICY "Allow all access to summaries" ON summaries
    FOR ALL USING (true);

CREATE POLICY "Allow all access to chat_history" ON chat_history
    FOR ALL USING (true);

-- =====================================================
-- 初始化数据（可选）
-- =====================================================

-- 插入默认用户设置
INSERT INTO user_settings (
    default_llm_provider,
    openai_model,
    anthropic_model,
    deepseek_model,
    enable_cost_tracking,
    max_daily_budget,
    rate_limit_per_minute,
    whisper_model,
    whisper_language
) VALUES (
    'openai',
    'gpt-4o',
    'claude-sonnet-4-20250514',
    'deepseek-chat',
    true,
    10.0,
    10,
    'large-v3',
    'zh'
) ON CONFLICT DO NOTHING;

-- =====================================================
-- 完成
-- =====================================================
-- 执行完成！
-- 数据库结构已成功创建。
-- =====================================================
