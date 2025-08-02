#!/bin/bash

# Red Search Backend - 一键云端部署脚本
# 支持多个云平台的快速部署

set -e

echo "🚀 Red Search Backend 云端部署助手"
echo "======================================"
echo ""
echo "请选择部署平台："
echo "1) Railway (推荐 - 最简单)"
echo "2) Render"
echo "3) Heroku"
echo "4) Vercel"
echo "5) Docker 本地测试"
echo "6) 查看所有部署选项"
echo ""
read -p "请输入选项 (1-6): " choice

case $choice in
  1)
    echo "🚂 Railway 部署"
    echo "请访问: https://railway.app"
    echo "1. 使用 GitHub 登录"
    echo "2. 点击 'Deploy from GitHub repo'"
    echo "3. 选择 red-search 仓库"
    echo "4. Railway 会自动检测 Dockerfile 并部署"
    echo "5. 部署完成后获得公网地址"
    ;;
  2)
    echo "🎨 Render 部署"
    echo "请访问: https://render.com"
    echo "1. 连接 GitHub 仓库"
    echo "2. 选择 'Web Service'"
    echo "3. 构建命令: pip install -r requirements-lite.txt"
    echo "4. 启动命令: uvicorn app.main:app --host 0.0.0.0 --port \$PORT"
    ;;
  3)
    echo "🟣 Heroku 部署"
    if ! command -v heroku &> /dev/null; then
        echo "请先安装 Heroku CLI: https://devcenter.heroku.com/articles/heroku-cli"
        exit 1
    fi
    
    echo "创建 Procfile..."
    echo "web: uvicorn app.main:app --host 0.0.0.0 --port \$PORT" > Procfile
    
    echo "请运行以下命令:"
    echo "heroku login"
    echo "heroku create red-search-backend"
    echo "heroku config:set SECRET_KEY=your-secret-key"
    echo "git add ."
    echo "git commit -m 'Deploy to Heroku'"
    echo "git push heroku main"
    ;;
  4)
    echo "▲ Vercel 部署"
    echo "请访问: https://vercel.com"
    echo "1. 导入 GitHub 仓库"
    echo "2. Vercel 会自动检测 vercel.json 配置"
    echo "3. 点击 Deploy 即可"
    echo "4. 获得 .vercel.app 域名"
    ;;
  5)
    echo "🐳 Docker 本地测试"
    if ! command -v docker &> /dev/null; then
        echo "请先安装 Docker: https://www.docker.com/get-started"
        exit 1
    fi
    
    echo "构建 Docker 镜像..."
    docker build -t red-search-backend .
    
    echo "启动容器..."
    docker run -p 8000:8000 -v $(pwd)/uploads:/app/uploads red-search-backend
    
    echo "服务已启动: http://localhost:8000"
    echo "API 文档: http://localhost:8000/docs"
    ;;
  6)
    echo "📖 查看完整部署指南"
    if [ -f "deploy-cloud.md" ]; then
        cat deploy-cloud.md
    else
        echo "请查看 deploy-cloud.md 文件获取详细部署指南"
    fi
    ;;
  *)
    echo "❌ 无效选项，请重新运行脚本"
    exit 1
    ;;
esac

echo ""
echo "✅ 部署指南已显示"
echo "💡 提示: Railway 是最推荐的选项，几分钟即可完成部署"
echo "📚 更多信息请查看 deploy-cloud.md 文件"