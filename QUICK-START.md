# 🚀 Red Search 快速开始指南

欢迎使用 Red Search！本指南将帮助您快速发布项目到 GitHub 并部署到云端。

## 🎯 两种使用方式

### 方式一：一键发布到 GitHub（推荐）

```bash
# 在项目根目录运行
./publish-to-github.sh
```

这个脚本会自动：
- ✅ 初始化 Git 仓库
- ✅ 配置用户信息
- ✅ 创建 .gitignore 文件
- ✅ 提交代码
- ✅ 指导您创建 GitHub 仓库
- ✅ 推送代码到 GitHub

### 方式二：手动操作

如果您喜欢手动控制每个步骤，请查看 `GITHUB-DEPLOY.md` 详细指南。

## 🌐 云端部署选项

发布到 GitHub 后，选择以下任一平台部署：

### 🚄 Railway（最推荐）
- **优势**：简单易用，自动检测 Dockerfile
- **免费额度**：每月 $5 免费额度
- **部署步骤**：
  1. 访问 [railway.app](https://railway.app)
  2. 用 GitHub 登录
  3. 选择 "Deploy from GitHub repo"
  4. 选择您的 `red-search` 仓库
  5. 设置根目录为 `backend`
  6. 自动部署完成！

### ⚡ Vercel（前端友好）
- **优势**：全球 CDN，适合前端
- **免费额度**：个人项目免费
- **部署步骤**：
  1. 访问 [vercel.com](https://vercel.com)
  2. 用 GitHub 登录
  3. 导入您的仓库
  4. 设置根目录为 `backend`
  5. 自动检测 `vercel.json` 配置

### 🎨 Render（稳定可靠）
- **优势**：稳定，支持数据库
- **免费额度**：750 小时/月
- **部署步骤**：
  1. 访问 [render.com](https://render.com)
  2. 用 GitHub 登录
  3. 创建 Web Service
  4. 连接您的仓库
  5. 配置构建和启动命令

## 🛠️ 本地开发（可选）

如果您想在本地运行项目：

```bash
# 快速启动（SQLite 版本）
cd backend
./start-lite.sh

# 完整版本（PostgreSQL）
./start.sh
```

## 📁 项目结构

```
red-search/
├── backend/                 # 后端 API
│   ├── app/                # 应用代码
│   ├── Dockerfile          # Docker 配置
│   ├── requirements-lite.txt # 轻量级依赖
│   ├── start-lite.sh       # 快速启动脚本
│   └── deploy.sh           # 部署脚本
├── frontend/               # 前端界面
├── docs/                   # 文档
├── GITHUB-DEPLOY.md        # GitHub 发布详细指南
├── CLOUD-DEPLOY.md         # 云端部署详细指南
└── publish-to-github.sh    # 一键发布脚本
```

## 🔧 环境变量配置

部署时需要设置以下环境变量：

```bash
# 数据库（SQLite 版本）
DATABASE_URL=sqlite:///./red_search.db

# 安全配置
SECRET_KEY=your-secret-key-here
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30

# CORS 配置
CORS_ORIGINS=*
```

## 🎉 成功部署后

部署完成后，您将获得一个 API 地址，可以访问：

- `GET /` - API 欢迎页面
- `GET /docs` - Swagger API 文档
- `POST /api/search` - 搜索接口
- `POST /api/upload` - 文件上传接口

## 🆘 需要帮助？

1. **发布问题**：查看 `GITHUB-DEPLOY.md`
2. **部署问题**：查看 `CLOUD-DEPLOY.md`
3. **本地运行问题**：查看 `backend/README.md`
4. **其他问题**：提供具体错误信息，我会帮助解决

## 📋 检查清单

- [ ] 运行 `./publish-to-github.sh` 发布到 GitHub
- [ ] 选择云端部署平台（推荐 Railway）
- [ ] 配置环境变量
- [ ] 测试 API 接口
- [ ] 部署前端（可选）

---

**🎯 推荐流程**：发布到 GitHub → Railway 部署 → 测试 API → 完成！

整个过程大约需要 5-10 分钟，无需本地环境配置。