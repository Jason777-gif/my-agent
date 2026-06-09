"""
日志配置 - Loguru
支持结构化日志、链路追踪、自动轮转
"""
import sys
from typing import Optional

from loguru import logger

from app.core.config import get_settings


def setup_logging() -> None:
    """初始化日志系统"""
    settings = get_settings()

    # 移除默认 handler
    logger.remove()

    # 控制台输出 - 开发环境可读格式
    console_format = (
        "<green>{time:YYYY-MM-DD HH:mm:ss.SSS}</green> | "
        "<level>{level: <8}</level> | "
        "<cyan>{name}</cyan>:<cyan>{function}</cyan>:<cyan>{line}</cyan> | "
        "<yellow>{extra[trace_id]}</yellow> | "
        "{message}"
    )

    # 添加 filter，确保没有 trace_id 的日志自动加上
    def add_trace_id(record):
        if "trace_id" not in record["extra"]:
            record["extra"]["trace_id"] = "-"
        return True

    logger.add(
        sys.stdout,
        format=console_format,
        level=settings.log_level,
        colorize=True,
        enqueue=True,
        backtrace=settings.debug,
        diagnose=settings.debug,
        filter=add_trace_id,
    )

    # 文件输出 - JSON 结构化格式 (生产环境)
    if settings.is_production:
        logger.add(
            "logs/app.log",
            rotation="100 MB",
            retention="30 days",
            compression="gz",
            format="{time} | {level} | {name}:{function}:{line} | {extra} | {message}",
            serialize=True,
            level="INFO",
            enqueue=True,
            filter=add_trace_id,
        )

        logger.add(
            "logs/error.log",
            rotation="50 MB",
            retention="60 days",
            compression="gz",
            format="{time} | {level} | {name}:{function}:{line} | {extra} | {message}",
            serialize=True,
            level="ERROR",
            enqueue=True,
            filter=add_trace_id,
        )

    logger.info("日志系统初始化完成 | level={}", settings.log_level)


def get_logger(name: Optional[str] = None):
    """获取带 trace_id 上下文的 logger"""
    return logger.bind(trace_id="-", component=name or "app")


class LogContext:
    """日志上下文管理器 - 自动注入 trace_id"""

    def __init__(self, trace_id: str, **extra):
        self.trace_id = trace_id
        self.extra = extra
        self._logger = None

    def __enter__(self):
        self._logger = logger.bind(trace_id=self.trace_id, **self.extra)
        return self._logger

    def __exit__(self, exc_type, exc_val, exc_tb):
        if exc_val:
            self._logger.error(
                "异常退出 | type={} | msg={}",
                exc_type.__name__ if exc_type else "None",
                str(exc_val),
            )
        return False