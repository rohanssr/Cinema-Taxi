import chromadb
from chromadb.config import Settings as ChromaSettings
from chromadb.api.models.Collection import Collection
import os
import logging
from typing import Optional
from app.config import get_settings

logger = logging.getLogger("cinema_taxi.chromadb")

_chroma_client: Optional[chromadb.ClientAPI] = None
_media_collection: Optional[Collection] = None


def init_chroma_db():
    global _chroma_client, _media_collection
    settings = get_settings()
    
    persist_dir = os.path.abspath(settings.CHROMA_PERSIST_DIRECTORY)
    os.makedirs(persist_dir, exist_ok=True)

    _chroma_client = chromadb.PersistentClient(
        path=persist_dir,
        settings=ChromaSettings(anonymized_telemetry=False)
    )

    # Use cosine distance space
    _media_collection = _chroma_client.get_or_create_collection(
        name=settings.CHROMA_COLLECTION_NAME,
        metadata={"hnsw:space": "cosine"}
    )
    logger.info("ChromaDB initialized at %s with collection '%s'", persist_dir, settings.CHROMA_COLLECTION_NAME)
    return _chroma_client


def get_chroma_client() -> chromadb.ClientAPI:
    global _chroma_client
    if _chroma_client is None:
        init_chroma_db()
    return _chroma_client


def get_media_collection() -> Collection:
    global _media_collection
    if _media_collection is None:
        init_chroma_db()
    return _media_collection
