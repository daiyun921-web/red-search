#!/bin/bash

# Red Search - GitHub 发布脚本
# 自动化发布项目到 GitHub

set -e  # 遇到错误立即退出

echo "🚀 Red Search GitHub 发布助手"
echo "================================"

# 检查是否在正确的目录
if [ ! -f "README.md" ]; then
    echo "❌ 错误：请在 red-search 项目根目录下运行此脚本"
    exit 1
fi

# 检查 Git 是否安装
if ! command -v git &> /dev/null; then
    echo "❌ 错误：Git 未安装，请先安装 Git"
    echo "   下载地址：https://git-scm.com/"
    exit 1
fi

# 检查是否已经是 Git 仓库
if [ ! -d ".git" ]; then
    echo "📦 初始化 Git 仓库..."
    git init
    echo "✅ Git 仓库初始化完成"
else
    echo "✅ 检测到现有 Git 仓库"
fi

# 检查 Git 用户配置
if [ -z "$(git config --global user.name)" ] || [ -z "$(git config --global user.email)" ]; then
    echo "⚙️  配置 Git 用户信息"
    read -p "请输入您的 GitHub 用户名: " username
    read -p "请输入您的邮箱地址: " email
    
    git config --global user.name "$username"
    git config --global user.email "$email"
    echo "✅ Git 用户信息配置完成"
fi

# 创建 .gitignore 文件（如果不存在）
if [ ! -f ".gitignore" ]; then
    echo "📝 创建 .gitignore 文件..."
    cat > .gitignore << 'EOF'
# Python
__pycache__/
*.py[cod]
*$py.class
*.so
.Python
build/
develop-eggs/
dist/
downloads/
eggs/
.eggs/
lib/
lib64/
parts/
sdist/
var/
wheels/
*.egg-info/
.installed.cfg
*.egg

# Virtual Environment
venv/
env/
ENV/

# Environment Variables
.env
.env.local
.env.production

# IDE
.vscode/
.idea/
*.swp
*.swo
*~

# OS
.DS_Store
.DS_Store?
._*
.Spotlight-V100
.Trashes
ehthumbs.db
Thumbs.db

# Logs
logs/
*.log

# Database
*.db
*.sqlite
*.sqlite3

# Uploads
uploads/
temp/

# Node.js (for frontend)
node_modules/
npm-debug.log*
yarn-debug.log*
yarn-error.log*
.npm
.yarn-integrity

# Build outputs
dist/
build/
EOF
    echo "✅ .gitignore 文件创建完成"
fi

# 添加文件到 Git
echo "📁 添加文件到 Git..."
git add .

# 显示将要提交的文件
echo "📋 将要提交的文件："
git status --short

# 提交代码
echo ""
read -p "请输入提交信息 (默认: Initial commit): " commit_message
if [ -z "$commit_message" ]; then
    commit_message="Initial commit: Red Search project with backend and frontend"
fi

echo "💾 提交代码..."
git commit -m "$commit_message"
echo "✅ 代码提交完成"

# 检查是否已经添加了远程仓库
if git remote get-url origin &> /dev/null; then
    echo "✅ 检测到现有远程仓库"
    remote_url=$(git remote get-url origin)
    echo "   远程仓库: $remote_url"
    
    echo "🚀 推送到 GitHub..."
    git push -u origin main 2>/dev/null || git push -u origin master
    echo "✅ 推送完成！"
else
    echo ""
    echo "🌐 现在需要在 GitHub 创建仓库"
    echo "================================"
    echo "1. 打开 https://github.com"
    echo "2. 点击右上角的 '+' 号，选择 'New repository'"
    echo "3. 仓库名称填写: red-search"
    echo "4. 描述填写: Red Search - AI-powered search platform"
    echo "5. 选择 Public 或 Private"
    echo "6. 不要勾选 'Initialize this repository with a README'"
    echo "7. 点击 'Create repository'"
    echo ""
    
    read -p "创建完成后，请输入 GitHub 仓库 URL (例如: https://github.com/username/red-search.git): " repo_url
    
    if [ -n "$repo_url" ]; then
        echo "🔗 连接到远程仓库..."
        git remote add origin "$repo_url"
        git branch -M main
        
        echo "🚀 推送到 GitHub..."
        git push -u origin main
        echo "✅ 推送完成！"
    else
        echo "❌ 未提供仓库 URL，请手动执行："
        echo "   git remote add origin YOUR_REPO_URL"
        echo "   git branch -M main"
        echo "   git push -u origin main"
    fi
fi

echo ""
echo "🎉 恭喜！项目已成功发布到 GitHub"
echo "================================"
echo "📋 下一步操作："
echo "1. 访问您的 GitHub 仓库查看代码"
echo "2. 选择云端部署平台："
echo "   • Railway: https://railway.app (推荐)"
echo "   • Vercel: https://vercel.com"
echo "   • Render: https://render.com"
echo "3. 运行部署脚本: ./deploy.sh"
echo ""
echo "📖 详细部署指南请查看: CLOUD-DEPLOY.md"
echo "📖 GitHub 使用指南请查看: GITHUB-DEPLOY.md"
echo ""
echo "🔄 后续更新代码时，只需运行："
echo "   git add ."
echo "   git commit -m \"更新描述\""
echo "   git push"
echo ""
echo "✨ 祝您使用愉快！"