# 🌐 Red Search Backend - 云端部署快速指南

**无需本地安装，直接在浏览器中部署和使用！**

## 🚀 最快部署方式 (3分钟)

### 方案一：Railway 一键部署 ⭐ 推荐

1. **点击部署按钮**：
   [![Deploy on Railway](https://railway.app/button.svg)](https://railway.app/new/template)

2. **或手动部署**：
   - 访问 [railway.app](https://railway.app)
   - 使用 GitHub 登录
   - 点击 "Deploy from GitHub repo"
   - 选择此仓库
   - 等待自动部署完成

3. **获得访问地址**：
   - 部署完成后获得类似 `https://your-app.railway.app` 的地址
   - API 文档：`https://your-app.railway.app/docs`

### 方案二：Vercel 部署

1. **一键部署**：
   [![Deploy with Vercel](https://vercel.com/button)](https://vercel.com/new/clone)

2. **手动部署**：
   - 访问 [vercel.com](https://vercel.com)
   - 导入 GitHub 仓库
   - 自动检测配置并部署

### 方案三：Render 部署

1. **访问** [render.com](https://render.com)
2. **连接** GitHub 仓库
3. **选择** "Web Service"
4. **配置**：
   - 构建命令：`pip install -r requirements-lite.txt`
   - 启动命令：`uvicorn app.main:app --host 0.0.0.0 --port $PORT`

## 🛠️ 在线开发环境

### GitHub Codespaces

1. 在 GitHub 仓库页面点击 "Code" → "Codespaces"
2. 创建新的 Codespace
3. 等待环境自动配置
4. 在终端运行：`./start-lite.sh`
5. 点击弹出的端口转发链接访问服务

### Gitpod

1. 在仓库 URL 前加上 `gitpod.io/#`
2. 例如：`gitpod.io/#https://github.com/your-username/red-search`
3. 自动启动在线 IDE 和服务

## 📱 部署后的使用

部署完成后，你将获得：

- **API 服务地址**：`https://your-app.platform.com`
- **交互式 API 文档**：`https://your-app.platform.com/docs`
- **健康检查**：`https://your-app.platform.com/health`

### 主要功能端点

```bash
# 用户认证
POST /api/v1/auth/login
POST /api/v1/auth/register

# 博主管理
GET /api/v1/bloggers/
POST /api/v1/bloggers/

# Brief 管理
GET /api/v1/briefs/
POST /api/v1/briefs/

# 智能推荐
POST /api/v1/recommendations/generate
GET /api/v1/recommendations/

# 文件上传
POST /api/v1/upload/
```

## 🔧 环境配置

大部分平台会自动配置，如需手动设置环境变量：

```bash
DATABASE_URL=sqlite:///./app.db
SECRET_KEY=your-secret-key-here
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30
CORS_ORIGINS=*
```

## 🎯 快速测试

部署完成后，访问 `/docs` 端点测试 API：

1. **健康检查**：GET `/health`
2. **注册用户**：POST `/api/v1/auth/register`
3. **登录获取令牌**：POST `/api/v1/auth/login`
4. **上传文件**：POST `/api/v1/upload/`

## 💡 平台对比

| 平台 | 部署难度 | 免费额度 | 自定义域名 | 数据库 |
|------|----------|----------|------------|--------|
| Railway | ⭐⭐⭐⭐⭐ | 500小时/月 | ✅ | SQLite |
| Vercel | ⭐⭐⭐⭐ | 100GB/月 | ✅ | SQLite |
| Render | ⭐⭐⭐ | 750小时/月 | ✅ | PostgreSQL |
| Heroku | ⭐⭐ | 550小时/月 | ✅ | PostgreSQL |

## 🚀 一键部署脚本

如果你有本地环境，也可以运行：

```bash
./deploy.sh
```

选择你喜欢的部署平台，脚本会提供详细指导。

## 📞 获取帮助

- 查看 `deploy-cloud.md` 获取详细部署指南
- 访问 `/docs` 查看完整 API 文档
- 检查 `logs/` 目录查看运行日志

**🎉 现在你可以在任何设备的浏览器中访问和使用 Red Search Backend 了！**