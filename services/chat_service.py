import json
from typing import AsyncGenerator

from graph.builder import build_graph

graph = build_graph()


def conversation(user_id: str, q: str) -> str:
    result = graph.invoke({"user_id": user_id, "question": q})
    return result["messages"][-1].content


async def stream_conversation(user_id: str, q: str) -> AsyncGenerator[str, None]:
    """Yield SSE-formatted token chunks from the generate_answer node.

    graph.astream_events runs the full pipeline to completion — summarize and
    store_memory still execute — we just tap the token stream as it flows through
    generate_answer and forward each token to the client immediately.

    SSE format:
        data: {"token": "Hello"}\n\n
        ...
        data: [DONE]\n\n
    """
    try:
        async for event in graph.astream_events(
            {"user_id": user_id, "question": q},
            version="v2",
        ):
            # on_chat_model_stream fires once per token from any LLM call in the graph.
            # We filter by langgraph_node so we only stream the answer, not the summarize node.
            if (
                event["event"] == "on_chat_model_stream"
                and event.get("metadata", {}).get("langgraph_node") == "generate_answer"
            ):
                token = event["data"]["chunk"].content
                if token:
                    yield f"data: {json.dumps({'token': token})}\n\n"
    except Exception as e:
        yield f"data: {json.dumps({'error': str(e)})}\n\n"
    finally:
        yield "data: [DONE]\n\n"