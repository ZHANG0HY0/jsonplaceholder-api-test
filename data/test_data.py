"""测试数据与契约定义：数据与脚本分离，改数据不用改用例。"""
from typing import Any, Dict, List

POST_SCHEMA = {
    "userId": "int",
    "id": "int",
    "title": "str",
    "body": "str",
}

USER_SCHEMA = {
    "id": "int",
    "name": "str",
    "username": "str",
    "email": "str",
    "address": "dict",
    "phone": "str",
    "website": "str",
    "company": "dict",
}

COMMENT_SCHEMA = {
    "postId": "int",
    "id": "int",
    "name": "str",
    "email": "str",
    "body": "str",
}

CREATE_PAYLOAD: Dict[str, Any] = {
    "title": "接口自动化测试-新增用例",
    "body": "由 Pytest + Requests 发起的创建请求",
    "userId": 1,
}

UPDATE_PAYLOAD: Dict[str, Any] = {"title": "接口自动化测试-标题已更新"}

PATCH_PAYLOAD: Dict[str, Any] = {"title": "接口自动化测试-局部更新"}

# 分页：(params, 期望条数)
PAGINATION_CASES = [
    ({"_limit": 5}, 5),
    ({"_page": 2, "_limit": 5}, 5),
    ({"_page": 999, "_limit": 10}, 0),
]

# 非法资源标识：都应该按"资源不存在"处理
INVALID_POST_IDS: List[Any] = [9999, "abc", -1]
