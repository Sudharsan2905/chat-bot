from pydantic import BaseModel


class DocumentUploadResponse(BaseModel):
    filename: str
    chunks_count: int
    status: str = "ingested"


class DocumentListResponse(BaseModel):
    documents: list[str]
    total_chunks: int


class BulkUploadResponse(BaseModel):
    files: list[DocumentUploadResponse]
    total_chunks: int
