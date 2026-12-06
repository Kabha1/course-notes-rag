"""Retrieve the most relevant chunks, then ask the LLM to answer from them."""

PROMPT = """You are a study assistant. Answer the question using ONLY the course notes below.
If the answer is not in the notes, say "I couldn't find that in your notes."
Cite the notes you used like [1] or [2].

Course notes:
{context}

Question: {question}
"""


def retrieve(collection, question: str, k: int = 4) -> list[dict]:
    """Return the k chunks closest in meaning to the question."""
    if collection.count() == 0:
        return []
    res = collection.query(query_texts=[question], n_results=min(k, collection.count()))
    docs = res["documents"][0]
    metas = res["metadatas"][0]
    return [
        {"text": d, "source": m.get("source", "?"), "page": m.get("page", 1)}
        for d, m in zip(docs, metas, strict=True)
    ]


def build_prompt(question: str, hits: list[dict]) -> str:
    context = "\n\n".join(
        f"[{i}] ({h['source']}, page {h['page']})\n{h['text']}" for i, h in enumerate(hits, 1)
    )
    return PROMPT.format(context=context, question=question)


def answer(question: str, collection, llm, k: int = 4) -> dict:
    question = question.strip()
    if not question:
        return {"answer": "Please ask a question.", "sources": []}
    hits = retrieve(collection, question, k)
    if not hits:
        return {"answer": "No notes indexed yet. Add files to data/notes and run ingest.", "sources": []}
    return {"answer": llm.generate(build_prompt(question, hits)), "sources": hits}
