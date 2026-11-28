"""断言工具：把重复的"取 JSON + 校验字段/类型 + 错误提示"收敛成一处。

所有失败信息都带上实际响应体片段，避免只看到 assert False 却不知道服务端返回了什么。
"""
from typing import Any, Dict, Iterable, Mapping, Sequence

import requests


TYPE_MAP = {
    "str": str,
    "int": int,
    "float": (int, float),
    "bool": bool,
    "list": list,
    "dict": dict,
}


def _brief(response: requests.Response, size: int = 200) -> str:
    text = (response.text or "").replace("\n", " ")
    return text if len(text) <= size else text[:size] + "..."


def assert_status(response: requests.Response, expected: int) -> None:
    assert response.status_code == expected, (
        f"状态码不符：期望 {expected}，实际 {response.status_code}；"
        f"url={response.url}，body={_brief(response)}"
    )


def assert_json(response: requests.Response) -> Any:
    try:
        return response.json()
    except ValueError as exc:
        raise AssertionError(
            f"响应体不是合法 JSON：{exc}；url={response.url}，body={_brief(response)}"
        ) from None


def assert_is_list(response: requests.Response, expected_len: int | None = None) -> list:
    data = assert_json(response)
    assert isinstance(data, list), (
        f"期望返回数组，实际是 {type(data).__name__}；url={response.url}，body={_brief(response)}"
    )
    if expected_len is not None:
        assert len(data) == expected_len, (
            f"数组长度不符：期望 {expected_len}，实际 {len(data)}；url={response.url}"
        )
    return data


def assert_is_dict(response: requests.Response) -> dict:
    data = assert_json(response)
    assert isinstance(data, dict), (
        f"期望返回对象，实际是 {type(data).__name__}；url={response.url}，body={_brief(response)}"
    )
    return data


def assert_fields_exist(obj: Mapping[str, Any], fields: Iterable[str], where: str = "响应体") -> None:
    missing = [field for field in fields if field not in obj]
    assert not missing, f"{where}缺少字段 {missing}；实际字段 {sorted(obj.keys())}"


def assert_schema(obj: Mapping[str, Any], schema: Mapping[str, str], where: str = "响应体") -> None:
    """按 {字段名: 类型名} 校验字段存在且类型正确。"""
    assert_fields_exist(obj, schema.keys(), where)
    for field, type_name in schema.items():
        expected_type = TYPE_MAP[type_name]
        value = obj[field]
        # bool 是 int 的子类，单独排除，避免把 true 当成整数通过
        if type_name in ("int", "float") and isinstance(value, bool):
            raise AssertionError(f"{where}.{field} 期望 {type_name}，实际是 bool：{value!r}")
        assert isinstance(value, expected_type), (
            f"{where}.{field} 类型不符：期望 {type_name}，实际 {type(value).__name__}，值={value!r}"
        )


def assert_values_equal(obj: Mapping[str, Any], expected: Mapping[str, Any], where: str = "响应体") -> None:
    """校验回显字段值一致（允许服务端额外补充 id 等字段）。"""
    for field, expected_value in expected.items():
        actual = obj.get(field)
        assert actual == expected_value, (
            f"{where}.{field} 回显不一致：期望 {expected_value!r}，实际 {actual!r}"
        )


def assert_content_type_json(response: requests.Response) -> None:
    content_type = response.headers.get("Content-Type", "")
    assert "application/json" in content_type.lower(), (
        f"Content-Type 期望包含 application/json，实际 {content_type!r}；url={response.url}"
    )


def assert_response_time(elapsed_ms: float, sla_ms: int, api: str = "") -> None:
    assert elapsed_ms <= sla_ms, f"{api} 响应耗时 {elapsed_ms} ms 超过 SLA {sla_ms} ms"


def assert_sorted_by_key(items: Sequence[Mapping[str, Any]], key: str, where: str = "") -> None:
    values = [item[key] for item in items]
    assert values == sorted(values), f"{where} 未按 {key} 升序排列：{values[:10]}"
