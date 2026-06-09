"""
API 测试
用法: pytest tests/ -v
"""
import pytest
from httpx import AsyncClient, ASGITransport

from main import app


@pytest.fixture
async def client():
    """创建测试客户端"""
    async with AsyncClient(
        transport=ASGITransport(app=app),
        base_url="http://test",
    ) as ac:
        yield ac


@pytest.mark.asyncio
async def test_health_check(client):
    """测试健康检查接口"""
    response = await client.get("/api/v1/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "ok"
    assert data["service"] == "ai-agent-service"


@pytest.mark.asyncio
async def test_list_tasks_empty(client):
    """测试空任务列表"""
    response = await client.get("/api/v1/tasks")
    assert response.status_code == 200
    assert response.json() == []


@pytest.mark.asyncio
async def test_get_task_not_found(client):
    """测试查询不存在的任务"""
    response = await client.get("/api/v1/tasks/non-existent-id")
    assert response.status_code == 404
