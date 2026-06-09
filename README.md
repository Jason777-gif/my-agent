# 电力行业 AI Agent 服务

基于 Agno + FastAPI 的电力与新能源行业智能分析平台。

## 行业特色

| 分析维度 | 说明 |
|---------|------|
| **政策解读** | 国家发改委、能源局、电网公司政策文件分析 |
| **技术评估** | 光伏、风电、储能、氢能等技术路线分析 |
| **市场研究** | 电力市场交易、电价趋势、竞争格局 |
| **并网分析** | 新能源并网技术要求、消纳能力、稳定性 |

## 专业 Agent 团队

| Agent | 职责 | 专长 |
|-------|------|------|
| 政策分析师 | 政策解读与影响分析 | 双碳、电力市场改革、可再生能源配额 |
| 技术分析师 | 技术路线评估 | 储能技术、智能电网、并网技术 |
| 电力研究员 | 行业综合研究 | 电网运行、新能源发展、电力市场 |
| 报告专家 | 专业报告撰写 | 技术文档、政策报告、项目评估 |

## 通用说明

轻量级 AI Agent 服务 - 基于 CrewAI + FastAPI + SQLAlchemy 2.0

## 技术栈

| 组件 | 版本 | 说明 |
|------|------|------|
| Python | 3.10-3.11 | 运行时 |
| FastAPI | 0.115+ | Web 框架 |
| CrewAI | 0.86+ | Agent 框架 (不依赖 LangChain) |
| SQLAlchemy | 2.0+ | ORM |
| asyncpg | 0.30+ | PostgreSQL 异步驱动 |
| Loguru | 0.7+ | 日志 |
| Pydantic | 2.0+ | 数据校验 |

## 快速开始

### 1. 安装依赖

```bash
# 创建虚拟环境
python3.10 -m venv venv
source venv/bin/activate

# 安装依赖
pip install -e ".[dev]"
```

### 2. 配置环境变量

```bash
cp .env.example .env
# 编辑 .env 文件，填入你的 OpenAI API Key
```

### 3. 启动服务

```bash
# 开发模式 (热重载)
python main.py

# 或
uvicorn main:app --reload

# 生产模式
uvicorn main:app --host 0.0.0.0 --port 8000 --workers 4
```

### 4. 验证服务

```bash
curl http://localhost:8000/api/v1/health
```

## API 接口

### 执行分析任务

```bash
curl -X POST http://localhost:8000/api/v1/analysis   -H "Content-Type: application/json"   -d '{"topic": "人工智能在医疗领域的应用"}'
```

响应:
```json
{
  "success": true,
  "trace_id": "abc123...",
  "task_id": "uuid...",
  "result": "分析报告内容..."
}
```

### 查询任务详情

```bash
curl http://localhost:8000/api/v1/tasks/{task_id}
```

### 查询任务列表

```bash
curl "http://localhost:8000/api/v1/tasks?limit=10&offset=0"
```

## 项目结构

```
ai_agent_project/
├── main.py                 # 标准入口
├── pyproject.toml          # 依赖 + 打包配置
├── .env.example            # 环境变量模板
├── Dockerfile              # 容器镜像
├── docker-compose.yml      # 编排配置
├── app/
│   ├── api/v1/             # API 路由
│   ├── core/               # 配置、日志、数据库
│   ├── agents/             # CrewAI Agent 定义
│   ├── tasks/              # CrewAI Task 定义
│   ├── models/             # SQLAlchemy 模型
│   └── services/           # 业务逻辑
├── tests/                  # 测试
└── logs/                   # 日志文件
```

## 数据库

### 开发环境

SQLite (自动创建表)

### 生产环境

PostgreSQL + Alembic 迁移

```bash
# 初始化 Alembic
alembic init alembic

# 创建迁移
alembic revision --autogenerate -m "init"

# 执行迁移
alembic upgrade head
```

## Docker 部署

```bash
# 构建并启动
docker-compose up -d

# 查看日志
docker-compose logs -f app
```

## 打包

```bash
# 构建 wheel
python -m build

# 打包为可执行文件
pip install pyinstaller
pyinstaller --onefile main.py
```

## 日志

日志位于 `logs/` 目录:
- `app.log` - 结构化 JSON 日志
- `error.log` - 错误日志

控制台输出示例:
```
2024-01-15 10:30:45.123 | INFO     | main:create_app:45 | abc123 | 服务启动
2024-01-15 10:31:12.456 | INFO     | services.task:execute_analysis:58 | def456 | 开始执行分析任务
```

## 许可证

MIT
