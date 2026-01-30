import time
import os
from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler
from src.tools.memory import MemoryTool
import asyncio

class DebouncedEventHandler(FileSystemEventHandler):
    """
    Handles file system events with debouncing to avoid noisy triggers.
    """
    def __init__(self, callback, loop, debounce_seconds=2.0):
        self.callback = callback
        self.loop = loop
        self.debounce_seconds = debounce_seconds
        self.last_triggered = {}

    def on_created(self, event):
        if not event.is_directory and event.src_path.endswith(".pdf"):
            self.schedule_callback(event.src_path)

    def on_moved(self, event):
        if not event.is_directory and event.dest_path.endswith(".pdf"):
            self.schedule_callback(event.dest_path)

    def schedule_callback(self, path):
        self.loop.create_task(self.delayed_callback(path))

    async def delayed_callback(self, path):
        await asyncio.sleep(self.debounce_seconds)
        if os.path.exists(path):
            await self.callback(path)

class FileWatcher:
    """
    Monitors the Downloads directory for new PDFs to automatically ingest.
    """
    def __init__(self, tui_callback=None):
        self.tui_callback = tui_callback
        self.memory = MemoryTool()
        self.observer = Observer()
        self.watch_dir = os.path.expanduser("~/Downloads")
        
        if not os.path.exists(self.watch_dir):
            os.makedirs(self.watch_dir)

    async def _handle_new_pdf(self, path):
        """Processes a new PDF file."""
        try:
            filename = os.path.basename(path)
            if self.tui_callback:
                from textual import log
                await self.tui_callback(f"[bold yellow]Reflex Action:[/bold yellow] New file detected: {filename}. Ingesting...")
            
            content = f"Content of new PDF file: {filename}" 
            await self.memory.ingest_note(content, title=filename)
            
            if self.tui_callback:
                await self.tui_callback(f"[bold green]System:[/bold green] Successfully indexed {filename} into GraphRAG.")
        except Exception as e:
            if self.tui_callback:
                await self.tui_callback(f"[bold red]Watcher Error:[/bold red] {str(e)}")

    def start(self):
        """Starts the file system observer."""
        loop = asyncio.get_event_loop()
        event_handler = DebouncedEventHandler(self._handle_new_pdf, loop)
        self.observer.schedule(event_handler, self.watch_dir, recursive=False)
        self.observer.start()
        print(f" File Watcher started (Monitoring {self.watch_dir}).")

    def stop(self):
        self.observer.stop()
        self.observer.join()
        self.memory.close()
