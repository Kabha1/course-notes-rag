"""Load notes (PDF, Markdown, text), split them into chunks and store them.

Usage:
    python -m app.ingest data/notes
"""

import re
import sys
from pathlib import Path

from pypdf import PdfReader

SUPPORTED = {".pdf", ".md", ".txt"}


def read_file(path: Path) -> list[tuple[int, str]]:
    """Return (page_number, text) pairs. Non-PDF files count as one page."""
    if path.suffix.lower() == ".pdf":
        reader = PdfReader(str(path))
        return [(i + 1, page.extract_text() or "") for i, page in enumerate(reader.pages)]
    return [(1, path.read_text(encoding="utf-8", errors="ignore"))]


def chunk_text(text: str, size: int = 800, overlap: int = 150) -> list[str]:
    """Split text into overlapping chunks of about `size` characters.

    Chunks end on a space when possible so words are not cut in half.
    """
    if overlap >= size:
        raise ValueError("overlap must be smaller than size")
    text = " ".join(text.split())
    chunks: list[str] = []
    start = 0
    while start < len(text):
        end = min(start + size, len(text))
        if end < len(text):
            space = text.rfind(" ", start, end)
            if space > start + size // 2:
                end = space
        chunks.append(text[start:end].strip())
        if end >= len(text):
            break
        next_start = max(end - overlap, start + 1)
        # begin the next chunk at a word boundary, not in the middle of a word
        if text[next_start - 1] != " ":
            space = text.find(" ", next_start, end)
            if space != -1:
                next_start = space + 1
        start = next_start
    return [c for c in chunks if c]


def find_files(folder: Path) -> list[Path]:
    return sorted(p for p in folder.rglob("*") if p.is_file() and p.suffix.lower() in SUPPORTED)


def title_from_filename(path: Path) -> str:
    """'Homework_11-lookahead.pdf' -> 'Homework 11 lookahead'."""
    return re.sub(r"[_\-.]+", " ", path.stem).strip()


def build_chunks(paths: list[Path], root: Path, size: int, overlap: int) -> list[dict]:
    """Turn files into chunk records with stable ids and source metadata.

    Each chunk starts with the file's title, so a question like
    "explain homework 11" can match a file named Homework_11.pdf.
    """
    records = []
    for path in paths:
        source = str(path.relative_to(root)) if path.is_relative_to(root) else path.name
        title = title_from_filename(path)
        for page, text in read_file(path):
            for i, chunk in enumerate(chunk_text(text, size, overlap)):
                records.append(
                    {
                        "id": f"{source}:p{page}:c{i}",
                        "text": f"[{title}]\n{chunk}",
                        "metadata": {"source": source, "page": page},
                    }
                )
    return records


def ingest(folder: Path, collection, size: int = 800, overlap: int = 150) -> int:
    """Index every supported file under `folder`. Returns the number of chunks stored."""
    records = build_chunks(find_files(folder), folder, size, overlap)
    for start in range(0, len(records), 100):
        batch = records[start : start + 100]
        collection.upsert(
            ids=[r["id"] for r in batch],
            documents=[r["text"] for r in batch],
            metadatas=[r["metadata"] for r in batch],
        )
    return len(records)


def main() -> None:
    from app.config import load_settings
    from app.store import get_collection

    folder = Path(sys.argv[1] if len(sys.argv) > 1 else "data/notes")
    if not folder.is_dir():
        sys.exit(f"Folder not found: {folder}")
    settings = load_settings()
    count = ingest(folder, get_collection(settings), settings.chunk_size, settings.chunk_overlap)
    print(f"Indexed {count} chunks from {folder}")


if __name__ == "__main__":
    main()
