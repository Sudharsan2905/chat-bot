from fastapi import FastAPI
from contextlib import asynccontextmanager
from app.core.config import get_settings
from app.core.database import init_database
import logging

settings = get_settings()
logging.basicConfig(
    level=logging.INFO,
    format="%(levelname)s : %(asctime)s - %(name)s : %(message)s",
)
logger = logging.getLogger("Main Module")


@asynccontextmanager
async def lifespan(app: FastAPI):
    try:
        logger.info("Starting application...")
        init_database()
        logger.info("Database initialized")
        yield
    except Exception as e:
        logger.error(f"Error on Life Span {e}")
        raise
    finally:
        logger.info("Shutting down application...")


app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    debug=settings.DEBUG,
    lifespan=lifespan,
    description=settings.APP_DESCRIPTION,
)


@app.get("/", tags=["Root"])
def root():
    return {
        "message": f"Welcome to {settings.APP_NAME}",
        "version": settings.APP_VERSION,
        "status": "Success",
    }


@app.get("/health", tags=["health"])
def health_check():
    return {
        "status": "healthy",
        "app": settings.APP_NAME,
        "version": settings.APP_VERSION,
    }


if __name__ == "__main__":
    import uvicorn

    uvicorn.run("app.main:app", port=settings.PORT, reload=settings.DEBUG)
