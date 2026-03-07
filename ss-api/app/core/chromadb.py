import chromadb
from chromadb.api import ClientAPI
from app.core.config import get_settings


def create_chroma_client() -> ClientAPI:
    settings = get_settings()
    return chromadb.PersistentClient(path=settings.CHROMA_PERSIST_DIR)


def create_chroma_collection(client: ClientAPI) -> chromadb.Collection:
    settings = get_settings()
    return client.get_or_create_collection(
        name=settings.CHROMA_COLLECTION_NAME,
        metadata={"hnsw:space": "cosine"},
    )
