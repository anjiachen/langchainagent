from typing import Any, Dict, List
import uuid
import httpx
from langchain_core.tools import tool

from src.config import settings


class QAToolClient:
    def __init__(self, api_key: str, base_url: str) -> None:
        self.api_key = api_key
        self.base_url = base_url

    def ask(self, question: str, stream: bool = False, detail: bool = False) -> str:
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
        }
        payload: Dict[str, Any] = {
            "chatId": str(uuid.uuid4()),
            "stream": stream,
            "detail": detail,
            "messages": [
                {"content": question, "role": "user"},
            ],
            "variables": {},
        }
        with httpx.Client(timeout=30) as client:
            resp = client.post(self.base_url, headers=headers, json=payload)
            resp.raise_for_status()
            data = resp.json()
        try:
            return data["choices"][0]["message"]["content"]
        except Exception:
            return str(data)


_client = QAToolClient(settings.qa_api_key, settings.qa_base_url)


@tool("domain_qa")
def domain_qa(question: str) -> str:
    """领域问答接口。适合对给定问题进行直接问答归纳，总结与解析。当用户的问题不涉及实时性，而是普通知识性问题时，可以调用该工具。

    参数：
    - question: 用户问题
    返回：纯文本答案。
    """
    return _client.ask(question=question, stream=False, detail=False)
