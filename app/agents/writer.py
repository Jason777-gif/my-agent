"""
电力行业报告撰写 Agent - Agno 框架
"""
from agno.agent import Agent
from agno.models.openai import OpenAIChat

from app.core.config import get_settings
from app.core.logging import get_logger

logger = get_logger("agents.writer")


def create_power_writer_agent() -> Agent:
    """创建电力行业报告撰写 Agent"""
    settings = get_settings()

    model = OpenAIChat(
        id=settings.local_model,
        api_key="not-needed",
        base_url=settings.local_model_url,
    )

    agent = Agent(
        model=model,
        name="电力行业报告专家",
        role="电力行业技术报告与政策分析文档专家",
        description="你是一位资深电力行业文档工程师，擅长撰写电网规划、新能源项目、电力市场分析等专业报告",
        instructions=[
            "使用中文撰写专业报告",
            "报告格式规范：标题、摘要、正文、结论、参考文献",
            "使用 Markdown 格式，表格清晰",
            "技术术语准确：kV、MW、GW、Wh、容量、电量、功率等",
            "区分不同电压等级：特高压、超高压、高压、中压、低压",
            "熟悉电力系统组成：发电、输电、变电、配电、用电",
            "掌握新能源并网技术要求：电能质量、消纳、调峰调频",
            "了解电力行业标准：GB、DL、IEC 等",
        ],
        markdown=True,
    )

    logger.info("电力行业报告专家 Agent 已创建 | model={}", settings.local_model)
    return agent