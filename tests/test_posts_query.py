"""Posts 查询能力：按关联字段过滤、分页切片与越界。

这类接口最容易出的问题是"参数被服务端忽略但返回 200"，
所以每条用例都同时校验状态码、条数和内容归属。
"""
import allure
import pytest

from data.test_data import PAGINATION_CASES, POST_SCHEMA
from utils.assertions import assert_is_list, assert_schema, assert_status

pytestmark = [allure.feature("Posts 资源"), allure.story("查询过滤与分页")]


@allure.title("按 userId 过滤：结果非空且全部归属该用户")
def test_filter_by_user_id(posts):
    response = posts.list(params={"userId": 1})
    assert_status(response, 200)
    items = assert_is_list(response)
    assert items, "userId=1 的过滤结果不应为空"
    for item in items:
        assert_schema(item, POST_SCHEMA, "过滤结果项")
        assert item["userId"] == 1, f"过滤失效，出现 userId={item['userId']}"


@allure.title("过滤不存在的用户：返回 200 空数组而不是报错")
def test_filter_by_unknown_user_returns_empty(posts):
    response = posts.list(params={"userId": 9999})
    assert_status(response, 200)
    assert_is_list(response, expected_len=0)


@allure.title("分页参数 {params} 生效，返回 {expected_len} 条")
@pytest.mark.parametrize(
    ("params", "expected_len"),
    PAGINATION_CASES,
    ids=["limit-5", "page-2-limit-5", "page-out-of-range"],
)
def test_pagination(posts, params, expected_len):
    response = posts.list(params=params)
    assert_status(response, 200)
    assert_is_list(response, expected_len=expected_len)


@allure.title("第 2 页切片连续：id 为 6~10，不重叠不跳号")
def test_pagination_slice_is_continuous(posts):
    response = posts.list(params={"_page": 2, "_limit": 5})
    assert_status(response, 200)
    ids = [item["id"] for item in assert_is_list(response)]
    assert ids == [6, 7, 8, 9, 10], f"第 2 页切片不符：{ids}"


@allure.title("过滤与分页组合：userId=1 且每页 3 条")
def test_filter_and_pagination_combined(posts):
    response = posts.list(params={"userId": 1, "_limit": 3})
    assert_status(response, 200)
    items = assert_is_list(response, expected_len=3)
    assert all(item["userId"] == 1 for item in items), "组合查询丢失了过滤条件"
