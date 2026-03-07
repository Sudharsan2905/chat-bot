from fastapi import FastAPI
from contextlib import asynccontextmanager
from collections.abc import AsyncGenerator
from openai import OpenAI
from app.core.config import get_settings
from app.core.database import create_db_engine, create_session_factory, init_database
from app.core.chromadb import create_chroma_client, create_chroma_collection
import logging
import os

logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator[None, None]:
    settings = get_settings()
    logger.info("Starting application...")

    engine = create_db_engine()
    app.state.engine = engine
    app.state.session_factory = create_session_factory(engine)
    init_database(engine)
    logger.info("Database engine created and tables initialized")

    chroma_client = create_chroma_client()
    app.state.chroma_client = chroma_client
    app.state.chroma_collection = create_chroma_collection(chroma_client)
    logger.info("ChromaDB client and collection initialized")

    app.state.openai_client = OpenAI(api_key=settings.OPENAI_API_KEY)
    logger.info("OpenAI client initialized")

    os.makedirs(settings.UPLOAD_DIR, exist_ok=True)

    yield

    logger.info("Shutting down application...")
    app.state.engine.dispose()
    logger.info("Database engine disposed")
