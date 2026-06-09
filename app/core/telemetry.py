"""
链路追踪配置 - OpenTelemetry (可选)
不依赖外部服务时自动降级为 noop
"""
from typing import Optional

from app.core.config import get_settings
from app.core.logging import get_logger

logger = get_logger("telemetry")

# 尝试导入 opentelemetry，未安装时优雅降级
try:
    from opentelemetry import trace
    from opentelemetry.sdk.trace import TracerProvider
    from opentelemetry.sdk.trace.export import BatchSpanProcessor
    from opentelemetry.sdk.resources import Resource, SERVICE_NAME
    from opentelemetry.exporter.otlp.proto.grpc.trace_exporter import OTLPSpanExporter
    from opentelemetry.trace import Status, StatusCode

    OTEL_AVAILABLE = True
except ImportError:
    OTEL_AVAILABLE = False
    logger.warning("OpenTelemetry 未安装，链路追踪功能已禁用")

_tracer: Optional[object] = None


def setup_telemetry() -> None:
    """初始化链路追踪"""
    if not OTEL_AVAILABLE:
        return

    settings = get_settings()
    if not settings.otel_exporter_otlp_endpoint:
        logger.info("未配置 OTEL_ENDPOINT，链路追踪未启用")
        return

    try:
        resource = Resource.create({SERVICE_NAME: settings.otel_service_name})
        provider = TracerProvider(resource=resource)

        exporter = OTLPSpanExporter(endpoint=settings.otel_exporter_otlp_endpoint)
        processor = BatchSpanProcessor(exporter)
        provider.add_span_processor(processor)

        trace.set_tracer_provider(provider)

        global _tracer
        _tracer = trace.get_tracer(__name__)

        logger.info(
            "链路追踪已启用 | endpoint={} | service={}",
            settings.otel_exporter_otlp_endpoint,
            settings.otel_service_name,
        )
    except Exception as e:
        logger.error("链路追踪初始化失败: {}", e)


def get_tracer():
    """获取 tracer 实例"""
    if not OTEL_AVAILABLE or _tracer is None:
        return None
    return _tracer


def create_span(name: str, attributes: Optional[dict] = None):
    """创建追踪 span 的装饰器/上下文"""
    tracer = get_tracer()
    if tracer is None:
        # 返回一个模拟的上下文管理器
        class NoopSpan:
            def __enter__(self):
                return self
            def __exit__(self, *args):
                return False
            def set_attribute(self, *args):
                pass
            def set_status(self, *args):
                pass
            def record_exception(self, *args):
                pass
        return NoopSpan()

    span = tracer.start_span(name)
    if attributes:
        for k, v in attributes.items():
            span.set_attribute(k, v)
    return span
