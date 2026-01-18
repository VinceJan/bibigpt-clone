#!/bin/bash

# BibiGPT Clone - 完整安装脚本

set -e  # 遇到错误立即退出

echo "======================================"
echo "  BibiGPT Clone - 安装脚本"
echo "======================================"
echo ""

# 检查 Node.js
if ! command -v node &> /dev/null; then
    echo "❌ Node.js 未安装，请先安装 Node.js 18+"
    exit 1
fi

echo "✅ Node.js 版本: $(node -v)"

# 检查 Python
if ! command -v python &> /dev/null && ! command -v python3 &> /dev/null; then
    echo "❌ Python 未安装，请先安装 Python 3.11+"
    exit 1
fi

echo "✅ Python 版本: $(python3 --version || python --version)"
echo ""

# ========== 安装后端依赖 ==========
echo "======================================"
echo "  [1/2] 安装后端依赖..."
echo "======================================"

cd backend

# 检查 conda
if command -v conda &> /dev/null; then
    echo "🔧 使用 conda 创建环境..."

    if conda env list | grep -q "^bibigpt-clone "; then
        echo "⚠️  环境已存在，跳过创建"
    else
        conda env create -f environment.yml
    fi

    echo "✅ Conda 环境已创建/更新"
    echo ""
    echo "⚠️  请手动激活环境："
    echo "   conda activate bibigpt-clone"
    echo ""

    # 询问是否继续安装 pip 依赖
    read -p "是否继续安装 pip 依赖？(y/n) " -n 1 -r
    echo
    if [[ $REPLY =~ ^[Yy]$ ]]; then
        conda activate bibigpt-clone
        pip install -r requirements.txt
    fi
else
    echo "🔧 使用 venv 创建环境..."

    # 创建 venv
    if [ ! -d "venv" ]; then
        python3 -m venv venv
        echo "✅ venv 环境已创建"
    else
        echo "⚠️  venv 已存在，跳过创建"
    fi

    # 激活 venv
    source venv/bin/activate

    # 安装依赖
    echo "📦 安装 Python 依赖..."
    pip install -r requirements.txt
    echo "✅ Python 依赖安装完成"
fi

cd ..

echo ""

# ========== 安装前端依赖 ==========
echo "======================================"
echo "  [2/2] 安装前端依赖..."
echo "======================================"

cd frontend

# 检查 npm/yarn/pnpm
if command -v pnpm &> /dev/null; then
    PACKAGE_MANAGER="pnpm"
    echo "🔧 使用 pnpm"
elif command -v yarn &> /dev/null; then
    PACKAGE_MANAGER="yarn"
    echo "🔧 使用 yarn"
else
    PACKAGE_MANAGER="npm"
    echo "🔧 使用 npm"
fi

# 安装核心依赖（如果 node_modules 不存在）
if [ ! -d "node_modules" ]; then
    echo "📦 安装核心依赖..."
    $PACKAGE_MANAGER install
fi

# 安装额外依赖
echo "📦 安装额外 UI 依赖..."
$PACKAGE_MANAGER add mermaid@^10.9.0 \
    react-markdown@^9.0.0 \
    remark-gfm@^4.0.0 \
    rehype-raw@^7.0.0 \
    react-syntax-highlighter@^15.5.0 \
    @types/react-syntax-highlighter@^15.5.0 \
    date-fns@^3.0.0 \
    swr@^2.2.0 \
    zod@^3.22.0 \
    lucide-react@^0.400.0 \
    react-dropzone@^14.2.0 \
    jspdf@^2.5.0 \
    html2canvas@^1.4.0 \
    clipboard-copy@^4.0.0 \
    react-spinners@^0.13.0 \
    react-hot-toast@^2.4.0

echo "✅ 前端依赖安装完成"

cd ..

echo ""
echo "======================================"
echo "  ✅ 安装完成！"
echo "======================================"
echo ""
echo "下一步操作："
echo ""
echo "1. 配置后端环境变量："
echo "   cd backend"
echo "   cp .env.example .env"
echo "   # 编辑 .env 文件，填写 API 密钥"
echo ""
echo "2. 启动后端："
echo "   conda activate bibigpt-clone  # 或 source venv/bin/activate"
echo "   python -m app"
echo ""
echo "3. 启动前端（新终端）："
echo "   cd frontend"
echo "   npm run dev"
echo ""
echo "4. 访问应用："
echo "   http://localhost:3000"
echo ""
