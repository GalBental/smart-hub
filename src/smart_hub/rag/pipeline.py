from smart_hub.rag.gdrive import download_drive_files
from smart_hub.rag.chunker import chunk_documents
from smart_hub.rag.vectorstore import VectorStore


def ingest_from_drive():
    """Full pipeline: download from Google Drive -> chunk -> embed -> store in ChromaDB."""
    print("[RAG] Downloading files from Google Drive...")
    paths = download_drive_files()
    print(f"[RAG] Downloaded {len(paths)} files.")

    print("[RAG] Chunking documents...")
    chunks = chunk_documents()
    print(f"[RAG] Created {len(chunks)} chunks.")

    print("[RAG] Embedding and storing in ChromaDB...")
    store = VectorStore()
    store.add_documents(chunks)
    print(f"[RAG] Vector store now has {store.count()} chunks total.")
    return len(chunks)


def ingest_from_local(directory: str = None):
    """Ingest from local directory (skip Google Drive download)."""
    print("[RAG] Chunking local documents...")
    chunks = chunk_documents(directory)
    print(f"[RAG] Created {len(chunks)} chunks.")

    store = VectorStore()
    store.add_documents(chunks)
    print(f"[RAG] Vector store now has {store.count()} chunks total.")
    return len(chunks)
