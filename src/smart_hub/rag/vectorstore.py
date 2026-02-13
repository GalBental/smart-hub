import chromadb
from sentence_transformers import SentenceTransformer
from typing import List, Dict, Optional

from smart_hub.config.settings import (
    CHROMA_PERSIST_DIR,
    CHROMA_COLLECTION_NAME,
    EMBEDDING_MODEL,
    RAG_TOP_K,
)


class VectorStore:
    """Singleton ChromaDB wrapper with multilingual embeddings."""

    _instance = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._initialized = False
        return cls._instance

    def _ensure_init(self):
        if not self._initialized:
            self._embedder = SentenceTransformer(EMBEDDING_MODEL)
            self._client = chromadb.PersistentClient(path=CHROMA_PERSIST_DIR)
            self._collection = self._client.get_or_create_collection(
                name=CHROMA_COLLECTION_NAME,
                metadata={"hnsw:space": "cosine"},
            )
            self._initialized = True

    def add_documents(self, chunks: List[Dict]):
        """Add document chunks. Each chunk: {id, text, metadata}."""
        self._ensure_init()
        if not chunks:
            return

        ids = [c["id"] for c in chunks]
        texts = [c["text"] for c in chunks]
        metadatas = [c["metadata"] for c in chunks]
        embeddings = self._embedder.encode(texts).tolist()

        self._collection.upsert(
            ids=ids,
            documents=texts,
            metadatas=metadatas,
            embeddings=embeddings,
        )

    def search(self, query: str, top_k: Optional[int] = None) -> List[Dict]:
        """Semantic search. Returns list of {text, metadata, score}."""
        self._ensure_init()
        k = top_k or RAG_TOP_K
        query_embedding = self._embedder.encode([query]).tolist()

        results = self._collection.query(
            query_embeddings=query_embedding,
            n_results=k,
            include=["documents", "metadatas", "distances"],
        )

        hits = []
        if results["ids"] and results["ids"][0]:
            for i in range(len(results["ids"][0])):
                hits.append({
                    "text": results["documents"][0][i],
                    "metadata": results["metadatas"][0][i],
                    "score": 1 - results["distances"][0][i],
                })
        return hits

    def count(self) -> int:
        self._ensure_init()
        return self._collection.count()

    def list_sources(self) -> List[str]:
        """List unique source document names."""
        self._ensure_init()
        all_meta = self._collection.get(include=["metadatas"])
        sources = set()
        for m in all_meta["metadatas"]:
            if "source" in m:
                sources.add(m["source"])
        return sorted(sources)
