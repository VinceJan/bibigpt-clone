@echo off
REM BibiGPT Clone - Windows 安装脚本

echo ======================================
echo   BibiGPT Clone - 安装脚本 (Windows)
echo ======================================
echo.

REM 检查 Node.js
where node >nul 2>nul
if %errorlevel% neq 0 (
    echo [错误] Node.js 未安装，请先安装 Node.js 18+
    exit /b 1
)
for /f "tokens=*" %%i in ('node -v') do set NODE_VERSION=%%i
echo [成功] Node.js 版本: %NODE_VERSION%

REM 检查 Python
where python >nul 2>nul
if %errorlevel% neq 0 (
    where python3 >nul 2>nul
    if %errorlevel% neq 0 (
        echo [错误] Python 未安装，请先安装 Python 3.11+
        exit /b 1
    ) else (
        set PYTHON_CMD=python3
    )
) else (
    set PYTHON_CMD=python
)
for /f "tokens=*" %%i in ('%PYTHON_CMD% --version') do set PYTHON_VERSION=%%i
echo [成功] Python 版本: %PYTHON_VERSION%
echo.

REM ========== 安装后端依赖 ==========
echo ======================================
echo   [1/2] 安装后端依赖...
echo ======================================
cd backend

REM 检查 conda
where conda >nul 2>nul
if %errorlevel% equ 0 (
    echo [信息] 使用 conda 创建环境...

    REM 检查环境是否存在
    conda env list | findstr /C:"bibigpt-clone" >nul
    if %errorlevel% equ 0 (
        echo [警告] 环境已存在，跳过创建
    ) else (
        conda env create -f environment.yml
    )

    echo [成功] Conda 环境已创建/更新
    echo.
    echo [警告] 请手动激活环境：
    echo    conda activate bibigpt-clone
    echo.
) else (
    echo [信息] 使用 venv 创建环境...

    REM 创建 venv
    if not exist "venv" (
        %PYTHON_CMD% -m venv venv
        echo [成功] venv 环境已创建
    ) else (
        echo [警告] venv 已存在，跳过创建
    )

    REM 激活 venv 并安装依赖
    call venv\Scripts\activate
    echo [信息] 安装 Python 依赖...
    pip install -r requirements.txt
    echo [成功] Python 依赖安装完成
)

cd ..

echo.

REM ========== 安装前端依赖 ==========
echo ======================================
echo   [2/2] 安装前端依赖...
echo ======================================
cd frontend

REM 检查包管理器
where pnpm >nul 2>nul
if %errorlevel% equ 0 (
    set PACKAGE_MANAGER=pnpm
    echo [信息] 使用 pnpm
) else (
    where yarn >nul 2>nul
    if %errorlevel% equ 0 (
        set PACKAGE_MANAGER=yarn
        echo [信息] 使用 yarn
    ) else (
        set PACKAGE_MANAGER=npm
        echo [信息] 使用 npm
    )
)

REM 安装核心依赖（如果 node_modules 不存在）
if not exist "node_modules" (
    echo [信息] 安装核心依赖...
    %PACKAGE_MANAGER% install
)

REM 安装额外依赖
echo [信息] 安装额外 UI 依赖...
%PACKAGE_MANAGER% add mermaid@^10.9.0
%PACKAGE_MANAGER% add react-markdown@^9.0.0
%PACKAGE_MANAGER% add remark-gfm@^4.0.0
%PACKAGE_MANAGER% add rehype-raw@^7.0.0
%PACKAGE_MANAGER% add react-syntax-highlighter@^15.5.0
%PACKAGE_MANAGER% add @types/react-syntax-highlighter@^15.5.0
%PACKAGE_MANAGER% add date-fns@^3.0.0
%PACKAGE_MANAGER% add swr@^2.2.0
%PACKAGE_MANAGER% add zod@^3.22.0
%PACKAGE_MANAGER% add lucide-react@^0.400.0
%PACKAGE_MANAGER% add react-dropzone@^14.2.0
%PACKAGE_MANAGER% add jspdf@^2.5.0
%PACKAGE_MANAGER% add html2canvas@^1.4.0
%PACKAGE_MANAGER% add clipboard-copy@^4.0.0
%PACKAGE_MANAGER% add react-spinners@^0.13.0
%PACKAGE_MANAGER% add react-hot-toast@^2.4.0

echo [成功] 前端依赖安装完成

cd ..

echo.
echo ======================================
echo   [成功] 安装完成！
echo ======================================
echo.
echo 下一步操作：
echo.
echo 1. 配置后端环境变量：
echo    cd backend
echo    copy .env.example .env
echo    REM 编辑 .env 文件，填写 API 密钥
echo.
echo 2. 启动后端：
echo    conda activate bibigpt-clone  REM 或 venv\Scripts\activate
echo    python -m app
echo.
echo 3. 启动前端（新终端）：
echo    cd frontend
echo    npm run dev
echo.
echo 4. 访问应用：
echo    http://localhost:3000
echo.
pause
