# Red Search Backend - 云端部署指南

基于浏览器的云端部署方案，无需本地安装任何环境。

## 🚀 快速部署选项

### 1. Railway 部署 (推荐)

**最简单的一键部署方式**

1. 访问 [Railway.app](https://railway.app)
2. 使用 GitHub 账号登录
3. 点击 "Deploy from GitHub repo"
4. 选择你的 red-search 仓库
5. Railway 会自动检测 Dockerfile 并部署
6. 部署完成后获得公网访问地址

**环境变量配置：**
```bash
DATABASE_URL=sqlite:///./app.db
SECRET_KEY=your-railway-secret-key
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30
```

### 2. Render 部署

1. 访问 [Render.com](https://render.com)
2. 连接 GitHub 仓库
3. 选择 "Web Service"
4. 配置构建命令：`pip install -r requirements-lite.txt`
5. 配置启动命令：`uvicorn app.main:app --host 0.0.0.0 --port $PORT`

### 3. Heroku 部署

创建 `Procfile`：
```
web: uvicorn app.main:app --host 0.0.0.0 --port $PORT
```

部署步骤：
```bash
# 安装 Heroku CLI
# 登录 Heroku
heroku login

# 创建应用
heroku create red-search-backend

# 设置环境变量
heroku config:set SECRET_KEY=your-secret-key
heroku config:set DATABASE_URL=sqlite:///./app.db

# 部署
git push heroku main
```

### 4. Vercel 部署

创建 `vercel.json`：
```json
{
  "builds": [
    {
      "src": "app/main.py",
      "use": "@vercel/python"
    }
  ],
  "routes": [
    {
      "src": "/(.*)",
      "dest": "app/main.py"
    }
  ]
}
```

### 5. Google Cloud Run 部署

```bash
# 构建并推送镜像
gcloud builds submit --tag gcr.io/PROJECT_ID/red-search-backend

# 部署到 Cloud Run
gcloud run deploy red-search-backend \
  --image gcr.io/PROJECT_ID/red-search-backend \
  --platform managed \
  --region us-central1 \
  --allow-unauthenticated
```

## 🌐 在线开发环境

### 1. GitHub Codespaces

1. 在 GitHub 仓库页面点击 "Code" > "Codespaces"
2. 创建新的 Codespace
3. 自动配置开发环境
4. 运行 `./start-lite.sh` 启动服务

### 2. Gitpod

1. 在仓库 URL 前加上 `gitpod.io/#`
2. 例如：`gitpod.io/#https://github.com/your-username/red-search`
3. 自动启动在线 IDE

### 3. Replit

1. 访问 [Replit.com](https://replit.com)
2. 导入 GitHub 仓库
3. 自动检测 Python 项目
4. 点击 "Run" 启动服务

## 📱 移动端访问

部署完成后，你可以通过以下方式在任何设备上访问：

- **API 文档**: `https://your-app-url.com/docs`
- **健康检查**: `https://your-app-url.com/health`
- **API 接口**: `https://your-app-url.com/api/v1/`

## 🔧 配置说明

### 环境变量

```bash
# 必需配置
SECRET_KEY=your-secret-key-here
DATABASE_URL=sqlite:///./app.db

# 可选配置
CORS_ORIGINS=*
DEBUG=false
LOG_LEVEL=info
```

### 数据库

- **开发环境**: SQLite (无需额外配置)
- **生产环境**: 可升级到 PostgreSQL

## 🚀 一键部署按钮

[![Deploy on Railway](https://railway.app/button.svg)](https://railway.app/new/template?template=https://github.com/your-username/red-search)

[![Deploy to Render](https://render.com/images/deploy-to-render-button.svg)](https://render.com/deploy)

[![Deploy](https://www.herokucdn.com/deploy/button.svg)](https://heroku.com/deploy)

## 💡 提示

1. **Railway** 是最推荐的选项，部署简单且有免费额度
2. **GitHub Codespaces** 适合在线开发和测试
3. **Render** 提供免费的 PostgreSQL 数据库
4. 所有平台都支持自动 HTTPS 和自定义域名

选择任一平台，几分钟内即可获得一个完全可用的在线 API 服务！