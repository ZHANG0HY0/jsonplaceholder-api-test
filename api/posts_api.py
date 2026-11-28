"""Posts 资源接口封装：方法名即业务动作，用例层不再拼 URL。"""
from typing import Any, Dict, Optional

import requests

from api.client import ApiClient


class PostsApi:
    def __init__(self, client: ApiClient) -> None:
        self.client = client

    def list(self, params: Optional[Dict[str, Any]] = None) -> requests.Response:
        return self.client.get("/posts", params=params)

    def detail(self, post_id: Any) -> requests.Response:
        return self.client.get(f"/posts/{post_id}")

    def create(self, payload: Dict[str, Any]) -> requests.Response:
        return self.client.post("/posts", json=payload)

    def update(self, post_id: Any, payload: Dict[str, Any]) -> requests.Response:
        return self.client.put(f"/posts/{post_id}", json=payload)

    def partial_update(self, post_id: Any, payload: Dict[str, Any]) -> requests.Response:
        return self.client.patch(f"/posts/{post_id}", json=payload)

    def delete(self, post_id: Any) -> requests.Response:
        return self.client.delete(f"/posts/{post_id}")

    def comments(self, post_id: Any) -> requests.Response:
        return self.client.get(f"/posts/{post_id}/comments")
