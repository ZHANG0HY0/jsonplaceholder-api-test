"""Pytest 全局夹具。

分层约定：
- client   ：HTTP 客户端（会话复用、超时、日志）
- posts/users/comments ：按资源划分的接口封装
用例只依赖资源级 fixture，不直接 new 客户端，也不拼 URL。
"""
import sys
from pathlib import Path

import allure
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))

from api.client import ApiClient  # noqa: E402
from api.comments_api import CommentsApi  # noqa: E402
from api.posts_api import PostsApi  # noqa: E402
from api.users_api import UsersApi  # noqa: E402
from config.settings import BASE_URL  # noqa: E402


def pytest_configure(config):
    config.addinivalue_line("markers", "smoke: 核心链路冒烟")
    config.addinivalue_line("markers", "crud: 增删改查")
    config.addinivalue_line("markers", "negative: 异常与边界场景")
    config.addinivalue_line("markers", "contract: 响应契约校验")
    config.addinivalue_line("markers", "performance: 响应时间冒烟")


@pytest.fixture(scope="session")
def client():
    api_client = ApiClient(base_url=BASE_URL)
    yield api_client
    api_client.close()


@pytest.fixture(scope="session")
def posts(client) -> PostsApi:
    return PostsApi(client)


@pytest.fixture(scope="session")
def users(client) -> UsersApi:
    return UsersApi(client)


@pytest.fixture(scope="session")
def comments(client) -> CommentsApi:
    return CommentsApi(client)


@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item, call):
    """用例失败时，把最后一次响应体挂到 Allure 报告里，方便直接定位问题。"""
    outcome = yield
    report = outcome.get_result()
    if report.when != "call" or not report.failed:
        return

    api_client = item.funcargs.get("client")
    response = getattr(api_client, "last_response", None)
    if response is None:
        return

    allure.attach(
        f"{response.request.method} {response.url}\n"
        f"status: {response.status_code}\n"
        f"elapsed: {getattr(api_client, 'last_elapsed_ms', '?')} ms\n\n"
        f"{response.text[:2000]}",
        name="失败请求现场",
        attachment_type=allure.attachment_type.TEXT,
    )
