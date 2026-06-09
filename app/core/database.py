"""
数据库配置 - SQLAlchemy 2.0 异步
连接池管理、显式 session 控制
"""
from contextlib import asynccontextmanager
from typing import AsyncGenerator

from sqlalchemy import MetaData
from sqlalchemy.ext.asyncio import (
    AsyncSession,
    async_sessionmaker,
    create_async_engine,
)
from sqlalchemy.orm import declarative_base

from app.core.config import get_settings
from app.core.logging import get_logger

logger = get_logger("database")

# 命名约定 - 自动约束命名
convention = {
    "ix": "ix_%(column_0_label)s",
    "uq": "uq_%(table_name)s_%(column_0_name)s",
    "ck": "ck_%(table_name)s_%(constraint_name)s",
    "fk": "fk_%(table_name)s_%(column_0_name)s_%(referred_table_name)s",
    "pk": "pk_%(table_name)s",
}

metadata = MetaData(naming_convention=convention)
Base = declarative_base(metadata=metadata)

# 引擎和 session 工厂 (延迟初始化)
_engine = None
_async_session_maker = None


def get_engine():
    """获取或创建数据库引擎"""
    global _engine
    if _engine is None:
        settings = get_settings()
        _engine = create_async_engine(
            settings.database_url,
            pool_size=settings.database_pool_size,
            max_overflow=settings.database_max_overflow,
            pool_pre_ping=True,      # 连接健康检查
            pool_recycle=3600,       # 1小时回收连接
            echo=settings.debug,     # 调试模式打印 SQL
            future=True,
        )
        logger.info(
            "数据库引擎初始化 | pool_size={} | max_overflow={}",
            settings.database_pool_size,
            settings.database_max_overflow,
        )
    return _engine


def get_session_maker():
    """获取 session 工厂"""
    global _async_session_maker
    if _async_session_maker is None:
        _async_session_maker = async_sessionmaker(
            get_engine(),
            class_=AsyncSession,
            expire_on_commit=False,  # 提交后不过期，避免懒加载问题
            autoflush=False,         # 手动控制 flush
        )
    return _async_session_maker


@asynccontextmanager
async def get_db_session() -> AsyncGenerator[AsyncSession, None]:
    """
    获取数据库 session 上下文管理器
    用法:
        async with get_db_session() as session:
            result = await session.execute(...)
    """
    session = get_session_maker()()
    try:
        yield session
        await session.commit()
    except Exception:
        await session.rollback()
        raise
    finally:
        await session.close()


async def init_db() -> None:
    """初始化数据库 - 创建所有表"""
    engine = get_engine()
    async with engine.begin() as conn:
        # 生产环境建议使用 Alembic 迁移，不要 auto create
        if get_settings().app_env == "development":
            await conn.run_sync(Base.metadata.create_all)
            logger.info("数据库表已创建 (开发模式)")
        else:
            logger.info("生产环境请使用 Alembic 迁移")


async def close_db() -> None:
    """关闭数据库连接"""
    global _engine
    if _engine:
        await _engine.dispose()
        _engine = None
        logger.info("数据库连接已关闭")
