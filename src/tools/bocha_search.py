from typing import Any, Dict
import httpx
import orjson
from langchain_core.tools import tool

from src.config import settings


class BochaSearchClient:
    def __init__(self, api_key: str, base_url: str) -> None:
        self.api_key = api_key
        self.base_url = base_url

    def search(
        self,
        query: str,
        freshness: str = "noLimit",
        count: int = 10,
        answer: bool = False,
        stream: bool = False,
        timeout: int = 20,
    ) -> Dict[str, Any]:
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
        }
        payload = {
            "query": query,
            "freshness": freshness,
            "count": count,
            "answer": answer,
            "stream": stream,
        }
        with httpx.Client(timeout=timeout) as client:
            resp = client.post(self.base_url, headers=headers, json=payload)
            resp.raise_for_status()
            return resp.json()


_client = BochaSearchClient(settings.bocha_api_key, settings.bocha_base_url)


@tool("bocha_search")
def bocha_search(query: str, count: int = 10, freshness: str = "noLimit") -> str:
    """联网搜索网页资讯。适用于需要最新信息、事实核验、新闻或站点检索的场景。

    参数：
    - query: 搜索关键词或问题
    - count: 结果条数上限（默认 10）
    - freshness: 时效性过滤，如 noLimit、day、week、month
    返回：JSON 字符串，包含搜索接口的原始响应，便于后续解析与引用。
    """
    data = _client.search(query=query, freshness=freshness, count=count)
    return orjson.dumps(data, option=orjson.OPT_INDENT_2).decode("utf-8")



