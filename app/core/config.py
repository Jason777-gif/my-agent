"""
应用配置 - Pydantic Settings 管理
支持 .env 文件和环境变量覆盖
"""
from functools import lru_cache
from typing import Optional

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """应用配置类"""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",  # 忽略未定义的环境变量
    )

    # 应用信息
    app_name: str = Field(default="AI Agent Service", alias="APP_NAME")
    app_env: str = Field(default="development", alias="APP_ENV")
    debug: bool = Field(default=False, alias="DEBUG")
    log_level: str = Field(default="INFO", alias="LOG_LEVEL")

    # 数据库
    database_url: str = Field(
        default="sqlite+aiosqlite:///./agent.db",
        alias="DATABASE_URL",
    )
    database_pool_size: int = Field(default=10, alias="DATABASE_POOL_SIZE")
    database_max_overflow: int = Field(default=20, alias="DATABASE_MAX_OVERFLOW")

    # OpenAI
    openai_api_key: Optional[str] = Field(default=None, alias="OPENAI_API_KEY")
    openai_model: str = Field(default="gpt-4o-mini", alias="OPENAI_MODEL")
    openai_base_url: Optional[str] = Field(default=None, alias="OPENAI_BASE_URL")

    # 本地模型 (Ollama)
    local_model_url: str = Field(
        default="http://localhost:11434",
        alias="LOCAL_MODEL_URL",
    )
    local_model: str = Field(default="llama3.2", alias="LOCAL_MODEL")

    # 链路追踪
    otel_exporter_otlp_endpoint: Optional[str] = Field(
        default=None,
        alias="OTEL_EXPORTER_OTLP_ENDPOINT",
    )
    otel_service_name: str = Field(
        default="ai-agent-service",
        alias="OTEL_SERVICE_NAME",
    )

    @property
    def is_production(self) -> bool:
        return self.app_env.lower() == "production"

    @property
    def is_sqlite(self) -> bool:
        return "sqlite" in self.database_url.lower()


@lru_cache()
def get_settings() -> Settings:
    """获取配置单例 - 缓存避免重复读取"""
    return Settings()
