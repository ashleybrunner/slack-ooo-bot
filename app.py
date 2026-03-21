"""Slack OOO Bot — slash command with modal for submitting OOO requests."""

import logging
from datetime import datetime, timezone

from slack_bolt import App

from config import Config
from sheets_client import SheetsClient
from calendar_client import CalendarClient

Config.validate()

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = App(
    token=Config.SLACK_BOT_TOKEN,
    signing_secret=Config.SLACK_SIGNING_SECRET,
)

sheets = SheetsClient()
calendar = CalendarClient()


@app.command("/ooo")
def handle_ooo_command(ack, body, client):
    """Open a modal when user types /ooo."""
    ack()

    client.views_open(
        trigger_id=body["trigger_id"],
        view={
            "type": "modal",
            "callback_id": "ooo_submission",
            "title": {"type": "plain_text", "text": "Out of Office"},
            "submit": {"type": "plain_text", "text": "Submit"},
            "blocks": [
                {
                    "type": "input",
                    "block_id": "start_date_block",
                    "element": {
                        "type": "datepicker",
                        "action_id": "start_date",
                        "placeholder": {"type": "plain_text", "text": "Select start date"},
                    },
                    "label": {"type": "plain_text", "text": "Start Date"},
                },
                {
                    "type": "input",
                    "block_id": "end_date_block",
                    "element": {
                        "type": "datepicker",
                        "action_id": "end_date",
                        "placeholder": {"type": "plain_text", "text": "Select end date"},
                    },
                    "label": {"type": "plain_text", "text": "End Date"},
                },
                {
                    "type": "input",
                    "block_id": "reason_block",
                    "optional": True,
                    "element": {
                        "type": "plain_text_input",
                        "action_id": "reason",
                        "placeholder": {"type": "plain_text", "text": "Vacation, sick day, etc."},
                    },
                    "label": {"type": "plain_text", "text": "Reason"},
                },
            ],
        },
    )


@app.view("ooo_submission")
def handle_submission(ack, body, client, view):
    """Process the OOO modal submission."""
    values = view["state"]["values"]
    start_date = values["start_date_block"]["start_date"]["selected_date"]
    end_date = values["end_date_block"]["end_date"]["selected_date"]
    reason = values["reason_block"]["reason"].get("value") or ""
    user_id = body["user"]["id"]

    # Validate end date is not before start date
    if end_date < start_date:
        ack(
            response_action="errors",
            errors={"end_date_block": "End date must be on or after start date."},
        )
        return

    ack()

    # Get user's full name from Slack profile
    user_info = client.users_info(user=user_id)
    full_name = user_info["user"]["real_name"]

    submitted_at = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC")

    date_range = start_date if start_date == end_date else f"{start_date} to {end_date}"
    sheet_ok = False
    calendar_ok = False

    try:
        sheets.append_ooo(full_name, start_date, end_date, reason, submitted_at)
        sheet_ok = True
        logger.info(f"Sheet updated for {full_name} ({date_range})")
    except Exception as e:
        logger.error(f"SHEET ERROR for {full_name}: {e}", exc_info=True)

    try:
        calendar.create_ooo_event(full_name, start_date, end_date)
        calendar_ok = True
        logger.info(f"Calendar event created for {full_name} ({date_range})")
    except Exception as e:
        logger.error(f"CALENDAR ERROR for {full_name}: {e}", exc_info=True)

    if sheet_ok and calendar_ok:
        client.chat_postMessage(
            channel=user_id,
            text=f"Your OOO ({date_range}) has been logged and added to the calendar.",
        )
    elif sheet_ok:
        client.chat_postMessage(
            channel=user_id,
            text=f"Your OOO ({date_range}) has been logged, but there was an issue adding it to the calendar. Please notify an admin.",
        )
    else:
        client.chat_postMessage(
            channel=user_id,
            text="Something went wrong submitting your OOO. Please try again or contact an admin.",
        )


if __name__ == "__main__":
    logger.info(f"Starting Slack OOO Bot on port {Config.PORT}")
    app.start(port=Config.PORT)
