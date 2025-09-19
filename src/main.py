import sys
from typing import Optional
from rich.console import Console
from rich.panel import Panel
from rich.table import Table

from src.agent.agent import build_agent, run_agent, iter_agent_trace

console = Console()


def print_trace(question: str) -> None:
    app = build_agent()
    console.print(Panel.fit(question, title="用户问题", border_style="cyan"))
    console.print("开始执行，以下为思考/规划/执行过程：\n", style="green")

    for event in iter_agent_trace(app, question):
        etype = event.get("type")
        if etype == "thinking":
            console.rule("思考/规划")
            console.print(event.get("content", ""))
        elif etype == "tool_call":
            console.rule("计划调用工具")
            console.print(f"工具: [bold]{event.get('name')}[/bold]")
            console.print(f"参数: {event.get('args')}")
        elif etype == "tool_result":
            console.rule("工具结果")
            console.print(f"工具: [bold]{event.get('name')}[/bold]")
            console.print(event.get("content", ""))
        elif etype == "final":
            console.rule("最终回答")
            console.print(event.get("content", ""), style="magenta")


def main() -> None:
    args = sys.argv[1:]
    trace_mode = False
    if args and args[0] == "--trace":
        trace_mode = True
        args = args[1:]

    if args:
        question = " ".join(args)
    else:
        console.print(Panel.fit("请输入你的问题：", title="Agent"))
        question = input().strip()

    if not question:
        console.print("未提供问题，已退出。")
        return

    if trace_mode:
        print_trace(question)
        return

    console.print(Panel.fit(question, title="用户问题", border_style="cyan"))

    app = build_agent()
    console.print("正在思考与规划，并按需调用工具…", style="green")
    answer = run_agent(app, question, stream=True)

    console.print(Panel.fit(answer or "(无内容)", title="Agent 回答", border_style="magenta"))


if __name__ == "__main__":
    main()
