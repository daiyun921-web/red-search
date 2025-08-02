@echo off
chcp 65001 >nul
setlocal enabledelayedexpansion

echo 🚀 启动 Red Search Backend...

REM 检查是否在正确的目录
if not exist "requirements.txt" (
    echo ❌ 错误: 请在 backend 目录下运行此脚本
    pause
    exit /b 1
)

REM 检查 Python 版本
python --version >nul 2>&1
if errorlevel 1 (
    echo ❌ 错误: 未找到 Python，请先安装 Python 3.8+
    pause
    exit /b 1
)

REM 检查虚拟环境
if not exist "venv" (
    echo 📦 创建虚拟环境...
    python -m venv venv
)

REM 激活虚拟环境
echo 🔧 激活虚拟环境...
call venv\Scripts\activate.bat

REM 安装依赖
echo 📚 安装依赖包...
python -m pip install --upgrade pip
pip install -r requirements.txt

REM 检查环境变量文件
if not exist ".env" (
    if exist ".env.example" (
        echo ⚙️  复制环境变量文件...
        copy ".env.example" ".env"
        echo ⚠️  请编辑 .env 文件配置必要的环境变量（如数据库连接、API密钥等）
        echo 📝 主要配置项：
        echo    - DATABASE_URL: PostgreSQL 数据库连接
        echo    - DEEPSEEK_API_KEY: DeepSeek API 密钥
        echo    - SECRET_KEY: JWT 密钥
        echo.
        pause
    ) else (
        echo ❌ 错误: 未找到 .env.example 文件
        pause
        exit /b 1
    )
)

REM 创建必要的目录
echo 📁 创建必要目录...
if not exist "uploads" mkdir uploads
if not exist "logs" mkdir logs

REM 检查配置
echo 🔍 检查配置...
python -c "import os; from dotenv import load_dotenv; load_dotenv(); print('✅ 环境变量加载成功')" 2>nul || echo ⚠️  环境变量加载可能有问题，请检查 .env 文件

REM 启动服务
echo 🌟 启动 FastAPI 服务...
echo 📖 API 文档地址: http://localhost:8000/api/v1/docs
echo 🏥 健康检查地址: http://localhost:8000/health
echo ⏹️  按 Ctrl+C 停止服务
echo.

REM 使用 uvicorn 启动
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

pause