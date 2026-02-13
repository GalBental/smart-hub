import os
from typing import List, Dict
from langchain_text_splitters import RecursiveCharacterTextSplitter

from smart_hub.config.settings import CHUNK_SIZE, CHUNK_OVERLAP, RAW_DOCS_DIR


def _load_text_from_file(filepath: str) -> str:
    """Load text content from PDF, DOCX, or text files."""
    ext = os.path.splitext(filepath)[1].lower()

    if ext == ".pdf":
        from pypdf import PdfReader
        reader = PdfReader(filepath)
        return "\n".join(page.extract_text() or "" for page in reader.pages)

    elif ext == ".docx":
        from docx import Document
        doc = Document(filepath)
        return "\n".join(p.text for p in doc.paragraphs)

    elif ext in (".txt", ".md"):
        with open(filepath, "r", encoding="utf-8") as f:
            return f.read()

    else:
        with open(filepath, "r", encoding="utf-8", errors="ignore") as f:
            return f.read()


def chunk_documents(directory: str = None) -> List[Dict]:
    """Load all docs from directory, chunk them, return list of {id, text, metadata}."""
    directory = directory or RAW_DOCS_DIR
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=CHUNK_SIZE,
        chunk_overlap=CHUNK_OVERLAP,
        separators=["\n\n", "\n", ". ", " ", ""],
    )

    chunks = []
    if not os.path.isdir(directory):
        print(f"[Chunker] Directory not found: {directory}")
        return chunks

    for filename in os.listdir(directory):
        filepath = os.path.join(directory, filename)
        if not os.path.isfile(filepath) or filename.startswith("."):
            continue

        try:
            text = _load_text_from_file(filepath)
        except Exception as e:
            print(f"[Chunker] Failed to load {filename}: {e}")
            continue

        if not text.strip():
            continue

        doc_chunks = splitter.split_text(text)
        for i, chunk_text in enumerate(doc_chunks):
            chunks.append({
                "id": f"{filename}_chunk_{i}",
                "text": chunk_text,
                "metadata": {
                    "source": filename,
                    "chunk_index": i,
                    "total_chunks": len(doc_chunks),
                },
            })

    return chunks
