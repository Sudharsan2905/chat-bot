from fastapi import APIRouter
from app.core.config import get_settings

router = APIRouter(tags=["Core"])

settings = get_settings()


@router.get("/")
def root() -> dict[str, str]:
    return {
        "message": f"Welcome to {settings.APP_NAME}",
        "version": settings.APP_VERSION,
        "status": "running",
    }


@router.get("/health")
def health_check() -> dict[str, str]:
    return {
        "status": "healthy",
        "app": settings.APP_NAME,
        "version": settings.APP_VERSION,
    }
