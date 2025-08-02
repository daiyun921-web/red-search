# Red Search Backend

小红书博主推荐系统后端API服务

## 功能特性

- 🔐 **用户认证系统** - JWT令牌认证，支持访问令牌和刷新令牌
- 👥 **博主管理** - 博主信息的增删改查，支持批量导入和语义搜索
- 📋 **Brief管理** - 营销Brief的创建、编辑和文档解析
- 🤖 **智能推荐** - 基于语义相似度和多维度特征的博主推荐算法
- 📁 **文件上传** - 支持多种文档格式的上传和解析
- 🔍 **语义搜索** - 集成DeepSeek API进行文本向量化和语义匹配
- 📊 **数据统计** - 推荐效果统计和用户反馈分析

## 技术栈

- **Web框架**: FastAPI
- **数据库**: PostgreSQL + SQLAlchemy
- **缓存**: Redis
- **认证**: JWT (python-jose)
- **文档处理**: python-docx, PyPDF2, openpyxl
- **中文处理**: jieba, zhconv, pypinyin
- **机器学习**: scikit-learn, numpy
- **AI服务**: DeepSeek API

## 项目结构

```
backend/
├── app/
│   ├── api/
│   │   └── v1/
│   │       ├── endpoints/          # API端点
│   │       │   ├── auth.py        # 认证相关
│   │       │   ├── blogger.py     # 博主管理
│   │       │   ├── brief.py       # Brief管理
│   │       │   ├── recommendation.py # 推荐系统
│   │       │   └── upload.py      # 文件上传
│   │       └── api.py             # 路由聚合
│   ├── core/
│   │   ├── config.py              # 配置管理
│   │   ├── security.py            # 安全工具
│   │   └── deps.py                # 依赖注入
│   ├── db/
│   │   ├── base.py                # 数据库基础
│   │   ├── base_class.py          # 基础模型类
│   │   └── database.py            # 数据库连接
│   ├── models/                    # 数据模型
│   │   ├── user.py
│   │   ├── blogger.py
│   │   ├── brief.py
│   │   └── recommendation.py
│   ├── schemas/                   # Pydantic模式
│   │   ├── user.py
│   │   ├── blogger.py
│   │   ├── brief.py
│   │   └── recommendation.py
│   ├── services/                  # 业务逻辑
│   │   ├── user_service.py
│   │   ├── blogger_service.py
│   │   ├── brief_service.py
│   │   ├── recommendation_service.py
│   │   └── deepseek_service.py
│   ├── utils/                     # 工具函数
│   │   ├── document_parser.py
│   │   ├── text_processing.py
│   │   └── recommendation_algorithm.py
│   └── main.py                    # 应用入口
├── requirements.txt               # Python依赖
├── .env.example                  # 环境变量示例
└── README.md                     # 项目文档
```

## 快速开始

### 1. 环境准备

```bash
# 克隆项目
git clone <repository-url>
cd red-search/backend

# 创建虚拟环境
python -m venv venv
source venv/bin/activate  # Linux/Mac
# 或
venv\Scripts\activate     # Windows

# 安装依赖
pip install -r requirements.txt
```

### 2. 配置环境

```bash
# 复制环境变量文件
cp .env.example .env

# 编辑配置文件
vim .env
```

主要配置项：
- `DATABASE_URL`: PostgreSQL数据库连接
- `REDIS_URL`: Redis缓存连接
- `DEEPSEEK_API_KEY`: DeepSeek API密钥
- `SECRET_KEY`: JWT密钥

### 3. 数据库初始化

```bash
# 启动PostgreSQL和Redis服务
# 创建数据库
psql -U postgres -c "CREATE DATABASE red_search;"

# 运行数据库迁移（如果使用Alembic）
alembic upgrade head
```

### 4. 启动服务

```bash
# 开发模式启动
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

# 或使用Python直接运行
python -m app.main
```

### 5. 访问API文档

启动后访问：
- Swagger UI: http://localhost:8000/api/v1/docs
- ReDoc: http://localhost:8000/api/v1/redoc
- 健康检查: http://localhost:8000/health

## API接口

### 认证相关
- `POST /api/v1/auth/register` - 用户注册
- `POST /api/v1/auth/login` - 用户登录
- `POST /api/v1/auth/refresh` - 刷新令牌
- `GET /api/v1/auth/me` - 获取当前用户信息

### 博主管理
- `GET /api/v1/bloggers` - 获取博主列表
- `POST /api/v1/bloggers` - 创建博主
- `GET /api/v1/bloggers/{id}` - 获取博主详情
- `PUT /api/v1/bloggers/{id}` - 更新博主信息
- `DELETE /api/v1/bloggers/{id}` - 删除博主
- `POST /api/v1/bloggers/batch-import` - 批量导入博主
- `POST /api/v1/bloggers/search` - 语义搜索博主

### Brief管理
- `GET /api/v1/briefs` - 获取Brief列表
- `POST /api/v1/briefs` - 创建Brief
- `GET /api/v1/briefs/{id}` - 获取Brief详情
- `PUT /api/v1/briefs/{id}` - 更新Brief
- `DELETE /api/v1/briefs/{id}` - 删除Brief
- `POST /api/v1/briefs/{id}/upload-document` - 上传并解析文档

### 推荐系统
- `POST /api/v1/recommendations/generate` - 生成推荐
- `GET /api/v1/recommendations/batches/{id}` - 获取推荐批次
- `POST /api/v1/recommendations/feedback` - 提交反馈
- `POST /api/v1/recommendations/export` - 导出推荐结果

### 文件上传
- `POST /api/v1/upload/file` - 单文件上传
- `POST /api/v1/upload/batch` - 批量文件上传
- `GET /api/v1/upload/files` - 获取文件列表

## 推荐算法

系统采用多维度特征融合的推荐算法：

1. **语义相似度** (30%) - 基于DeepSeek embedding的文本语义匹配
2. **粉丝数匹配** (15%) - 根据Brief要求的粉丝数范围
3. **互动率评分** (20%) - 博主的平均互动率
4. **质量评分** (15%) - 博主的综合质量评分
5. **标签匹配** (10%) - 内容标签的匹配度
6. **城市匹配** (5%) - 地理位置匹配
7. **合作类型** (3%) - 合作方式匹配
8. **价格匹配** (2%) - 预算范围匹配

## 部署

### Docker部署

```bash
# 构建镜像
docker build -t red-search-backend .

# 运行容器
docker run -d \
  --name red-search-backend \
  -p 8000:8000 \
  --env-file .env \
  red-search-backend
```

### 生产环境

```bash
# 使用gunicorn启动
gunicorn app.main:app \
  --workers 4 \
  --worker-class uvicorn.workers.UvicornWorker \
  --bind 0.0.0.0:8000
```

## 开发指南

### 代码规范

```bash
# 代码格式化
black app/

# 代码检查
flake8 app/

# 类型检查
mypy app/
```

### 测试

```bash
# 运行测试
pytest

# 测试覆盖率
pytest --cov=app
```

## 许可证

MIT License

## 贡献

欢迎提交Issue和Pull Request！