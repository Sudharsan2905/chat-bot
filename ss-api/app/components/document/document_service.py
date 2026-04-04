import re
import uuid
import logging
from io import BytesIO
from pathlib import Path
from fastapi import UploadFile
from chromadb.api.models.Collection import Collection
from app.core.config import get_settings
from app.core.exceptions import BadRequestException
from app.components.document.document_schema import (
    DocumentUploadResponse,
    DocumentListResponse,
    BulkUploadResponse,
)

logger = logging.getLogger(__name__)


class DocumentService:
    def __init__(self, collection: Collection) -> None:
        self.collection = collection
        self.settings = get_settings()

    async def ingest_file(
        self, file: UploadFile, user_id: int
    ) -> DocumentUploadResponse:
        self._validate_file(file)
        raw = await file.read()
        content = self._extract_text(raw, file.filename or "unknown")
        chunks = self._split_text(content)

        if not chunks:
            raise BadRequestException(
                message="Empty file", detail="File contains no extractable text"
            )

        filename = file.filename or "unknown"
        ids = [f"{user_id}_{filename}_{uuid.uuid4().hex[:8]}" for _ in chunks]
        metadatas = [
            {"user_id": user_id, "filename": filename, "chunk_index": i}
            for i in range(len(chunks))
        ]

        self.collection.add(documents=chunks, ids=ids, metadatas=metadatas)
        logger.info(
            "Ingested %d chunks from '%s' for user %d", len(chunks), filename, user_id
        )

        return DocumentUploadResponse(filename=filename, chunks_count=len(chunks))

    async def ingest_files(
        self, files: list[UploadFile], user_id: int
    ) -> BulkUploadResponse:
        results: list[DocumentUploadResponse] = []
        total = 0
        for file in files:
            result = await self.ingest_file(file, user_id)
            results.append(result)
            total += result.chunks_count
        return BulkUploadResponse(files=results, total_chunks=total)

    def list_documents(self, user_id: int) -> DocumentListResponse:
        all_metadata = self.collection.get(where={"user_id": user_id})
        filenames: set[str] = set()
        if all_metadata["metadatas"]:
            for meta in all_metadata["metadatas"]:
                filenames.add(meta.get("filename", "unknown"))
        total_chunks = len(all_metadata["ids"]) if all_metadata["ids"] else 0
        return DocumentListResponse(
            documents=sorted(filenames), total_chunks=total_chunks
        )

    def delete_document(self, filename: str, user_id: int) -> int:
        results = self.collection.get(
            where={"$and": [{"user_id": user_id}, {"filename": filename}]},
        )
        if not results["ids"]:
            raise BadRequestException(
                message="Document not found", detail=f"No chunks found for '{filename}'"
            )
        count = len(results["ids"])
        self.collection.delete(ids=results["ids"])
        logger.info("Deleted %d chunks for '%s' (user %d)", count, filename, user_id)
        return count

    def _validate_file(self, file: UploadFile) -> None:
        if not file.filename:
            raise BadRequestException(
                message="Invalid file", detail="Filename is required"
            )
        ext = Path(file.filename).suffix.lower()
        if ext not in self.settings.ALLOWED_EXTENSIONS:
            raise BadRequestException(
                message="Unsupported file type",
                detail=f"Allowed types: {', '.join(self.settings.ALLOWED_EXTENSIONS)}",
            )
        max_bytes = self.settings.MAX_FILE_SIZE_MB * 1024 * 1024
        if file.size and file.size > max_bytes:
            raise BadRequestException(
                message="File too large",
                detail=f"Maximum file size is {self.settings.MAX_FILE_SIZE_MB}MB",
            )

    @staticmethod
    def _extract_text(raw: bytes, filename: str) -> str:
        ext = Path(filename).suffix.lower()
        if ext == ".pdf":
            return _extract_pdf_text(raw)
        return raw.decode("utf-8", errors="ignore")

    def _split_text(self, text: str) -> list[str]:
        chunk_size = self.settings.CHUNK_SIZE
        overlap = self.settings.CHUNK_OVERLAP
        chunks: list[str] = []
        sentences = re.split(r"(?<=[.!?\n])\s+", text)
        current_chunk = ""

        for sentence in sentences:
            if len(current_chunk) + len(sentence) > chunk_size and current_chunk:
                chunks.append(current_chunk.strip())
                words = current_chunk.split()
                overlap_text = (
                    " ".join(words[-overlap:])
                    if len(words) > overlap
                    else current_chunk
                )
                current_chunk = overlap_text + " " + sentence
            else:
                current_chunk += (" " + sentence) if current_chunk else sentence

        if current_chunk.strip():
            chunks.append(current_chunk.strip())

        return chunks


def _extract_pdf_text(raw: bytes) -> str:
    try:
        from pypdf import PdfReader
    except ImportError as e:
        raise BadRequestException(
            message="PDF support not available",
            detail="Install 'pypdf' package to enable PDF uploads",
        ) from e

    reader = PdfReader(BytesIO(raw))
    pages: list[str] = []
    for page in reader.pages:
        text = page.extract_text()
        if text:
            pages.append(text)
    return "\n\n".join(pages)
