"""Posts 增删改查主链路。

覆盖：列表 / 详情 / 创建 / 全量更新 / 局部更新 / 删除 / 删除后读取，
是"接口能不能用"的骨干用例，也作为冒烟集合。
"""
import allure
import pytest

from data.test_data import CREATE_PAYLOAD, PATCH_PAYLOAD, POST_SCHEMA, UPDATE_PAYLOAD
from utils.assertions import (
    assert_fields_exist,
    assert_is_dict,
    assert_is_list,
    assert_json,
    assert_schema,
    assert_status,
    assert_values_equal,
)

pytestmark = [allure.feature("Posts 资源")]


@allure.story("查询")
class TestPostsQuery:
    @allure.title("列表接口返回 100 条，且单条结构符合契约")
    @pytest.mark.smoke
    def test_list_posts(self, posts):
        response = posts.list()
        assert_status(response, 200)
        items = assert_is_list(response, expected_len=100)
        for item in items[:5]:
            assert_schema(item, POST_SCHEMA, "列表项")

    @allure.title("详情接口按 id 命中，返回 4 个约定字段")
    @pytest.mark.smoke
    def test_get_post_detail(self, posts):
        response = posts.detail(1)
        assert_status(response, 200)
        data = assert_is_dict(response)
        assert_schema(data, POST_SCHEMA)
        assert data["id"] == 1, f"id 不符：{data.get('id')}"


@allure.story("新增")
class TestCreatePost:
    @allure.title("创建帖子：状态码 201，服务端回填 id，提交字段全部回显")
    @pytest.mark.smoke
    @pytest.mark.crud
    def test_create_post(self, posts):
        response = posts.create(CREATE_PAYLOAD)
        assert_status(response, 201)
        data = assert_json(response)
        assert_fields_exist(data, ["id"], "创建响应")
        assert_values_equal(data, CREATE_PAYLOAD, "创建响应")
        assert isinstance(data["id"], int) and data["id"] > 0, f"新建 id 非法：{data['id']!r}"


@allure.story("更新")
class TestUpdatePost:
    @allure.title("PUT 全量更新：返回 200 且标题被替换")
    @pytest.mark.crud
    def test_update_post(self, posts):
        response = posts.update(1, UPDATE_PAYLOAD)
        assert_status(response, 200)
        data = assert_is_dict(response)
        assert_values_equal(data, UPDATE_PAYLOAD, "更新响应")
        assert data.get("id") == 1, f"更新后 id 被改写：{data.get('id')!r}"

    @allure.title("PATCH 局部更新：只改 title，body 保持原值")
    @pytest.mark.crud
    def test_patch_post_keeps_other_fields(self, posts):
        before = assert_json(posts.detail(1))
        response = posts.partial_update(1, PATCH_PAYLOAD)
        assert_status(response, 200)
        data = assert_is_dict(response)

        assert data["title"] == PATCH_PAYLOAD["title"], "title 未被局部更新"
        assert data.get("body") == before["body"], "局部更新意外改动了 body"


@allure.story("删除")
class TestDeletePost:
    @allure.title("删除帖子：返回 200，响应体为空对象")
    @pytest.mark.crud
    def test_delete_post(self, posts):
        response = posts.delete(1)
        assert_status(response, 200)
        data = assert_is_dict(response)
        assert data == {}, f"删除响应体期望空对象，实际 {data}"

    @allure.title("已知限制：该 mock 服务的删除不持久化，删除后仍可读取")
    def test_delete_does_not_persist(self, posts):
        posts.delete(2)
        response = posts.detail(2)
        # 真实业务应为 404/410；JSONPlaceholder 是假写入，此处记录事实行为，
        # 用例只校验"服务端不会误报错误"，避免把 mock 特性当成业务缺陷。
        assert_status(response, 200)
        data = assert_is_dict(response)
        assert data["id"] == 2
