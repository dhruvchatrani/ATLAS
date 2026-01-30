import os
import json
import asyncio
from typing import List, Dict, Any, Optional
from aiogoogle import Aiogoogle
from google_auth_oauthlib.flow import InstalledAppFlow
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials

class CalendarTool:
    """
    The Temporal Spoke: Interfaces with the Google Calendar API asynchronously.
    """
    
    SCOPES = ['https://www.googleapis.com/auth/calendar']
    TOKEN_DIR = os.path.expanduser("~/.atlas")
    TOKEN_PATH = os.path.join(TOKEN_DIR, "calendar_token.json")
    
    
    
    def __init__(self, client_secrets_path: str = "credentials.json"):
        from src.utils.config import Config
        
        if not os.path.isabs(client_secrets_path):
            self.client_secrets_path = os.path.join(Config.PROJECT_ROOT, client_secrets_path)
        else:
            self.client_secrets_path = client_secrets_path

        self.creds: Optional[Credentials] = None
        
        if not os.path.exists(self.TOKEN_DIR):
            os.makedirs(self.TOKEN_DIR, mode=0o700)

    async def authenticate(self):
        """
        Handles OAuth2 authentication and token refresh.
        """
        if os.path.exists(self.TOKEN_PATH):
            self.creds = Credentials.from_authorized_user_file(self.TOKEN_PATH, self.SCOPES)
            
        if not self.creds or not self.creds.valid:
            if self.creds and self.creds.expired and self.creds.refresh_token:
                self.creds.refresh(Request())
            else:
                if not os.path.exists(self.client_secrets_path):
                    raise FileNotFoundError(
                        f"CRITICAL: '{self.client_secrets_path}' not found. "
                        "Please download your OAuth2 credentials from Google Cloud Console "
                        "and place them in the project root."
                    )
                flow = InstalledAppFlow.from_client_secrets_file(self.client_secrets_path, self.SCOPES)
                self.creds = flow.run_local_server(port=8080)
            
            with open(self.TOKEN_PATH, 'w') as token:
                token.write(self.creds.to_json())

    async def get_events(self, time_min: str, time_max: str) -> List[Dict[str, Any]]:
        """
        Retrieves calendar events within a time range.
        """
        if self.creds and self.creds.valid:
            user_creds_dict = {
                "access_token": self.creds.token,
                "refresh_token": self.creds.refresh_token,
                "token_uri": self.creds.token_uri,
                "client_id": self.creds.client_id,
                "client_secret": self.creds.client_secret,
                "scopes": self.creds.scopes
            }
            client_creds_dict = {
                "client_id": self.creds.client_id,
                "client_secret": self.creds.client_secret,
                "scopes": self.creds.scopes,
                "token_uri": self.creds.token_uri
            }
        else:
            user_creds_dict = None
            client_creds_dict = None

        async with Aiogoogle(user_creds=user_creds_dict, client_creds=client_creds_dict) as aiogoogle:
            calendar_v3 = await aiogoogle.discover("calendar", "v3")
            events_result = await aiogoogle.as_user(
                calendar_v3.events.list(
                    calendarId='primary',
                    timeMin=time_min,
                    timeMax=time_max,
                    singleEvents=True,
                    orderBy='startTime'
                )
            )
            return events_result.get('items', [])

    async def add_event(self, summary: str, start_time: str, end_time: str, description: str = "") -> Dict[str, Any]:
        """
        Adds a new event to the calendar.
        """
        event = {
            'summary': summary,
            'description': description,
            'start': {'dateTime': start_time},
            'end': {'dateTime': end_time},
        }
        
        if self.creds and self.creds.valid:
            user_creds_dict = {
                "access_token": self.creds.token,
                "refresh_token": self.creds.refresh_token,
                "token_uri": self.creds.token_uri,
                "client_id": self.creds.client_id,
                "client_secret": self.creds.client_secret,
                "scopes": self.creds.scopes
            }
            client_creds_dict = {
                "client_id": self.creds.client_id,
                "client_secret": self.creds.client_secret,
                "scopes": self.creds.scopes,
                "token_uri": self.creds.token_uri
            }
        else:
            user_creds_dict = None
            client_creds_dict = None

        async with Aiogoogle(user_creds=user_creds_dict, client_creds=client_creds_dict) as aiogoogle:
            calendar_v3 = await aiogoogle.discover("calendar", "v3")
            return await aiogoogle.as_user(
                calendar_v3.events.insert(calendarId='primary', body=event)
            )

    async def find_conflicts(self, start_time: str, end_time: str) -> List[Dict[str, Any]]:
        """
        Checks for conflicting events in a given time range.
        """
        events = await self.get_events(start_time, end_time)
        return events
