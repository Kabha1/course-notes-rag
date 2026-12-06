from pathlib import Path

import pytest

from app.ingest import build_chunks, chunk_text, find_files


def test_short_text_is_one_chunk():
    assert chunk_text("hello world", size=100, overlap=10) == ["hello world"]


def test_empty_text_gives_no_chunks():
    assert chunk_text("   \n  ", size=100, overlap=10) == []


def test_long_text_is_split_with_overlap():
    text = " ".join(f"word{i}" for i in range(300))
    chunks = chunk_text(text, size=200, overlap=50)
    assert len(chunks) > 1
    assert all(len(c) <= 200 for c in chunks)
    # consecutive chunks share some text (the overlap)
    assert chunks[0][-20:].split()[-1] in chunks[1]


def test_chunks_do_not_cut_words():
    text = " ".join(["abcdefghij"] * 100)
    for c in chunk_text(text, size=95, overlap=20):
        assert all(w == "abcdefghij" for w in c.split())


def test_overlap_must_be_smaller_than_size():
    with pytest.raises(ValueError):
        chunk_text("abc", size=10, overlap=10)


def test_build_chunks_has_ids_and_sources(tmp_path: Path):
    (tmp_path / "a.md").write_text("Processes have their own address space. " * 40)
    (tmp_path / "skip.jpg").write_bytes(b"not a note")
    files = find_files(tmp_path)
    assert [f.name for f in files] == ["a.md"]

    records = build_chunks(files, tmp_path, size=300, overlap=50)
    assert len(records) > 1
    assert records[0]["id"] == "a.md:p1:c0"
    assert records[0]["metadata"] == {"source": "a.md", "page": 1}
    assert len({r["id"] for r in records}) == len(records)


def test_chunks_start_with_the_file_title(tmp_path: Path):
    (tmp_path / "Homework_11-lookahead.md").write_text("Lookahead means peeking at the next token.")
    records = build_chunks(find_files(tmp_path), tmp_path, size=300, overlap=50)
    assert records[0]["text"].startswith("[Homework 11 lookahead]\n")
    assert records[0]["metadata"]["source"] == "Homework_11-lookahead.md"
