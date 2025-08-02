# GitHub 发布指南 - Red Search 项目

本指南将帮助您将 Red Search 项目发布到 GitHub，并连接到云端部署平台。

## 📋 前置准备

1. **GitHub 账号**：确保您有 GitHub 账号
2. **Git 安装**：确保本地已安装 Git
   ```bash
   git --version
   ```
   如果没有安装，请访问 [git-scm.com](https://git-scm.com/) 下载安装

## 🚀 发布步骤

### 步骤 1：初始化 Git 仓库

在项目根目录下执行：

```bash
cd /Users/daiyun/Documents/red-search
git init
```

### 步骤 2：配置 Git 用户信息（首次使用）

```bash
git config --global user.name "您的用户名"
git config --global user.email "您的邮箱@example.com"
```

### 步骤 3：创建 .gitignore 文件

```bash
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
```

### 步骤 4：添加文件到 Git

```bash
git add .
git status  # 查看将要提交的文件
```

### 步骤 5：提交代码

```bash
git commit -m "Initial commit: Red Search project with backend and frontend"
```

### 步骤 6：在 GitHub 创建仓库

1. 打开 [GitHub](https://github.com)
2. 点击右上角的 "+" 号，选择 "New repository"
3. 填写仓库信息：
   - **Repository name**: `red-search`
   - **Description**: `Red Search - AI-powered search and document processing platform`
   - **Visibility**: 选择 Public 或 Private
   - **不要勾选** "Initialize this repository with a README"
4. 点击 "Create repository"

### 步骤 7：连接本地仓库到 GitHub

复制 GitHub 提供的仓库 URL，然后执行：

```bash
git remote add origin https://github.com/您的用户名/red-search.git
git branch -M main
git push -u origin main
```

## 🔄 后续更新流程

当您修改代码后，使用以下命令更新：

```bash
git add .
git commit -m "描述您的更改"
git push
```

## 🌐 连接云端部署

### Railway 部署

1. 访问 [Railway](https://railway.app)
2. 使用 GitHub 账号登录
3. 点击 "New Project"
4. 选择 "Deploy from GitHub repo"
5. 选择您的 `red-search` 仓库
6. 选择 `backend` 目录作为根目录
7. Railway 会自动检测 `Dockerfile` 并开始部署

### Vercel 部署

1. 访问 [Vercel](https://vercel.com)
2. 使用 GitHub 账号登录
3. 点击 "New Project"
4. 选择您的 `red-search` 仓库
5. 设置 Root Directory 为 `backend`
6. Vercel 会自动检测 `vercel.json` 配置

### Render 部署

1. 访问 [Render](https://render.com)
2. 使用 GitHub 账号登录
3. 点击 "New +" → "Web Service"
4. 连接您的 GitHub 仓库
5. 设置：
   - **Root Directory**: `backend`
   - **Build Command**: `pip install -r requirements-lite.txt`
   - **Start Command**: `uvicorn main:app --host 0.0.0.0 --port $PORT`

## 📝 常用 Git 命令

```bash
# 查看状态
git status

# 查看提交历史
git log --oneline

# 查看远程仓库
git remote -v

# 拉取最新代码
git pull

# 查看分支
git branch

# 创建新分支
git checkout -b feature/new-feature

# 切换分支
git checkout main
```

## 🔧 故障排除

### 推送被拒绝

如果遇到推送被拒绝的错误：

```bash
git pull --rebase origin main
git push
```

### 忘记添加 .gitignore

如果已经提交了不应该提交的文件：

```bash
git rm --cached 文件名
git commit -m "Remove unwanted files"
```

### 修改最后一次提交信息

```bash
git commit --amend -m "新的提交信息"
```

## 🎯 下一步

1. **发布到 GitHub** ✅
2. **选择云端部署平台**（推荐 Railway）
3. **配置环境变量**
4. **测试部署的 API**
5. **部署前端**（可选）

## 📞 需要帮助？

如果在发布过程中遇到问题，请提供具体的错误信息，我会帮助您解决。

---

**提示**：首次发布后，您就可以使用 GitHub 仓库连接到各种云端部署平台，实现自动部署功能。