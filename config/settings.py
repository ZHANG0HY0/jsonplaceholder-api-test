"""全局配置：统一从环境变量读取，本地与 CI 共用同一套代码。"""
import os


BASE_URL = os.getenv("API_BASE_URL", "https://jsonplaceholder.typicode.com").rstrip("/")
TIMEOUT = float(os.getenv("API_TIMEOUT", "15"))
# 单接口响应时间上限（毫秒），用于性能冒烟，不追求严格压测
SLA_MS = int(os.getenv("API_SLA_MS", "3000"))
