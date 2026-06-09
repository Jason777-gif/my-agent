"""
任务服务层 - Agno 多 Agent 协作
"""
import uuid
from datetime import datetime

from agno.agent import Agent
from agno.models.openai import OpenAIChat
from agno.team.team import Team
from agno.team.mode import TeamMode

from app.core.config import get_settings
from app.core.database import get_db_session
from app.core.logging import LogContext, get_logger
from app.models.task import TaskRecord, TaskResult

logger = get_logger("services.task")


def create_researcher_agent() -> Agent:
    """创建研究员 Agent"""
    settings = get_settings()
    return Agent(
        model=OpenAIChat(
            id=settings.local_model,
            api_key="not-needed",
            base_url=settings.local_model_url,
        ),
        name="研究员",
        role="资深行业研究专家，擅长信息收集和分析",
        instructions=[
            "使用中文进行思考和输出",
            "提供结构化、准确的研究信息",
            "分析当前市场现状和发展趋势",
            "识别关键参与者和竞争格局",
        ],
        markdown=True,
    )


def create_writer_agent() -> Agent:
    """创建写手 Agent"""
    settings = get_settings()
    return Agent(
        model=OpenAIChat(
            id=settings.local_model,
            api_key="not-needed",
            base_url=settings.local_model_url,
        ),
        name="写手",
        role="资深技术文档工程师，擅长撰写专业报告",
        instructions=[
            "使用中文撰写所有内容",
            "将复杂概念转化为清晰易懂的文档",
            "使用 Markdown 格式输出",
            "保持专业但易懂的写作风格",
        ],
        markdown=True,
    )


class TaskService:
    """任务服务 - Agno Team 协作 + 数据库持久化"""

    @staticmethod
    async def create_task_record(trace_id: str, task_type: str, input_data: dict) -> str:
        """创建任务记录"""
        async with get_db_session() as session:
            record = TaskRecord(
                trace_id=trace_id,
                task_type=task_type,
                status="pending",
                input_data=input_data,
            )
            session.add(record)
            await session.flush()
            task_id = record.id
            logger.info("任务记录已创建 | task_id={} | trace_id={}", task_id, trace_id)
            return task_id

    @staticmethod
    async def update_task_status(
        task_id: str,
        status: str,
        error_message: str = None,
    ) -> None:
        """更新任务状态"""
        async with get_db_session() as session:
            from sqlalchemy import select
            result = await session.execute(
                select(TaskRecord).where(TaskRecord.id == task_id)
            )
            record = result.scalar_one_or_none()
            if record:
                record.status = status
                if status == "running":
                    record.started_at = datetime.now().isoformat()
                elif status in ("completed", "failed"):
                    record.completed_at = datetime.now().isoformat()
                if error_message:
                    record.error_message = error_message
                logger.info("任务状态更新 | task_id={} | status={}", task_id, status)

    @staticmethod
    async def save_task_result(
        task_id: str,
        result_type: str,
        content: str,
        meta_data: dict = None,
    ) -> None:
        """保存任务结果"""
        async with get_db_session() as session:
            result = TaskResult(
                task_id=task_id,
                result_type=result_type,
                content=content,
                meta_data=meta_data or {},
            )
            session.add(result)
            logger.info("任务结果已保存 | task_id={} | type={}", task_id, result_type)

    @classmethod
    async def execute_analysis(cls, topic: str) -> dict:
        """
        执行分析任务 - Agno Team 协作
        研究员 Agent 收集信息 → 写手 Agent 撰写报告
        """
        trace_id = str(uuid.uuid4())[:16]

        with LogContext(trace_id=trace_id, topic=topic) as log:
            log.info("开始执行分析任务 | topic={}", topic)

            task_id = await cls.create_task_record(
                trace_id=trace_id,
                task_type="topic_analysis",
                input_data={"topic": topic},
            )

            try:
                await cls.update_task_status(task_id, "running")

                # 创建 Agno Team
                researcher = create_researcher_agent()
                writer = create_writer_agent()

                settings = get_settings()
                team = Team(
                    name="分析团队",
                    mode=TeamMode.tasks,  # 任务模式：leader 分解任务并分配给成员
                    model=OpenAIChat(
                        id=settings.local_model,
                        api_key="not-needed",
                        base_url=settings.local_model_url,
                    ),
                    members=[researcher, writer],
                    instructions=[
                        "你是一支分析团队的领导者。",
                        "当收到分析请求时：",
                        "1. 让研究员先收集关键信息",
                        "2. 让写手基于信息撰写完整报告",
                        "3. 最后整合为一份统一的分析报告",
                        "使用中文输出。",
                    ],
                    show_members_responses=True,
                    markdown=True,
                    max_iterations=10,
                )

                log.info("Agno Team 开始执行 | members={} | mode=tasks", len(team.members))

                # 运行 Team (同步方法，在异步中调用)
                import asyncio
                loop = asyncio.get_event_loop()
                response = await loop.run_in_executor(
                    None,
                    lambda: team.run(
                        f"请对以下主题进行深度分析并撰写报告：{topic}\n\n"
                        f"要求报告包含：摘要、背景、分析、结论"
                    )
                )

                result_content = response.content if hasattr(response, "content") else str(response)

                # 保存结果
                await cls.save_task_result(
                    task_id=task_id,
                    result_type="analysis_report",
                    content=result_content,
                    meta_data={
                        "topic": topic,
                        "model": settings.local_model,
                        "model_url": settings.local_model_url,
                        "framework": "agno",
                        "team_mode": "tasks",
                        "agents": ["研究员", "写手"],
                    },
                )

                await cls.update_task_status(task_id, "completed")

                log.info("分析任务完成 | task_id={} | trace_id={}", task_id, trace_id)

                return {
                    "success": True,
                    "trace_id": trace_id,
                    "task_id": task_id,
                    "result": result_content,
                }

            except Exception as e:
                error_msg = str(e)
                log.error("分析任务失败 | task_id={} | error={}", task_id, error_msg)
                await cls.update_task_status(task_id, "failed", error_msg)
                return {
                    "success": False,
                    "trace_id": trace_id,
                    "task_id": task_id,
                    "error": error_msg,
                }

    @staticmethod
    async def get_task_by_id(task_id: str) -> dict:
        """查询任务详情"""
        async with get_db_session() as session:
            from sqlalchemy import select
            result = await session.execute(
                select(TaskRecord).where(TaskRecord.id == task_id)
            )
            record = result.scalar_one_or_none()

            if not record:
                return None

            result_query = await session.execute(
                select(TaskResult).where(TaskResult.task_id == task_id)
            )
            task_result = result_query.scalar_one_or_none()

            return {
                "id": record.id,
                "trace_id": record.trace_id,
                "task_type": record.task_type,
                "status": record.status,
                "input_data": record.input_data,
                "started_at": record.started_at,
                "completed_at": record.completed_at,
                "error_message": record.error_message,
                "created_at": record.created_at.isoformat() if record.created_at else None,
                "result": {
                    "type": task_result.result_type if task_result else None,
                    "content": task_result.content if task_result else None,
                    "meta_data": task_result.meta_data if task_result else None,
                } if task_result else None,
            }

    @staticmethod
    async def list_tasks(limit: int = 20, offset: int = 0) -> list:
        """查询任务列表"""
        async with get_db_session() as session:
            from sqlalchemy import select, desc
            result = await session.execute(
                select(TaskRecord)
                .order_by(desc(TaskRecord.created_at))
                .limit(limit)
                .offset(offset)
            )
            records = result.scalars().all()
            return [
                {
                    "id": r.id,
                    "trace_id": r.trace_id,
                    "task_type": r.task_type,
                    "status": r.status,
                    "created_at": r.created_at.isoformat() if r.created_at else None,
                }
                for r in records
            ]