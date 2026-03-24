"""Configuration management for Slack OOO Bot."""

import os
import base64
import json
from dotenv import load_dotenv

load_dotenv()


class Config:
    """Application configuration."""

    # Slack
    SLACK_BOT_TOKEN = os.getenv('SLACK_BOT_TOKEN')
    SLACK_SIGNING_SECRET = os.getenv('SLACK_SIGNING_SECRET')

    # Google
    GOOGLE_CREDENTIALS_JSON = os.getenv('GOOGLE_CREDENTIALS_JSON')
    GOOGLE_SHEET_ID = os.getenv('GOOGLE_SHEET_ID')
    GOOGLE_CALENDAR_ID = os.getenv('GOOGLE_CALENDAR_ID')
    GOOGLE_DELEGATED_USER = os.getenv('GOOGLE_DELEGATED_USER')
    SLACK_TIMEOFF_CHANNEL = os.getenv('SLACK_TIMEOFF_CHANNEL')

    # Server
    PORT = int(os.getenv('PORT', '3000'))

    @classmethod
    def validate(cls):
        """Validate required configuration."""
        required = [
            ('SLACK_BOT_TOKEN', cls.SLACK_BOT_TOKEN),
            ('SLACK_SIGNING_SECRET', cls.SLACK_SIGNING_SECRET),
            ('GOOGLE_CREDENTIALS_JSON', cls.GOOGLE_CREDENTIALS_JSON),
            ('GOOGLE_SHEET_ID', cls.GOOGLE_SHEET_ID),
            ('GOOGLE_CALENDAR_ID', cls.GOOGLE_CALENDAR_ID),
            ('GOOGLE_DELEGATED_USER', cls.GOOGLE_DELEGATED_USER),
            ('SLACK_TIMEOFF_CHANNEL', cls.SLACK_TIMEOFF_CHANNEL),
        ]

        missing = [name for name, value in required if not value]
        if missing:
            raise ValueError(f"Missing required configuration: {', '.join(missing)}")

        return True

    @classmethod
    def get_google_credentials(cls):
        """Decode base64 service account JSON and return as dict."""
        decoded = base64.b64decode(cls.GOOGLE_CREDENTIALS_JSON)
        return json.loads(decoded)
