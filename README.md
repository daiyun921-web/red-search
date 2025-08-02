# 小红书博主匹配推荐工具

基于AI的智能博主推荐系统，通过解析品牌Brief和博主画像，实现高精度的博主匹配推荐。

## 项目概述

本工具旨在帮助小红书商业化团队快速筛选与品牌Brief高度匹配的创作者，提升选博主效率≥70%，命中率≥60%。

## 技术栈

### 后端
- Python 3.9+
- FastAPI
- PostgreSQL
- Elasticsearch
- Milvus向量库
- DeepSeek LLM API
- Celery异步任务

### 前端
- React 18
- Ant Design
- Vite
- TypeScript

## 核心功能

1. **数据导入**：支持博主表单批量上传和解析
2. **Brief解析**：基于DeepSeek LLM的文档智能解析
3. **智能匹配**：多维度特征工程和相似度计算
4. **结果呈现**：可视化推荐列表和筛选导出
5. **反馈学习**：支持用户反馈的模型优化

## 快速开始

### 环境要求
- Node.js 16+
- Python 3.9+
- PostgreSQL 13+
- Redis 6+

### 安装依赖

```bash
# 安装前端依赖
cd frontend
npm install

# 安装后端依赖
cd ../backend
pip install -r requirements.txt
```

### 环境配置

复制环境变量文件并配置：
```bash
cp backend/.env.example backend/.env
```

配置DeepSeek API密钥：
```
DEEPSEEK_API_KEY=sk-67f0e8fb373e49babefef86cba4bac4f
```

### 启动服务

```bash
# 启动后端服务
cd backend
uvicorn main:app --reload --port 8000

# 启动前端服务
cd frontend
npm run dev
```

## 项目结构

```
red-search/
├── frontend/          # React前端应用
├── backend/           # FastAPI后端服务
├── docs/             # 项目文档
├── scripts/          # 部署和工具脚本
└── README.md         # 项目说明
```

## 开发指南

详细的开发文档请参考 `docs/` 目录。

## 许可证

MIT License