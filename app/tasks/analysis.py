"""
分析任务定义
"""
from crewai import Task

from app.agents.researcher import create_researcher_agent
from app.agents.writer import create_writer_agent
from app.core.logging import get_logger

logger = get_logger("tasks.analysis")


def create_research_task(topic: str) -> Task:
    """创建研究任务"""
    agent = create_researcher_agent()

    task = Task(
        description=f"""
        对以下主题进行深入研究：{topic}

        要求：
        1. 收集该主题的核心概念和背景信息
        2. 分析当前的市场现状和发展趋势
        3. 识别关键参与者和竞争格局
        4. 总结技术挑战和机遇
        5. 输出结构化的研究报告（Markdown 格式）

        注意：使用中文输出，确保内容准确、客观。
        """,
        expected_output="""
        一份完整的研究报告，包含：
        - 执行摘要
        - 背景介绍
        - 市场分析
        - 技术趋势
        - 关键参与者
        - 结论与建议
        """,
        agent=agent,
    )

    logger.info("研究任务已创建 | topic={}", topic)
    return task


def create_writing_task(research_task: Task) -> Task:
    """创建撰写任务（依赖研究任务结果）"""
    agent = create_writer_agent()

    task = Task(
        description="""
        基于研究任务的结果，撰写一份高质量的技术报告。

        要求：
        1. 将研究内容整理为逻辑清晰的技术文档
        2. 添加适当的标题层级和格式
        3. 使用表格、列表等增强可读性
        4. 确保技术术语准确
        5. 最终输出为 Markdown 格式

        注意：使用中文撰写，保持专业但易懂的写作风格。
        """,
        expected_output="""
        一份完整的 Markdown 格式技术报告，包含：
        - 标题和摘要
        - 目录
        - 正文内容（分章节）
        - 总结
        """,
        agent=agent,
        context=[research_task],  # 依赖研究任务的结果
    )

    logger.info("撰写任务已创建")
    return task
