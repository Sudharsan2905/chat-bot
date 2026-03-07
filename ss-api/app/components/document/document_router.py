from fastapi import APIRouter, Depends, Request, UploadFile, File
from fastapi.responses import JSONResponse
from app.common.dependencies import get_current_user
from app.common.response import success_response
from app.components.user.user_model import User
from app.components.document.document_service import DocumentService

router = APIRouter(prefix="/documents", tags=["Documents"])


@router.post("/upload", status_code=201)
async def upload_document(
    request: Request,
    file: UploadFile = File(...),
    current_user: User = Depends(get_current_user),
) -> JSONResponse:
    service = DocumentService(collection=request.app.state.chroma_collection)
    result = await service.ingest_file(file, current_user.id)
    return success_response(data=result.model_dump(), message="Document uploaded and ingested", status_code=201)


@router.post("/upload/bulk", status_code=201)
async def upload_documents(
    request: Request,
    files: list[UploadFile] = File(...),
    current_user: User = Depends(get_current_user),
) -> JSONResponse:
    service = DocumentService(collection=request.app.state.chroma_collection)
    result = await service.ingest_files(files, current_user.id)
    return success_response(
        data=result.model_dump(),
        message=f"{len(files)} documents uploaded and ingested",
        status_code=201,
    )


@router.get("")
def list_documents(
    request: Request,
    current_user: User = Depends(get_current_user),
) -> JSONResponse:
    service = DocumentService(collection=request.app.state.chroma_collection)
    result = service.list_documents(current_user.id)
    return success_response(data=result.model_dump(), message="Documents retrieved")


@router.delete("/{filename}")
def delete_document(
    request: Request,
    filename: str,
    current_user: User = Depends(get_current_user),
) -> JSONResponse:
    service = DocumentService(collection=request.app.state.chroma_collection)
    count = service.delete_document(filename, current_user.id)
    return success_response(data={"filename": filename, "chunks_deleted": count}, message="Document deleted")
