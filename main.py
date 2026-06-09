"""
AI Agent Service - 标准 Web 服务入口

用法:
    开发: python main.py
    生产: uvicorn main:app --host 0.0.0.0 --port 8000 --workers 4
"""
import uvicorn
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.v1.endpoints import router as v1_router
from app.core.config import get_settings
from app.core.database import close_db, init_db
from app.core.logging import get_logger, setup_logging
from app.core.telemetry import setup_telemetry

settings = get_settings()
logger = get_logger("main")


@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    应用生命周期管理
    启动: 初始化日志、数据库、链路追踪
    关闭: 清理资源
    """
    # ===== 启动 =====
    setup_logging()
    logger.info("=" * 50)
    logger.info("🚀 服务启动 | name={} | env={} | debug={}",
                settings.app_name, settings.app_env, settings.debug)
    logger.info("=" * 50)

    setup_telemetry()
    await init_db()

    yield

    # ===== 关闭 =====
    logger.info("🛑 服务关闭中...")
    await close_db()
    logger.info("✅ 服务已安全关闭")


# 创建 FastAPI 应用
def create_app() -> FastAPI:
    """应用工厂 - 便于测试时创建实例"""
    app = FastAPI(
        title=settings.app_name,
        description="轻量级 AI Agent 服务 - 基于 CrewAI + FastAPI",
        version="0.1.0",
        docs_url="/docs" if not settings.is_production else None,
        redoc_url="/redoc" if not settings.is_production else None,
        lifespan=lifespan,
    )

    # CORS 配置
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"] if not settings.is_production else [],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    # 注册路由
    app.include_router(v1_router)

    return app


app = create_app()


def main():
    """主入口 - 开发环境直接运行"""
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=settings.debug,
        log_level=settings.log_level.lower(),
        access_log=settings.debug,
    )


if __name__ == "__main__":
    main()
