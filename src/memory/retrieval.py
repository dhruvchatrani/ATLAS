import os
from typing import List, Dict, Any
from qdrant_client import AsyncQdrantClient
from src.memory.graph_store import GraphStore
from src.utils.config import Config
from langchain_openai import OpenAIEmbeddings
from langchain_google_genai import GoogleGenerativeAIEmbeddings

class HybridRetrieval:
    """
    Implements a multi-stage retrieval algorithm: Vector + Graph.
    """
    
    def __init__(self):
        self.graph_store = GraphStore()
        self.qdrant_client = AsyncQdrantClient(Config.QDRANT_URL, check_compatibility=False)
        if Config.OPENAI_API_KEY:
            self.embeddings = OpenAIEmbeddings(model="text-embedding-3-small", api_key=Config.OPENAI_API_KEY)
        else:
            self.embeddings = GoogleGenerativeAIEmbeddings(model="models/text-embedding-004", google_api_key=Config.GOOGLE_API_KEY)

    async def retrieve(self, query: str, k: int = 5) -> str:
        """
        Performs hybrid retrieval: Vector Search + Graph Traversal.
        """
        try:
            exists = await self.qdrant_client.collection_exists(collection_name="atlas_chunks")
            if not exists:
                return "### RELEVANT KNOWLEDGE (GRAPH-STRUCTURED):\nNo graph data found.\n\n### RELEVANT NARRATIVE (VECTOR-SEARCHED):\nNo vector data found."
        except Exception:
            return "### RELEVANT KNOWLEDGE (GRAPH-STRUCTURED):\nNo graph data found.\n\n### RELEVANT NARRATIVE (VECTOR-SEARCHED):\nNo vector data found."

        query_vector = self.embeddings.embed_query(query)
        vector_results = await self.qdrant_client.query_points(
            collection_name="atlas_chunks",
            query=query_vector,
            limit=k
        )
        
        points = vector_results.points if hasattr(vector_results, "points") else vector_results
        narrative_context = "\n---\n".join([r.payload["content"] for r in points])
        
        entities = [word.strip("?.,!") for word in query.split() if word[0].isupper()]
        
        graph_triples = []
        for entity in entities:
            cypher = (
                "MATCH (n {name: $name})-[r1]-(m)-[r2]-(o) "
                "RETURN n.name, type(r1), m.name, type(r2), o.name "
                "LIMIT 10"
            )
            results = self.graph_store.query(cypher, {"name": entity})
            for res in results:
                triple = f"({res['n.name']})-[{res['type(r1)']}]->({res['m.name']})-[{res['type(r2)']}]->({res['o.name']})"
                graph_triples.append(triple)
        
        structural_context = "\n".join(list(set(graph_triples))) # Unique triples
        
        fused_context = (
            "### RELEVANT KNOWLEDGE (GRAPH-STRUCTURED):\n"
            f"{structural_context}\n\n"
            "### RELEVANT NARRATIVE (VECTOR-SEARCHED):\n"
            f"{narrative_context}"
        )
        
        return fused_context

    def close(self):
        self.graph_store.close()
