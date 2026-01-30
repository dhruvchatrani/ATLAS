import asyncio
from apscheduler.schedulers.asyncio import AsyncIOScheduler
from apscheduler.triggers.cron import CronTrigger
from src.tools.calendar import CalendarTool
from src.tools.memory import MemoryTool
from datetime import datetime, timedelta

class CronAgent:
    """
    Handles proactive automation and routine tasks for the ATLAS agent.
    """
    
    def __init__(self, tui_callback=None):
        self.scheduler = AsyncIOScheduler()
        self.tui_callback = tui_callback
        self.calendar = CalendarTool()
        self.memory = MemoryTool()

    def start(self):
        """Starts the scheduler."""
        self.scheduler.add_job(
            self.daily_briefing,
            CronTrigger(hour=8, minute=0),
            id="daily_briefing"
        )
        self.scheduler.start()
        print(" Cron Agent started (Daily Briefing scheduled for 08:00).")

    async def daily_briefing(self):
        """
        Gathers calendar data and project context to generate a daily briefing.
        """
        now = datetime.now()
        start_of_day = now.replace(hour=0, minute=0, second=0, microsecond=0).isoformat() + "Z"
        end_of_day = (now + timedelta(days=1)).replace(hour=0, minute=0, second=0, microsecond=0).isoformat() + "Z"
        
        try:
            await self.calendar.authenticate()
            events = await self.calendar.get_events(start_of_day, end_of_day)
        except Exception as e:
            events = []
            print(f"Error fetching calendar for briefing: {e}")

        context_items = []
        for event in events:
            summary = event.get('summary', '')
            context = await self.memory.query_memory(f"Project context for {summary}")
            context_items.append(f"Event: {summary}\nContext: {context[:200]}...")

        agenda_str = "\n".join([f"- {e.get('summary')} ({e.get('start', {}).get('dateTime')})" for e in events])
        if not agenda_str:
            agenda_str = "No events scheduled for today."
            
        briefing = (
            f"[bold cyan]Good Morning! Here is your Daily Briefing for {now.strftime('%Y-%m-%d')}:[/bold cyan]\n\n"
            f"[bold]Today's Agenda:[/bold]\n{agenda_str}\n\n"
            f"[bold]Relevant Context Aliases:[/bold]\n" + "\n".join(context_items)
        )
        
        if self.tui_callback:
            await self.tui_callback(briefing)

    def shutdown(self):
        self.scheduler.shutdown()
        self.memory.close()
