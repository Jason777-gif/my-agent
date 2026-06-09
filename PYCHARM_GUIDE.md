# PyCharm 2025.3.2 快速启动指南

## 1. 打开项目

```
File → Open → 选择 ai_agent_project 文件夹
```

## 2. 配置 Python 解释器

```
File → Settings → Project: ai_agent_project → Python Interpreter

点击齿轮图标 → Add...
→ Virtualenv Environment → New
→ Base interpreter: 选择你的 python3.10 路径
→ Location: 默认即可 (项目目录下 .venv)
→ OK
```

## 3. 安装依赖

**方式 A：PyCharm 终端 (推荐)**

底部工具栏点击 `Terminal`，执行：
```bash
pip install -e ".[dev]"
```

**方式 B：PyCharm 包管理器**
```
File → Settings → Project → Python Interpreter
点击 + 号，搜索安装:
- fastapi
- uvicorn[standard]
- crewai
- sqlalchemy[asyncio]
- asyncpg
- loguru
- pydantic-settings
- pytest-asyncio
```

## 4. 配置运行环境

### 4.1 创建环境变量文件

在项目根目录右键 → New → File → 命名为 `.env`

复制 `.env.example` 内容，填入你的 API Key：
```
OPENAI_API_KEY=sk-your-key-here
DATABASE_URL=sqlite+aiosqlite:///./agent.db
LOG_LEVEL=DEBUG
```

### 4.2 创建运行配置

```
右上角运行配置下拉框 → Edit Configurations...
→ + 号 → Python

Name: AI Agent Service
Script path: 选择 main.py
Working directory: 项目根目录
Environment variables: 点击右侧图标，选择 .env 文件
→ OK
```

## 5. 运行服务

```
点击右上角绿色播放按钮 (▶) 或按 Shift+F10
```

看到控制台输出：
```
🚀 服务启动 | name=AI Agent Service | env=development | debug=True
```

访问 http://localhost:8000/docs 查看 API 文档

## 6. 调试运行

```
点击右上角虫子图标 (🐛) 或按 Shift+F9
```

在代码行号处点击设置断点，请求时会自动暂停

## 7. 运行测试

```
右键 tests/ 文件夹 → Run 'pytest in tests'
```

或终端执行：
```bash
pytest tests/ -v
```

## 8. 代码格式化 (Black)

```
右键代码编辑器 → Reformat Code (Ctrl+Alt+L)
```

或终端：
```bash
black app/ tests/
```

## 9. 常用快捷键

| 操作 | 快捷键 |
|------|--------|
| 运行 | Shift+F10 |
| 调试 | Shift+F9 |
| 格式化代码 | Ctrl+Alt+L |
| 查找文件 | 双击 Shift |
| 转到定义 | Ctrl+B |
| 重构重命名 | Shift+F6 |
| 终端 | Alt+F12 |
| 最近文件 | Ctrl+E |

## 10. 推荐 PyCharm 插件

```
File → Settings → Plugins → Marketplace
```

搜索安装：
- **.env files support** - .env 文件高亮
- **Rainbow Brackets** - 彩虹括号
- **Markdown** - Markdown 预览
- **Ruff** - Python 代码检查 (替代 pylint)

## 11. 常见问题

### Q: 导入报错 "No module named 'app'"
**解决**：确保项目根目录标记为 Sources Root
```
右键项目根目录 → Mark Directory as → Sources Root
```

### Q: asyncpg 安装失败
**解决**：macOS 需要安装 postgresql
```bash
brew install postgresql
```
Windows 需要 Visual C++ Build Tools

### Q: CrewAI 下载模型很慢
**解决**：使用国内镜像或本地 Ollama
```
# .env 中配置本地模型
LOCAL_MODEL_URL=http://localhost:11434
LOCAL_MODEL=llama3.2
```

### Q: SQLite 数据库文件在哪里
**解决**：默认在项目根目录 `agent.db`，可在 `.env` 中修改路径
