import logging

from fastapi import APIRouter, HTTPException

from db.redis_client import redis
from db.vector import get_vectorstore
from schemas.ingest import (
    DeleteResponse,
    DocListResponse,
    DocStatus,
    IngestRequest,
    IngestResponse,
)
from services.ingest_service import ingest_file

logger = logging.getLogger(__name__)
router = APIRouter()


@router.post("/ingest", response_model=IngestResponse)
def ingest(request: IngestRequest):
    try:
        result = ingest_file(request.file_name, str(request.s3_url))
        return {"status": "success", "data": result}
    except Exception:
        logger.exception("Ingest failed for %s", request.file_name)
        raise HTTPException(status_code=500, detail="Failed to ingest file")


@router.get("/ingest/docs", response_model=DocListResponse)
def list_docs(limit: int = 50, offset: int = 0):
    """List all ingested documents and their current status."""
    # We keep track of all ingested document IDs in a Redis set called "ingest:doc_ids". To list all documents, we fetch all doc IDs from that set, then retrieve the status hash for each doc ID.
    doc_ids = sorted(redis.smembers("ingest:doc_ids"))
    page = doc_ids[offset : offset + limit]
    docs = [{"doc_id": doc_id, **redis.hgetall(f"ingest_status:{doc_id}")} for doc_id in page]
    return {"total": len(doc_ids), "docs": docs}


# NOTE: must stay registered after /ingest/docs above — Starlette matches
# routes in registration order, so a dynamic {doc_id} route declared first
# would swallow requests to /ingest/docs (treating "docs" as a doc_id).
@router.get("/ingest/{doc_id}", response_model=DocStatus)
def get_doc(doc_id: str):
    """Get the ingest status of a specific document."""
    status = redis.hgetall(f"ingest_status:{doc_id}")
    if not status:
        raise HTTPException(status_code=404, detail=f"No record found for '{doc_id}'")
    return {"doc_id": doc_id, **status}


@router.delete("/ingest/{doc_id}", response_model=DeleteResponse)
def delete_doc(doc_id: str):
    """Delete a document from ChromaDB and all its Redis tracking keys."""
    # Check the document actually exists before attempting cleanup
    status = redis.hgetall(f"ingest_status:{doc_id}")
    if not status:
        raise HTTPException(status_code=404, detail=f"No record found for '{doc_id}'")

    # 1. Remove all chunks for this doc from ChromaDB
    vs = get_vectorstore()
    results = vs._collection.get(where={"doc_id": doc_id})
    if results["ids"]:
        vs._collection.delete(ids=results["ids"])
        logger.info("Deleted %d chunks from ChromaDB for %s", len(results["ids"]), doc_id)

    # 2. Remove file hash from global content-hash registry so the same
    #    PDF can be re-ingested under a new name later without being blocked
    file_hash = status.get("file_hash")
    if file_hash:
        redis.hdel("ingest:content_hashes", file_hash)

    # 3. Clean up all per-document Redis keys
    redis.delete(f"ingest_status:{doc_id}")
    redis.delete(f"doc_chunks:{doc_id}")
    redis.srem("ingest:doc_ids", doc_id)

    logger.info("Deleted document %s", doc_id)
    return {"status": "deleted", "doc_id": doc_id}
