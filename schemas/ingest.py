import re

from pydantic import BaseModel, HttpUrl, field_validator


class IngestRequest(BaseModel):
    file_name: str
    s3_url: HttpUrl

    @field_validator("s3_url")
    @classmethod
    def must_be_pdf(cls, v: HttpUrl) -> HttpUrl:
        if not str(v).lower().endswith(".pdf"):
            raise ValueError(
                "URL must point to a PDF file, e.g. "
                "https://my-bucket.s3.amazonaws.com/policy.pdf"
            )
        return v

    @field_validator("file_name")
    @classmethod
    def safe_file_name(cls, v: str) -> str:
        v = v.strip()
        if not v:
            raise ValueError("file_name cannot be empty")
        if re.search(r"[/\\.]", v):
            raise ValueError("file_name must not contain path separators or dots")
        if len(v) > 128:
            raise ValueError("file_name too long (max 128 characters)")
        return v


class IngestResult(BaseModel):
    doc_id: str
    status: str
    version: str | None = None
    added: int | None = None
    removed: int | None = None
    total: int | None = None
    reason: str | None = None


class IngestResponse(BaseModel):
    status: str
    data: IngestResult


class DocStatus(BaseModel):
    doc_id: str
    status: str
    file_name: str | None = None
    file_hash: str | None = None
    version: str | None = None
    total_chunks: str | None = None
    error: str | None = None
    updated_at: str | None = None


class DocListResponse(BaseModel):
    total: int
    docs: list[DocStatus]


class DeleteResponse(BaseModel):
    status: str
    doc_id: str
