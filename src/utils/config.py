import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    """
    Centralized configuration for ATLAS.
    """
    OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
    GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY")
    
    NEO4J_URI = os.getenv("NEO4J_URI", "bolt://localhost:7687")
    NEO4J_USER = os.getenv("NEO4J_USER", "neo4j")
    NEO4J_PASSWORD = os.getenv("NEO4J_PASSWORD", "password")
    
    QDRANT_URL = os.getenv("QDRANT_URL", "http://localhost:6333")
    
    PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    ATLAS_DIR = os.path.expanduser("~/.atlas")
    DOWNLOADS_DIR = os.path.expanduser("~/Downloads")

    @classmethod
    def validate(cls):
        """Validates that essential keys are present."""
        if not cls.GOOGLE_API_KEY:
            print("Warning: GOOGLE_API_KEY is missing. Atlas reasoning will be limited.")
            return False
        return True
