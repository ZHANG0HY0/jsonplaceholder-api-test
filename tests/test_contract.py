"""响应契约与幂等性。

这一层不关心业务值，只关心"接口说好的格式有没有变"：
字段集合、嵌套结构、Content-Type、同一请求重复调用的稳定性。
"""
import allure
import pytest

from data.test_data import COMMENT_SCHEMA, POST_SCHEMA, USER_SCHEMA
from utils.assertions import (
    assert_content_type_json,
    assert_is_dict,
    assert_schema,
    assert_status,
)

pytestmark = [allure.feature("接口契约")]


@allure.title("单个帖子的字段集合与契约完全一致，无多余字段")
def test_post_contract_is_exact(posts):
    response = posts.detail(1)
    assert_status(response, 200)
    data = assert_is_dict(response)
    assert set(data.keys()) == set(POST_SCHEMA.keys()), f"字段集合漂移：{sorted(data.keys())}"
    assert_schema(data, POST_SCHEMA)


@allure.title("用户接口嵌套对象 address/company 结构完整")
def test_user_nested_object_contract(users):
    response = users.detail(1)
    assert_status(response, 200)
    data = assert_is_dict(response)
    assert_schema(data, USER_SCHEMA)
    for nested in ("address", "company"):
        assert isinstance(data[nested], dict), f"{nested} 应为对象"
        assert data[nested], f"{nested} 不应为空对象"


@allure.title("评论接口字段结构与契约一致")
def test_comment_contract(comments):
    response = comments.detail(1)
    assert_status(response, 200)
    assert_schema(assert_is_dict(response), COMMENT_SCHEMA)


@allure.title("{path} 的 Content-Type 为 application/json")
@pytest.mark.parametrize("path", ["posts/1", "users/1", "comments/1"])
def test_content_type(client, path):
    response = client.get(f"/{path}")
    assert_status(response, 200)
    assert_content_type_json(response)


@allure.title("同一 GET 连续调用两次，响应体完全一致（幂等）")
def test_get_is_idempotent(posts):
    first = posts.detail(1).json()
    second = posts.detail(1).json()
    assert first == second, "两次读取同一资源结果不一致"
