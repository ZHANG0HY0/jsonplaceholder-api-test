"""性能冒烟：只卡单次请求耗时的合理性上限，不做并发压测。

公共 mock 服务受网络抖动影响，SLA 默认 3000 ms，可通过环境变量 API_SLA_MS 调整。
"""
import allure
import pytest

from config.settings import SLA_MS
from utils.assertions import assert_response_time, assert_status

pytestmark = [allure.feature("性能冒烟")]


@allure.title("列表接口单次耗时不超过 {SLA_MS} ms")
@pytest.mark.performance
def test_list_posts_response_time(posts, client):
    response = posts.list()
    assert_status(response, 200)
    assert_response_time(client.last_elapsed_ms, SLA_MS, "GET /posts")


@allure.title("详情接口单次耗时不超过 {SLA_MS} ms")
@pytest.mark.performance
def test_detail_response_time(posts, client):
    response = posts.detail(1)
    assert_status(response, 200)
    assert_response_time(client.last_elapsed_ms, SLA_MS, "GET /posts/1")
