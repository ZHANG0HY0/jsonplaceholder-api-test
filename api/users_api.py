"""Users 资源接口封装。"""
from typing import Any, Optional

import requests

from api.client import ApiClient


class UsersApi:
    def __init__(self, client: ApiClient) -> None:
        self.client = client

    def list(self, params: Optional[dict] = None) -> requests.Response:
        return self.client.get("/users", params=params)

    def detail(self, user_id: Any) -> requests.Response:
        return self.client.get(f"/users/{user_id}")
