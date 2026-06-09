"""
电力行业 AI Agent API 路由
"""
from fastapi import APIRouter, HTTPException, Query
from pydantic import BaseModel, Field

from app.core.logging import LogContext, get_logger
from app.services.task_service import TaskService

router = APIRouter(prefix="/api/v1", tags=["电力行业分析"])
logger = get_logger("api.v1")


# ========== 请求/响应模型 ==========

class AnalysisRequest(BaseModel):
    """综合分析请求"""
    topic: str = Field(
        ...,
        min_length=2,
        max_length=500,
        description="分析主题",
        examples=["分布式光伏并网对配电网的影响"],
    )


class PolicyAnalysisRequest(BaseModel):
    """政策解读请求"""
    policy_name: str = Field(
        ...,
        min_length=2,
        max_length=200,
        description="政策名称",
        examples=["《关于加快建设全国统一电力市场体系的指导意见》"],
    )


class TechAnalysisRequest(BaseModel):
    """技术分析请求"""
    tech_name: str = Field(
        ...,
        min_length=2,
        max_length=200,
        description="技术名称",
        examples=["固态锂电池储能技术"],
    )


class AnalysisResponse(BaseModel):
    """分析响应"""
    success: bool
    trace_id: str
    task_id: str
    result: str = Field(default="", description="分析报告")
    error: str = Field(default="", description="错误信息")


class TaskDetailResponse(BaseModel):
    """任务详情"""
    id: str
    trace_id: str
    task_type: str
    status: str
    input_data: dict
    started_at: str | None
    completed_at: str | None
    error_message: str | None
    created_at: str | None
    result: dict | None


class TaskListItem(BaseModel):
    """任务列表项"""
    id: str
    trace_id: str
    task_type: str
    status: str
    created_at: str | None


# ========== 综合电力分析 ==========

@router.post(
    "/analysis",
    response_model=AnalysisResponse,
    summary="电力行业综合分析",
    description="""
    对电力/新能源主题进行深度综合分析。

    团队组成：
    - 政策分析师：解读相关政策
    - 技术分析师：分析技术路线
    - 行业研究员：综合市场信息
    - 报告专家：撰写最终报告

    分析维度：政策环境、技术现状、市场分析、发展趋势、风险挑战、建议
    """,
)
async def create_analysis(request: AnalysisRequest):
    """执行电力行业综合分析"""
    with LogContext(trace_id="api", topic=request.topic):
        logger.info("收到综合分析请求 | topic={}", request.topic)

        result = await TaskService.execute_analysis(request.topic)

        if not result["success"]:
            raise HTTPException(status_code=500, detail=result["error"])

        return AnalysisResponse(
            success=True,
            trace_id=result["trace_id"],
            task_id=result["task_id"],
            result=result["result"],
        )


# ========== 专项政策解读 ==========

@router.post(
    "/policy-analysis",
    response_model=AnalysisResponse,
    summary="电力政策专项解读",
    description="对电力/能源政策进行深度解读分析",
)
async def policy_analysis(request: PolicyAnalysisRequest):
    """执行电力政策解读"""
    with LogContext(trace_id="api", policy=request.policy_name):
        logger.info("收到政策解读请求 | policy={}", request.policy_name)

        result = await TaskService.execute_policy_analysis(request.policy_name)

        if not result["success"]:
            raise HTTPException(status_code=500, detail=result["error"])

        return AnalysisResponse(
            success=True,
            trace_id=result["trace_id"],
            task_id=result["task_id"],
            result=result["result"],
        )


# ========== 专项技术分析 ==========

@router.post(
    "/tech-analysis",
    response_model=AnalysisResponse,
    summary="电力技术专项分析",
    description="对电力/新能源技术进行深度技术分析",
)
async def tech_analysis(request: TechAnalysisRequest):
    """执行电力技术分析"""
    with LogContext(trace_id="api", tech=request.tech_name):
        logger.info("收到技术分析请求 | tech={}", request.tech_name)

        result = await TaskService.execute_tech_analysis(request.tech_name)

        if not result["success"]:
            raise HTTPException(status_code=500, detail=result["error"])

        return AnalysisResponse(
            success=True,
            trace_id=result["trace_id"],
            task_id=result["task_id"],
            result=result["result"],
        )


# ========== 任务管理 ==========

@router.get(
    "/tasks/{task_id}",
    response_model=TaskDetailResponse,
    summary="查询任务详情",
)
async def get_task(task_id: str):
    """查询单个任务的详细信息和结果"""
    logger.info("查询任务详情 | task_id={}", task_id)

    task = await TaskService.get_task_by_id(task_id)

    if not task:
        raise HTTPException(status_code=404, detail=f"任务 {task_id} 不存在")

    return TaskDetailResponse(**task)


@router.get(
    "/tasks",
    response_model=list[TaskListItem],
    summary="查询任务列表",
)
async def list_tasks(
    limit: int = Query(default=20, ge=1, le=100, description="每页数量"),
    offset: int = Query(default=0, ge=0, description="偏移量"),
):
    """分页查询任务列表"""
    logger.info("查询任务列表 | limit={} | offset={}", limit, offset)

    tasks = await TaskService.list_tasks(limit=limit, offset=offset)
    return [TaskListItem(**t) for t in tasks]


@router.get(
    "/health",
    summary="健康检查",
)
async def health_check():
    """健康检查接口"""
    return {
        "status": "ok",
        "service": "电力行业 AI Agent 服务",
        "version": "0.2.0",
        "industry": "电力/新能源",
        "agents": ["政策分析师", "技术分析师", "电力研究员", "报告专家"],
    }