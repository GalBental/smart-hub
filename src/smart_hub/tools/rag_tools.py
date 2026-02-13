from crewai.tools import BaseTool
from typing import Type
from pydantic import BaseModel, Field

from smart_hub.rag.vectorstore import VectorStore


class SemanticSearchInput(BaseModel):
    query: str = Field(..., description="The search query to find relevant kibbutz documents.")
    top_k: int = Field(5, description="Number of results to return (default 5).")


class SemanticSearchTool(BaseTool):
    name: str = "semantic_search"
    description: str = (
        "Search the kibbutz community knowledge base using semantic similarity. "
        "Returns the most relevant document passages with their source file names. "
        "Use this to find information from official kibbutz documents."
    )
    args_schema: Type[BaseModel] = SemanticSearchInput

    def _run(self, query: str, top_k: int = 5) -> str:
        store = VectorStore()
        results = store.search(query, top_k=top_k)

        if not results:
            return "No relevant documents found in the knowledge base."

        lines = []
        for i, r in enumerate(results, 1):
            source = r["metadata"].get("source", "unknown")
            score = r["score"]
            lines.append(
                f"[Result {i}] (score: {score:.3f}, source: {source})\n"
                f"{r['text']}\n"
            )
        return "\n---\n".join(lines)


class ListDocumentsInput(BaseModel):
    pass


class ListDocumentsTool(BaseTool):
    name: str = "list_documents"
    description: str = "List all documents currently indexed in the kibbutz knowledge base."
    args_schema: Type[BaseModel] = ListDocumentsInput

    def _run(self) -> str:
        store = VectorStore()
        sources = store.list_sources()
        if not sources:
            return "No documents in the knowledge base."
        return f"Indexed documents ({len(sources)}):\n" + "\n".join(
            f"- {s}" for s in sources
        )
