"""Google Calendar API client for OOO events."""

from datetime import datetime, timedelta
from google.oauth2.service_account import Credentials
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError
from config import Config

SCOPES = ['https://www.googleapis.com/auth/calendar']


class CalendarClient:
    """Client for creating OOO events on Google Calendar."""

    def __init__(self):
        creds_info = Config.get_google_credentials()
        creds = Credentials.from_service_account_info(creds_info, scopes=SCOPES)
        delegated_creds = creds.with_subject(Config.GOOGLE_DELEGATED_USER)
        self.service = build('calendar', 'v3', credentials=delegated_creds)
        self.calendar_id = Config.GOOGLE_CALENDAR_ID

    def create_ooo_event(self, full_name, start_date, end_date):
        """
        Create an all-day OOO event on the shared calendar.

        Args:
            full_name: Employee full name
            start_date: Start date string (YYYY-MM-DD)
            end_date: End date string (YYYY-MM-DD)

        Returns:
            Created event object
        """
        # Google Calendar all-day events use exclusive end dates,
        # so add one day to include the end date itself
        end_dt = datetime.strptime(end_date, '%Y-%m-%d') + timedelta(days=1)
        exclusive_end = end_dt.strftime('%Y-%m-%d')

        event = {
            'summary': f'{full_name} OOO',
            'start': {'date': start_date},
            'end': {'date': exclusive_end},
            'transparency': 'transparent',
        }

        try:
            created = self.service.events().insert(
                calendarId=self.calendar_id,
                body=event,
            ).execute()

            print(f'Created calendar event: {created.get("htmlLink")}')
            return created

        except HttpError as error:
            print(f'Error creating calendar event: {error}')
            raise
