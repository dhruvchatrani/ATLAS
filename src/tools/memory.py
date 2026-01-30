from src.memory.ingestion import IngestionPipeline
from src.memory.retrieval import HybridRetrieval
from typing import Dict, Any

class MemoryTool:
    """
    Exposes GraphRAG capabilities to the ATLAS agent.
    """
    
    def __init__(self):
        self.ingestor = IngestionPipeline()
        self.retriever = HybridRetrieval()

    async def ingest_note(self, content: str, title: str = "Note"):
        """Ingests a text note into the graph and vector store."""
        await self.ingestor.process_document(content, metadata={"title": title})
        return f"Successfully indexed note: {title}"

    async def query_memory(self, query: str) -> str:
        """Queries the hybrid memory system for relevant context."""
        context = await self.retriever.retrieve(query)
        return context

    async def direct_cypher(self, cypher: str) -> str:
        """Executes a direct Cypher query (for advanced reasoning)."""
        results = self.retriever.graph_store.query(cypher)
        return str(results)

    def close(self):
        self.ingestor.close()
        self.retriever.close()
