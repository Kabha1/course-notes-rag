"""Web UI: upload notes, ask questions, see the answer and its sources.

Run:  streamlit run streamlit_app.py
"""

from pathlib import Path

import streamlit as st

from app.config import load_settings
from app.ingest import SUPPORTED, ingest
from app.llm import get_llm
from app.rag import answer
from app.store import get_collection

UPLOAD_DIR = Path("data/uploads")

st.set_page_config(page_title="Course Notes RAG", page_icon="📚")
settings = load_settings()


@st.cache_resource
def collection():
    return get_collection(settings)


@st.cache_resource
def llm():
    return get_llm(settings)


st.title("Course Notes RAG")
st.caption("Ask questions about your own lecture notes. Answers come only from your files.")

with st.sidebar:
    st.header("Your notes")
    st.metric("Chunks indexed", collection().count())
    files = st.file_uploader(
        "Upload PDF, Markdown or text files",
        type=[s.lstrip(".") for s in SUPPORTED],
        accept_multiple_files=True,
    )
    if files and st.button("Index files"):
        UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
        for f in files:
            (UPLOAD_DIR / Path(f.name).name).write_bytes(f.getbuffer())
        n = ingest(UPLOAD_DIR, collection(), settings.chunk_size, settings.chunk_overlap)
        st.success(f"Indexed {n} chunks")
        st.rerun()

question = st.text_input(
    "Your question", placeholder="What is the difference between a process and a thread?"
)
if st.button("Ask", type="primary") and question:
    with st.spinner("Searching your notes..."):
        result = answer(question, collection(), llm(), settings.top_k)
    st.markdown(result["answer"])
    if result["sources"]:
        with st.expander("Sources"):
            for i, s in enumerate(result["sources"], 1):
                st.markdown(f"**[{i}] {s['source']}, page {s['page']}**")
                st.write(s["text"])
