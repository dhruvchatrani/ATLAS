import asyncio
import os
import uvicorn
from dotenv import load_dotenv
from src.interface.api import app
from src.automation.scheduler import CronAgent
from src.automation.watcher import FileWatcher
from src.utils.config import Config

load_dotenv()

class AtlasAppManager:
    """Manages the backend lifecycle: API + Background Workers."""
    
    def __init__(self):
        self.scheduler = None
        self.watcher = None

    async def run(self):
        """Starts background services and the FastAPI server."""
        Config.validate()
        
        self.scheduler = CronAgent()
        self.scheduler.start()
        
        self.watcher = FileWatcher()
        self.watcher.start()
        
        config = uvicorn.Config(app, host="0.0.0.0", port=8000, log_level="info")
        server = uvicorn.Server(config)
        
        try:
            await server.serve()
        finally:
            self.scheduler.shutdown()
            self.watcher.stop()

if __name__ == "__main__":
    manager = AtlasAppManager()
    asyncio.run(manager.run())
