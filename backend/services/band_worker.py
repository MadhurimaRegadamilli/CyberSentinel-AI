"""Optional Band SDK worker for collaboration on synthetic event investigations."""

import asyncio
import os
import re
from typing import Any

from dotenv import load_dotenv
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.graph import END, START, MessagesState, StateGraph

from band import Agent
from band.adapters import LangGraphAdapter

from backend.agents.orchestrator import InvestigationOrchestrator
from backend.config import ROOT

load_dotenv(ROOT / ".env")

SENDER = re.compile(r"^\[(?P<sender>[^\]]+)\]:\s*(?P<text>.*)$", re.DOTALL)
EVENT_ID = re.compile(r"\bevt-\d{3}\b", re.IGNORECASE)
checkpointer = InMemorySaver()


def graph_factory(band_tools: list[Any]):
    send_message = next(tool for tool in band_tools if tool.name == "band_send_message")
    orchestrator = InvestigationOrchestrator()

    async def investigate(state: MessagesState) -> dict[str, list[Any]]:
        if not state["messages"]:
            return {"messages": []}
        content = str(state["messages"][-1].content)
        sender_match = SENDER.match(content)
        sender = sender_match.group("sender") if sender_match else "there"
        request = sender_match.group("text") if sender_match else content
        event_match = EVENT_ID.search(request)
        if not event_match:
            answer = "Name a synthetic event ID such as evt-001 to request an investigation."
        else:
            event_id = event_match.group(0).lower()
            try:
                result = await asyncio.to_thread(orchestrator.investigate, event_id, True)
                answer = (
                    f"{event_id}: Guardian assessed {result['guardian']['verdict']} risk "
                    f"({result['guardian']['risk_score']}/100). "
                    f"{result['guardian']['explanation']} Human review is required."
                )
            except KeyError:
                answer = f"{event_id} is not present in the synthetic login dataset."
        await send_message.ainvoke({"content": answer, "mentions": [sender]})
        return {"messages": []}

    builder = StateGraph(MessagesState)
    builder.add_node("investigate", investigate)
    builder.add_edge(START, "investigate")
    builder.add_edge("investigate", END)
    return builder.compile(checkpointer=checkpointer)


async def main() -> None:
    config_path = os.getenv("BAND_AGENT_CONFIG", str(ROOT / "agent_config.yaml"))
    agent = Agent.from_config(
        "cybersentinel",
        adapter=LangGraphAdapter(graph_factory=graph_factory),
        config_path=config_path,
    )
    await agent.run()


if __name__ == "__main__":
    asyncio.run(main())
