#!/bin/bash

# Red Search Backend 启动脚本
# 这个脚本会自动设置环境并启动后端服务

set -e

echo "🚀 启动 Red Search Backend..."

# 检查是否在正确的目录
if [ ! -f "requirements.txt" ]; then
    echo "❌ 错误: 请在 backend 目录下运行此脚本"
    exit 1
fi

# 检查 Python 版本
if ! command -v python3 &> /dev/null; then
    echo "❌ 错误: 未找到 Python3，请先安装 Python 3.8+"
    exit 1
fi

# 检查虚拟环境
if [ ! -d "venv" ]; then
    echo "📦 创建虚拟环境..."
    python3 -m venv venv
fi

# 激活虚拟环境
echo "🔧 激活虚拟环境..."
source venv/bin/activate

# 安装依赖
echo "📚 检查并安装系统依赖..."
# 检查是否安装了 Homebrew
if ! command -v brew &> /dev/null; then
    echo "❌ 未检测到 Homebrew，请先安装 Homebrew:"
    echo "   /bin/bash -c \"\$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)\""
    exit 1
fi

# 检查并安装 PostgreSQL
if ! command -v pg_config &> /dev/null; then
    echo "🔧 安装 PostgreSQL..."
    brew install postgresql
fi

echo "📚 安装依赖包..."
pip install --upgrade pip
pip install -r requirements.txt

# 检查环境变量文件
if [ ! -f ".env" ]; then
    if [ -f ".env.example" ]; then
        echo "⚙️  复制环境变量文件..."
        cp .env.example .env
        echo "⚠️  请编辑 .env 文件配置必要的环境变量（如数据库连接、API密钥等）"
        echo "📝 主要配置项："
        echo "   - DATABASE_URL: PostgreSQL 数据库连接"
        echo "   - DEEPSEEK_API_KEY: DeepSeek API 密钥"
        echo "   - SECRET_KEY: JWT 密钥"
        echo ""
        read -p "按回车键继续（确保已配置好 .env 文件）..."
    else
        echo "❌ 错误: 未找到 .env.example 文件"
        exit 1
    fi
fi

# 创建必要的目录
echo "📁 创建必要目录..."
mkdir -p uploads
mkdir -p logs

# 检查数据库连接（可选）
echo "🔍 检查配置..."
python3 -c "
import os
from dotenv import load_dotenv
load_dotenv()
print('✅ 环境变量加载成功')
" 2>/dev/null || echo "⚠️  环境变量加载可能有问题，请检查 .env 文件"

# 启动服务
echo "🌟 启动 FastAPI 服务..."
echo "📖 API 文档地址: http://localhost:8000/api/v1/docs"
echo "🏥 健康检查地址: http://localhost:8000/health"
echo "⏹️  按 Ctrl+C 停止服务"
echo ""

# 使用 uvicorn 启动
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000