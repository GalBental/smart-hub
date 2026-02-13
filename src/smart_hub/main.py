#!/usr/bin/env python
import sys
import warnings

warnings.filterwarnings("ignore", category=SyntaxWarning, module="pysbd")


def run():
    """Start the Flask webhook server for WhatsApp integration."""
    from smart_hub.config.settings import FLASK_HOST, FLASK_PORT, FLASK_DEBUG
    from smart_hub.app import app

    print("\n=== Kibbutz Mashabi Sade - Smart Community Hub ===")
    print(f"Starting webhook server on {FLASK_HOST}:{FLASK_PORT}")
    print("WhatsApp webhook URL: /webhook")
    print("Health check: /health")
    print("Manual ingest: POST /ingest\n")

    app.run(host=FLASK_HOST, port=FLASK_PORT, debug=FLASK_DEBUG)


def ingest():
    """Run the RAG ingestion pipeline from Google Drive."""
    from smart_hub.rag.pipeline import ingest_from_drive

    print("\n=== Running Document Ingestion from Google Drive ===")
    count = ingest_from_drive()
    print(f"Done! Ingested {count} chunks.")


def ingest_local():
    """Ingest documents from local data/raw/ directory."""
    from smart_hub.rag.pipeline import ingest_from_local

    directory = sys.argv[1] if len(sys.argv) > 1 else None
    print("\n=== Running Local Document Ingestion ===")
    count = ingest_from_local(directory)
    print(f"Done! Ingested {count} chunks.")


def test_query():
    """Test a query against the RAG pipeline (CLI mode for debugging)."""
    from smart_hub.rag.vectorstore import VectorStore

    query = " ".join(sys.argv[1:]) if len(sys.argv) > 1 else input("Query: ")
    store = VectorStore()
    print(f"\nSearching for: {query}")
    print(f"Total chunks in store: {store.count()}\n")

    results = store.search(query)
    if not results:
        print("No results found.")
        return

    for i, r in enumerate(results, 1):
        print(f"--- Result {i} (score: {r['score']:.3f}, source: {r['metadata'].get('source')}) ---")
        print(r["text"])
        print()
