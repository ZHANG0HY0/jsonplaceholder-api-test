"""Comments 资源：嵌套路由与平铺查询的一致性。"""
import allure
import pytest

from data.test_data import COMMENT_SCHEMA
from utils.assertions import assert_is_dict, assert_is_list, assert_schema, assert_status

pytestmark = [allure.feature("Comments 资源")]


@allure.title("/posts/1/comments 返回该帖子的 5 条评论，归属正确")
def test_comments_of_post(posts):
    response = posts.comments(1)
    assert_status(response, 200)
    items = assert_is_list(response, expected_len=5)
    for item in items:
        assert_schema(item, COMMENT_SCHEMA, "评论列表项")
        assert item["postId"] == 1, f"评论归属错误：postId={item['postId']}"


@allure.title("嵌套路由与 postId 过滤查询结果一致（数据一致性）")
def test_nested_route_matches_filter_query(posts, comments):
    nested_ids = {item["id"] for item in posts.comments(1).json()}
    filtered_ids = {item["id"] for item in comments.list(params={"postId": 1}).json()}
    assert nested_ids == filtered_ids, (
        f"两条查询路径结果不一致：nested={sorted(nested_ids)}，filtered={sorted(filtered_ids)}"
    )


@allure.title("评论详情按 id 命中")
def test_comment_detail(comments):
    response = comments.detail(1)
    assert_status(response, 200)
    data = assert_is_dict(response)
    assert_schema(data, COMMENT_SCHEMA)
    assert data["id"] == 1
