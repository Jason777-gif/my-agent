"""
任务相关数据模型
记录 Agent 执行的任务和结果
"""
from typing import Optional

from sqlalchemy import JSON, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.models.base import BaseModel


class TaskRecord(BaseModel):
    """任务执行记录"""

    __tablename__ = "task_records"

    # 任务标识
    trace_id: Mapped[str] = mapped_column(String(64), index=True, nullable=False)
    task_type: Mapped[str] = mapped_column(String(50), nullable=False)
    status: Mapped[str] = mapped_column(
        String(20),
        default="pending",
        nullable=False,
    )  # pending, running, completed, failed

    # 输入参数
    input_data: Mapped[Optional[dict]] = mapped_column(JSON, nullable=True)

    # 执行信息
    started_at: Mapped[Optional[str]] = mapped_column(String(30), nullable=True)
    completed_at: Mapped[Optional[str]] = mapped_column(String(30), nullable=True)

    # 错误信息
    error_message: Mapped[Optional[str]] = mapped_column(Text, nullable=True)

    def __repr__(self) -> str:
        return f"<TaskRecord(id={self.id}, type={self.task_type}, status={self.status})>"


class TaskResult(BaseModel):
    """任务执行结果"""

    __tablename__ = "task_results"

    # 关联任务
    task_id: Mapped[str] = mapped_column(String(36), index=True, nullable=False)

    # 结果内容
    result_type: Mapped[str] = mapped_column(String(50), nullable=False)
    content: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    meta_data: Mapped[Optional[dict]] = mapped_column(JSON, nullable=True)

    # 输出文件/资源
    output_files: Mapped[Optional[list]] = mapped_column(JSON, nullable=True)

    def __repr__(self) -> str:
        return f"<TaskResult(task_id={self.task_id}, type={self.result_type})>"