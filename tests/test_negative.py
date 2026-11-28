"""异常与边界场景。

JSONPlaceholder 是"只回显、不校验"的 mock 服务，对很多非法入参也返回 2xx。
因此这里分两类断言：
1) 资源不存在 / 路由不存在 —— 严格断言 4xx；
2) 入参校验缺失 —— 断言"实际行为"，并在用例说明里记录它属于服务端缺陷，
   真实业务项目应返回 400/422。这类用例的价值是留下缺陷证据，而不是替服务端背书。
"""
import allure
import pytest

from data.test_data import INVALID_POST_IDS
from utils.assertions import (
    assert_is_dict,
    assert_json,
    assert_status,
    assert_values_equal,
)

pytestmark = [allure.feature("异常与边界"), allure.story("非法请求")]


@allure.title("读取不存在的帖子 id={post_id}：返回 404")
@pytest.mark.negative
@pytest.mark.parametrize("post_id", INVALID_POST_IDS, ids=[str(i) for i in INVALID_POST_IDS])
def test_get_post_with_invalid_id(posts, post_id):
    response = posts.detail(post_id)
    assert_status(response, 404)
    # 404 仍应返回 JSON 结构，便于前端统一处理错误
    assert_is_dict(response)


@allure.title("访问未定义路由：返回 404 而不是 500")
@pytest.mark.negative
def test_unknown_route_returns_404(client):
    response = client.get("/definitely-not-a-route")
    assert_status(response, 404)


@allure.title("创建时提交空对象：服务端未做必填校验（缺陷记录）")
@pytest.mark.negative
def test_create_with_empty_payload(posts):
    response = posts.create({})
    assert_status(response, 201)
    data = assert_json(response)
    # 注意：真实业务应返回 400 并提示缺失 title/body/userId；
    # 该 mock 服务直接放行，仅回填 id，说明缺少入参必填校验。
    assert set(data.keys()) == {"id"}, f"空提交的响应异常：{data}"
    assert isinstance(data["id"], int)


@allure.title("创建时 title 传数字：服务端未做类型校验（缺陷记录）")
@pytest.mark.negative
def test_create_with_wrong_field_type(posts):
    payload = {"title": 12345, "body": "类型校验缺失验证", "userId": 1}
    response = posts.create(payload)
    assert_status(response, 201)
    data = assert_json(response)
    assert_values_equal(data, payload, "创建响应")
    # 回显仍是 int，说明服务端没有把 title 归一化为字符串，也没有拒绝非法类型
    assert isinstance(data["title"], int), f"title 类型被意外转换：{data['title']!r}"


@allure.title("创建时字段超长且含中文/emoji：接受请求且内容无损")
@pytest.mark.negative
def test_create_with_oversized_and_unicode_field(posts):
    long_title = "超长标题" * 500  # 2000 字符
    special_body = "中文内容 😀🚀 <script>alert(1)</script>"
    payload = {"title": long_title, "body": special_body, "userId": 1}

    response = posts.create(payload)
    assert_status(response, 201)
    data = assert_json(response)

    assert len(data["title"]) == len(long_title), "超长字段被截断"
    assert data["title"] == long_title, "超长字段内容不一致"
    assert data["body"] == special_body, "中文/emoji/特殊字符传输后被改写（编码问题）"


@allure.title("创建时缺少 body 与 userId：仍返回 201（缺陷记录）")
@pytest.mark.negative
def test_create_with_missing_required_fields(posts):
    response = posts.create({"title": "只有标题"})
    assert_status(response, 201)
    data = assert_json(response)
    assert data["title"] == "只有标题"
    assert "id" in data
