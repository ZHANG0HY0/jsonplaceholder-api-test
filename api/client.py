"""HTTP 客户端薄封装：统一 base_url、超时、会话复用、请求日志与耗时统计。

不做过厚的二次封装，保持每个用例都能直接拿到 requests.Response，
方便断言状态码、响应体、响应头与耗时。
"""
import time
from typing import Any, Optional

import requests

from config.settings import BASE_URL, TIMEOUT
from utils.logger import get_logger

log = get_logger()


class ApiClient:
    def __init__(self, base_url: str = BASE_URL, timeout: float = TIMEOUT) -> None:
        self.base_url = base_url.rstrip("/")
        self.timeout = timeout
        self.session = requests.Session()
        self.session.headers.update({"Accept": "application/json"})
        self.last_response: Optional[requests.Response] = None
        self.last_elapsed_ms: float = 0.0

    def request(self, method: str, path: str, **kwargs: Any) -> requests.Response:
        url = f"{self.base_url}/{path.lstrip('/')}"
        kwargs.setdefault("timeout", self.timeout)

        start = time.perf_counter()
        response = self.session.request(method.upper(), url, **kwargs)
        self.last_elapsed_ms = round((time.perf_counter() - start) * 1000, 1)
        self.last_response = response

        log.info(
            f"{method.upper():<6} {path:<28} -> {response.status_code} "
            f"({self.last_elapsed_ms} ms, {len(response.content)} B)"
        )
        return response

    def get(self, path: str, **kwargs: Any) -> requests.Response:
        return self.request("GET", path, **kwargs)

    def post(self, path: str, **kwargs: Any) -> requests.Response:
        return self.request("POST", path, **kwargs)

    def put(self, path: str, **kwargs: Any) -> requests.Response:
        return self.request("PUT", path, **kwargs)

    def patch(self, path: str, **kwargs: Any) -> requests.Response:
        return self.request("PATCH", path, **kwargs)

    def delete(self, path: str, **kwargs: Any) -> requests.Response:
        return self.request("DELETE", path, **kwargs)

    def close(self) -> None:
        self.session.close()
