"""
电力行业研究员 Agent - Agno 框架
专注于新能源、电力系统、能源政策研究
"""
from agno.agent import Agent
from agno.models.openai import OpenAIChat

from app.core.config import get_settings
from app.core.logging import get_logger

logger = get_logger("agents.researcher")


def create_power_researcher_agent() -> Agent:
    """创建电力行业研究员 Agent"""
    settings = get_settings()

    model = OpenAIChat(
        id=settings.local_model,
        api_key="not-needed",
        base_url=settings.local_model_url,
    )

    agent = Agent(
        model=model,
        name="电力行业研究员",
        role="电力与新能源行业资深研究专家",
        description="你拥有15年电力行业研究经验，熟悉电网运行、新能源并网、电力市场、储能技术等领域",
        instructions=[
            "使用中文进行专业分析",
            "关注电力行业政策、技术、市场动态",
            "熟悉国家电网、南方电网相关政策标准",
            "了解风电、光伏、储能、氢能等新能源技术",
            "掌握电力市场交易机制、电价政策、碳交易",
            "分析时引用具体政策文件、技术标准、行业数据",
            "区分电源侧、电网侧、用户侧不同场景",
        ],
        markdown=True,
    )

    logger.info("电力行业研究员 Agent 已创建 | model={}", settings.local_model)
    return agent