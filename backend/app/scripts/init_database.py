"""
Supabase 数据库初始化脚本
自动执行 SQL 初始化脚本
"""
import asyncio
from pathlib import Path
from supabase import create_client


async def initialize_database():
    """初始化 Supabase 数据库"""

    # 读取 SQL 脚本
    sql_file = Path(__file__).parent.parent.parent / "docs" / "supabase-init.sql"

    if not sql_file.exists():
        print(f"❌ SQL 脚本文件不存在: {sql_file}")
        return False

    with open(sql_file, 'r', encoding='utf-8') as f:
        sql_script = f.read()

    # 获取 Supabase 配置
    import os
    from dotenv import load_dotenv

    load_dotenv()

    supabase_url = os.getenv("SUPABASE_URL")
    supabase_key = os.getenv("SUPABASE_KEY")

    if not supabase_url or not supabase_key:
        print("❌ Supabase URL 或 Key 未配置")
        print("请在 .env 文件中设置 SUPABASE_URL 和 SUPABASE_KEY")
        return False

    # 创建 Supabase 客户端
    print(f"🔗 连接到 Supabase: {supabase_url}")
    client = create_client(supabase_url, supabase_key)

    try:
        # 执行 SQL 脚本
        print("📦 执行数据库初始化脚本...")
        response = client.rpc('execute_sql', {'query': sql_script})

        if response:
            print("✅ 数据库初始化成功！")
            print("\n已创建的表：")
            print("  • user_settings - 用户设置")
            print("  • videos - 视频信息")
            print("  • summaries - 总结数据")
            print("  • chat_history - 聊天历史")
            print("  • cost_tracking - 成本统计")
            print("  • exports - 导出记录")
            print("\n其他对象：")
            print("  • 触发器（updated_at 自动更新）")
            print("  • 索引（优化查询性能）")
            print("  • 视图（video_summary_stats）")
            print("  • RLS 策略（Row Level Security）")
            return True
        else:
            print("❌ 数据库初始化失败")
            print(f"错误: {response}")
            return False

    except Exception as e:
        print(f"❌ 执行 SQL 脚本时出错: {str(e)}")
        print("\n💡 提示：")
        print("   1. 检查 Supabase 连接配置")
        print("   2. 确保 SQL 脚本文件存在")
        print("   3. 手动在 Supabase Dashboard 的 SQL Editor 中执行脚本")
        return False


if __name__ == "__main__":
    print("=" * 50)
    print("  BibiGPT Clone - Supabase 数据库初始化")
    print("=" * 50)
    print()

    success = asyncio.run(initialize_database())

    if success:
        print("\n🎉 数据库初始化完成！")
        print("\n下一步：")
        print("  1. 配置 LLM API 密钥（.env 文件）")
        print("  2. 启动后端服务器")
        print("  3. 启动前端开发服务器")
    else:
        print("\n❌ 数据库初始化失败")
        print("请手动在 Supabase Dashboard 中执行 SQL 脚本")
        print("脚本位置: docs/supabase-init.sql")
