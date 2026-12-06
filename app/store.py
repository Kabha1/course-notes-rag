"""The vector database (Chroma), saved to disk so it survives restarts."""

import chromadb

from app.config import Settings


def get_collection(settings: Settings, embedding_function=None):
    client = chromadb.PersistentClient(path=settings.db_path)
    kwargs = {"name": settings.collection}
    if embedding_function is not None:
        kwargs["embedding_function"] = embedding_function
    return client.get_or_create_collection(**kwargs)
