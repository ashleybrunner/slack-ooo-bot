"""Google Sheets API client for OOO tracking."""

from google.oauth2.service_account import Credentials
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError
from config import Config

SCOPES = ['https://www.googleapis.com/auth/spreadsheets']


class SheetsClient:
    """Client for appending OOO entries to Google Sheets."""

    def __init__(self):
        creds_info = Config.get_google_credentials()
        creds = Credentials.from_service_account_info(creds_info, scopes=SCOPES)
        self.service = build('sheets', 'v4', credentials=creds)
        self.spreadsheet_id = Config.GOOGLE_SHEET_ID

    def append_ooo(self, name, start_date, end_date, reason, submitted_at):
        """
        Append an OOO entry as a new row in the sheet.

        Args:
            name: Employee full name
            start_date: OOO start date (YYYY-MM-DD)
            end_date: OOO end date (YYYY-MM-DD)
            reason: Reason for OOO
            submitted_at: Timestamp of submission
        """
        row = [[name, start_date, end_date, reason, submitted_at]]

        try:
            result = self.service.spreadsheets().values().append(
                spreadsheetId=self.spreadsheet_id,
                range='Sheet1!A:E',
                valueInputOption='USER_ENTERED',
                insertDataOption='INSERT_ROWS',
                body={'values': row},
            ).execute()

            updated = result.get('updates', {}).get('updatedRows', 0)
            print(f'Appended {updated} row for {name}')
            return result

        except HttpError as error:
            print(f'Error appending to sheet: {error}')
            raise
