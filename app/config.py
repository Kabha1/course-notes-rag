"""Settings, read from environment variables (or a .env file)."""

import os
from dataclasses import dataclass

from dotenv import load_dotenv

load_dotenv()


@dataclass(frozen=True)
class Settings:
    db_path: str
    collection: str
    provider: str
    anthropic_model: str
    ollama_model: str
    ollama_url: str
    chunk_size: int
    chunk_overlap: int
    top_k: int


def load_settings() -> Settings:
    return Settings(
        db_path=os.getenv("RAG_DB_PATH", "./chroma_db"),
        collection=os.getenv("RAG_COLLECTION", "course_notes"),
        provider=os.getenv("LLM_PROVIDER", "anthropic").lower(),
        anthropic_model=os.getenv("ANTHROPIC_MODEL", "claude-sonnet-5-5"),
        ollama_model=os.getenv("OLLAMA_MODEL", "llama3.2"),
        ollama_url=os.getenv("OLLAMA_URL", "http://localhost:11434"),
        chunk_size=int(os.getenv("CHUNK_SIZE", "800")),
        chunk_overlap=int(os.getenv("CHUNK_OVERLAP", "150")),
        top_k=int(os.getenv("TOP_K", "4")),
    )
