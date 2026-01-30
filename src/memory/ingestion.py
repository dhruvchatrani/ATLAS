import os
from typing import List, Dict, Any
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_experimental.graph_transformers import LLMGraphTransformer
from langchain_google_genai import ChatGoogleGenerativeAI, GoogleGenerativeAIEmbeddings
from src.memory.graph_store import GraphStore
from qdrant_client import AsyncQdrantClient
from qdrant_client.models import Distance, VectorParams, PointStruct
from langchain_openai import OpenAIEmbeddings
import uuid
import asyncio

from src.utils.config import Config

class IngestionPipeline:
    """
    Converts unstructured documents into structured Graph and Vector data.
    """
    
    def __init__(self):
        Config.validate()
        self.graph_store = GraphStore()
        self.qdrant_client = AsyncQdrantClient(Config.QDRANT_URL, check_compatibility=False)
        
        self._embeddings = None
        self._transformer = None
        self._llm = None
        
    async def _ensure_collection(self):
        """Ensures the collection exists without wiping data."""
        vector_size = 1536 if Config.OPENAI_API_KEY else 768
        
        should_create = False
        try:
            exists = await self.qdrant_client.collection_exists(collection_name="atlas_chunks")
            if not exists:
                should_create = True
        except Exception:
            should_create = True

        if should_create:
            try:
                await self.qdrant_client.create_collection(
                    collection_name="atlas_chunks",
                    vectors_config=VectorParams(size=vector_size, distance=Distance.COSINE),
                )
            except Exception as e:
                print(f"Warning: Could not create Qdrant collection: {e}")

    @property
    def embeddings(self):
        if self._embeddings is None:
            if Config.OPENAI_API_KEY:
                self._embeddings = OpenAIEmbeddings(model="text-embedding-3-small", api_key=Config.OPENAI_API_KEY)
                self._vector_size = 1536
            else:
                self._embeddings = GoogleGenerativeAIEmbeddings(model="models/text-embedding-004", google_api_key=Config.GOOGLE_API_KEY)
                self._vector_size = 768
        return self._embeddings

    @property
    def transformer(self):
        if self._transformer is None:
            self._llm = ChatGoogleGenerativeAI(model="gemini-2.5-flash-preview-09-2025", google_api_key=Config.GOOGLE_API_KEY)
            self._transformer = LLMGraphTransformer(
                llm=self._llm,
                allowed_nodes=["Person", "Project", "File", "Event", "Organization", "Concept"],
                allowed_relationships=["WORKED_ON", "MET_WITH", "RELATED_TO", "AUTHORED", "LOCATED_AT", "DEPENDS_ON", "DISCUSSED"]
            )
        return self._transformer

    async def process_document(self, text: str, metadata: Dict[str, Any] = None):
        """
        Processes a document: Chunking -> Graph Extraction -> Dual Write.
        """
        await self._ensure_collection()
        
        splitter = RecursiveCharacterTextSplitter(chunk_size=512, chunk_overlap=50)
        chunks = splitter.create_documents([text], metadatas=[metadata] if metadata else None)
        
        graph_documents = self.transformer.convert_to_graph_documents(chunks)
        
        for g_doc in graph_documents:
            for node in g_doc.nodes:
                self.graph_store.upsert_node(node.type, {"name": node.id, **node.properties})
            for rel in g_doc.relationships:
                self.graph_store.connect_nodes(
                    rel.source.type, "name", rel.source.id,
                    rel.type,
                    rel.target.type, "name", rel.target.id
                )
        
        texts = [c.page_content for c in chunks]
        metadatas = [c.metadata for c in chunks]
        
        embedded_texts = self.embeddings.embed_documents(texts)
        
        points = []
        for i, (vector, content, meta) in enumerate(zip(embedded_texts, texts, metadatas)):
            point_id = str(uuid.uuid4())
            points.append(PointStruct(
                id=point_id,
                vector=vector,
                payload={"content": content, "metadata": meta}
            ))
            
        await self.qdrant_client.upsert(
            collection_name="atlas_chunks",
            points=points
        )
        
        print(f" Document processed: {len(chunks)} chunks, {len(graph_documents)} graph nodes/edges.")

    def close(self):
        self.graph_store.close()
