from app.rag import answer, build_prompt


class FakeCollection:
    """Stands in for Chroma so tests need no model download or database."""

    def __init__(self, docs):
        self.docs = docs

    def count(self):
        return len(self.docs)

    def query(self, query_texts, n_results):
        hits = self.docs[:n_results]
        return {
            "documents": [[d for d, _ in hits]],
            "metadatas": [[m for _, m in hits]],
        }


class FakeLLM:
    def __init__(self):
        self.prompts = []

    def generate(self, prompt):
        self.prompts.append(prompt)
        return "A thread shares memory with its process [1]."


DOCS = [
    ("Threads share the address space of their process.", {"source": "os.md", "page": 1}),
    ("A context switch saves the state of the running process.", {"source": "os.md", "page": 2}),
]


def test_prompt_contains_numbered_sources_and_question():
    hits = [{"text": "Threads share memory.", "source": "os.md", "page": 3}]
    prompt = build_prompt("What do threads share?", hits)
    assert "[1] (os.md, page 3)" in prompt
    assert "Threads share memory." in prompt
    assert "Question: What do threads share?" in prompt


def test_answer_uses_retrieved_notes():
    llm = FakeLLM()
    result = answer("What is a thread?", FakeCollection(DOCS), llm, k=2)
    assert result["answer"].startswith("A thread")
    assert [s["page"] for s in result["sources"]] == [1, 2]
    assert "Threads share the address space" in llm.prompts[0]


def test_answer_with_no_notes_does_not_call_llm():
    llm = FakeLLM()
    result = answer("anything?", FakeCollection([]), llm)
    assert "No notes indexed" in result["answer"]
    assert llm.prompts == []


def test_empty_question():
    assert answer("   ", FakeCollection(DOCS), FakeLLM())["answer"] == "Please ask a question."
