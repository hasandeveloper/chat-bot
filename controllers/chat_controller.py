import logging

from fastapi import APIRouter, Header, HTTPException
from fastapi.responses import StreamingResponse

from schemas.chat import ChatRequest
from services.chat_service import conversation, stream_conversation

logger = logging.getLogger(__name__)
router = APIRouter()


@router.post("/chat")
def chat_controller(
    request: ChatRequest,
    x_user_id: str = Header(default="anonymous"),
):
    try:
        answer = conversation(user_id=x_user_id, q=request.q)
        logger.info("Chat response generated for user %s", x_user_id)
        return {"status": "success", "data": answer}
    except Exception:
        logger.exception("Chat failed for user %s", x_user_id)
        raise HTTPException(status_code=500, detail="Failed to generate a response")


@router.post("/chat/stream")
async def chat_stream_controller(
    request: ChatRequest,
    x_user_id: str = Header(default="anonymous"),
):
    """Stream the answer token by token using Server-Sent Events (SSE).

    Each event: data: {"token": "..."}\n\n
    Final event: data: [DONE]\n\n

    curl example:
        curl -X POST http://localhost:8000/api/chat/stream \
             -H "Content-Type: application/json" \
             -H "X-User-ID: user_123" \
             -d '{"q": "what is the return policy?"}' --no-buffer
    """
    logger.info("Stream chat started for user %s", x_user_id)
    return StreamingResponse(
        stream_conversation(user_id=x_user_id, q=request.q),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "X-Accel-Buffering": "no",  # tells nginx not to buffer SSE chunks
        },
    )
