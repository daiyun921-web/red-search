#!/bin/bash

# Red Search Backend 快速启动脚本 (使用 SQLite)
# 适用于快速体验和开发环境

set -e

echo "🚀 快速启动 Red Search Backend (SQLite版本)..."

# 检查是否在正确的目录
if [ ! -f "requirements-lite.txt" ]; then
    echo "❌ 错误: 请在 backend 目录下运行此脚本"
    exit 1
fi

# 检查 Python 版本
if ! command -v python3 &> /dev/null; then
    echo "❌ 错误: 未找到 Python3，请先安装 Python 3.8+"
    exit 1
fi

# 创建虚拟环境
if [ ! -d "venv" ]; then
    echo "📦 创建虚拟环境..."
    python3 -m venv venv
fi

# 激活虚拟环境
echo "🔧 激活虚拟环境..."
source venv/bin/activate

# 安装轻量级依赖
echo "📚 安装轻量级依赖包..."
pip install --upgrade pip
pip install -r requirements-lite.txt

# 创建环境变量文件
if [ ! -f ".env" ]; then
    echo "⚙️ 创建环境变量文件..."
    cp .env.example .env
    # 修改为使用 SQLite
    sed -i '' 's/DATABASE_URL=.*/DATABASE_URL=sqlite:\/\/\/.\/app.db/' .env
    echo "✅ 已创建 .env 文件并配置为使用 SQLite"
fi

# 创建必要的目录
echo "📁 创建必要目录..."
mkdir -p uploads logs

# 启动服务
echo "🎯 启动 FastAPI 服务..."
echo "📍 服务地址: http://localhost:8000"
echo "📖 API 文档: http://localhost:8000/docs"
echo "🔄 按 Ctrl+C 停止服务"
echo ""

# 使用 uvicorn 启动服务
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload