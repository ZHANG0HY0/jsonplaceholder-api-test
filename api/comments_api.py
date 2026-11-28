"""Comments 资源接口封装。"""
from typing import Any, Optional

import requests

from api.client import ApiClient


class CommentsApi:
    def __init__(self, client: ApiClient) -> None:
        self.client = client

    def list(self, params: Optional[dict] = None) -> requests.Response:
        return self.client.get("/comments", params=params)

    def detail(self, comment_id: Any) -> requests.Response:
        return self.client.get(f"/comments/{comment_id}")
