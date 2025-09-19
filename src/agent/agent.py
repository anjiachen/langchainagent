from typing import Iterable, Dict, Any, Generator, List
from functools import lru_cache

from langgraph.prebuilt import create_react_agent

from src.config import settings
from src.tools.bocha_search import bocha_search
from src.tools.qa_tool import domain_qa


SYSTEM_PROMPT = (
    "你是一个会自主规划的智能体。\n"
    "- 当需要获取互联网上的最新信息、新闻或站点数据时，优先使用工具 `bocha_search`。\n"
    "- 当问题更像是知识类问答或需要结构化解读时，优先使用工具 `domain_qa`。\n"
    "- 在行动前先进行简短的思考与计划，然后逐步执行（ReAct）。\n"
    "- 工具返回的 JSON 字符串请先提炼关键信息再答复用户，必要时可附上引用。\n"
)


@lru_cache(maxsize=1)
def _cached_agent():
    # 惰性导入，降低模块导入时的开销
    from langchain_openai import ChatOpenAI

    llm = ChatOpenAI(
        model=settings.moonshot_model,
        base_url=settings.moonshot_base_url,
        api_key=settings.moonshot_api_key,
        temperature=0.3,
    )
    tools = [bocha_search, domain_qa]
    app = create_react_agent(llm, tools=tools, prompt=SYSTEM_PROMPT)
    return app


def build_agent():
    return _cached_agent()


def run_agent(app, question: str, stream: bool = True) -> str:
    """运行 Agent。返回最终回答文本。"""
    inputs = {"messages": [{"role": "user", "content": question}]}

    final_text = ""

    if not stream:
        result = app.invoke(inputs)
        messages = result.get("messages", [])
        if messages:
            last = messages[-1]
            final_text = getattr(last, "content", str(last))
        return final_text

    for event in app.stream(inputs, stream_mode="values"):
        messages = event.get("messages", [])  # type: ignore
        if messages:
            last = messages[-1]
            if getattr(last, "type", None) == "ai":
                final_text = getattr(last, "content", final_text)
    return final_text


def iter_agent_trace(app, question: str) -> Generator[Dict[str, Any], None, None]:
    """以事件流形式输出思考/规划/执行过程，便于 CLI/前端展示。

    事件类型：
    - thinking: LLM 的自然语言思考（从 AIMessage 中抽取）
    - tool_call: 计划执行的工具及参数
    - tool_result: 工具执行结果（已简化）
    - final: 最终回答
    """
    inputs = {"messages": [{"role": "user", "content": question}]}

    last_ai_text: str = ""

    for update in app.stream(inputs, stream_mode="updates"):
        # update 是一个 dict，key 为节点名，如 agent/tools，值是增量
        for node, payload in update.items():
            if node == "agent" and isinstance(payload, dict):
                msgs: List[Any] = payload.get("messages", [])
                if msgs:
                    msg = msgs[-1]
                    ai_text = getattr(msg, "content", None)
                    tool_calls = getattr(msg, "tool_calls", None)
                    if ai_text:
                        # 输出模型的思考/规划片段
                        last_ai_text = ai_text
                        yield {"type": "thinking", "content": ai_text}
                    if tool_calls:
                        for call in tool_calls:
                            yield {
                                "type": "tool_call",
                                "name": call.get("name"),
                                "args": call.get("args"),
                            }
            elif node == "tools" and isinstance(payload, dict):
                msgs: List[Any] = payload.get("messages", [])
                if msgs:
                    tool_msg = msgs[-1]
                    name = getattr(tool_msg, "name", "tool")
                    content = getattr(tool_msg, "content", "")
                    # 截断过长内容
                    if isinstance(content, str) and len(content) > 800:
                        content = content[:800] + "..."  # 简化
                    yield {"type": "tool_result", "name": name, "content": content}

    # 结束后再取最终结果
    result = app.invoke(inputs)
    messages = result.get("messages", [])
    final_text = last_ai_text
    if messages:
        last = messages[-1]
        final_text = getattr(last, "content", last_ai_text)
    yield {"type": "final", "content": final_text}
