"""Users 资源：列表、详情、不存在的用户。"""
import allure
import pytest

from data.test_data import USER_SCHEMA
from utils.assertions import assert_is_dict, assert_is_list, assert_schema, assert_status

pytestmark = [allure.feature("Users 资源")]


@allure.title("用户列表返回 10 条，每条结构完整")
def test_list_users(users):
    response = users.list()
    assert_status(response, 200)
    items = assert_is_list(response, expected_len=10)
    for item in items:
        assert_schema(item, USER_SCHEMA, "用户列表项")


@allure.title("用户详情按 id 命中，id 与请求一致")
def test_get_user_detail(users):
    response = users.detail(1)
    assert_status(response, 200)
    data = assert_is_dict(response)
    assert_schema(data, USER_SCHEMA)
    assert data["id"] == 1


@allure.title("读取不存在的用户：返回 404")
@pytest.mark.negative
def test_get_unknown_user_returns_404(users):
    response = users.detail(9999)
    assert_status(response, 404)
    assert_is_dict(response)
