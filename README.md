# Slack OOO Bot

## Goal

Slack app that lets B Consulting team members submit Out-of-Office requests via `/ooo` slash command. Automatically logs to Google Sheets and creates all-day events on the shared OOO Google Calendar.

## Architecture

```
User types /ooo → Slack Modal (date pickers + reason)
                        ↓ submit
              Python Slack Bolt App (Railway)
                   ↓            ↓
          Google Sheets API   Google Calendar API
          (append row)        (create all-day event)
                   ↓
          Ephemeral confirmation message in Slack
```

## Files

| File | Purpose |
|------|---------|
| `app.py` | Slack Bolt app — slash command, modal, submission handler |
| `sheets_client.py` | Google Sheets API client |
| `calendar_client.py` | Google Calendar API client |
| `config.py` | Environment variable management |
| `requirements.txt` | Python dependencies |
| `.env.example` | Environment variable template |
| `Procfile` | Railway deployment config |

## Setup

### Step 1: Create a Google Cloud Project & Service Account

1. Go to https://console.cloud.google.com
2. Click the project dropdown at the top left → **"New Project"**
3. Name it something like `slack-ooo-bot` → click **Create**
4. Make sure the new project is selected in the dropdown

#### Enable the APIs

5. Go to **APIs & Services → Library** (left sidebar)
6. Search for **"Google Sheets API"** → click it → click **Enable**
7. Search for **"Google Calendar API"** → click it → click **Enable**

#### Create the Service Account

8. Go to **APIs & Services → Credentials** (left sidebar)
9. Click **"+ Create Credentials"** → choose **"Service Account"**
10. Name: `ooo-bot` → click **Create and Continue**
11. Skip the "Grant access" steps → click **Done**
12. You'll see the service account in the list. Click on it.
13. Go to the **Keys** tab → **Add Key → Create new key → JSON → Create**
14. A `.json` file will download. **Keep this safe** — it's your credentials.

#### Base64 encode the key

15. Open Terminal and run:
    ```bash
    base64 -i ~/Downloads/your-downloaded-file.json
    ```
16. Copy the entire output — that's your `GOOGLE_CREDENTIALS_JSON` value.

The service account will have an email like `ooo-bot@slack-ooo-bot-12345.iam.gserviceaccount.com` — you'll need this in the next steps.

### Step 2: Set Up the Google Sheet

1. Go to https://sheets.google.com → create a **new blank spreadsheet**
2. Name it something like `OOO Tracker`
3. In **Row 1**, add these headers:
   - A1: `Name`
   - B1: `Start Date`
   - C1: `End Date`
   - D1: `Reason`
   - E1: `Submitted At`
4. Click the **Share** button (top right)
5. Paste the **service account email** (the `ooo-bot@...iam.gserviceaccount.com` one)
6. Set permission to **Editor** → click Send
7. Copy the **Sheet ID** from the URL — it's the long string between `/d/` and `/edit`:
   ```
   https://docs.google.com/spreadsheets/d/THIS_PART_IS_THE_ID/edit
   ```

### Step 3: Set Up the Google Calendar

1. Go to https://calendar.google.com
2. Find your existing **OOO calendar** in the left sidebar
3. Click the **three dots** next to it → **Settings and sharing**
4. Scroll down to **"Share with specific people or groups"** → click **"+ Add people and groups"**
5. Paste the **service account email** → set to **"Make changes to events"** → click Send
6. Scroll down to **"Integrate calendar"** section
7. Copy the **Calendar ID** — it looks like `abc123xyz@group.calendar.google.com`

### Step 4: Create the Slack App

1. Go to https://api.slack.com/apps → click **"Create New App"**
2. Choose **"From scratch"**
3. App Name: `OOO Bot` → pick your workspace → click **Create App**

#### Configure the slash command

4. In the left sidebar, click **"Slash Commands"**
5. Click **"Create New Command"**
   - Command: `/ooo`
   - Request URL: `https://placeholder.com` (update after Railway deploy)
   - Short Description: `Submit an Out of Office request`
   - Click **Save**

#### Enable Interactivity (required for the modal)

6. In the left sidebar, click **"Interactivity & Shortcuts"**
7. Toggle **Interactivity** to **ON**
8. Request URL: `https://placeholder.com/slack/events` (update after Railway deploy)
9. Click **Save Changes**

#### Set Bot Token Scopes

10. In the left sidebar, click **"OAuth & Permissions"**
11. Scroll down to **"Scopes" → "Bot Token Scopes"**
12. Click **"Add an OAuth Scope"** and add these three:
    - `commands` (may already be there from the slash command)
    - `chat:write`
    - `users:read`

#### Install the App

13. Scroll back up to the top of OAuth & Permissions
14. Click **"Install to Workspace"** → click **Allow**
15. Copy the **Bot User OAuth Token** (starts with `xoxb-`) — that's your `SLACK_BOT_TOKEN`

#### Get the Signing Secret

16. In the left sidebar, click **"Basic Information"**
17. Under **"App Credentials"**, find **Signing Secret** → click **Show** → copy it
18. That's your `SLACK_SIGNING_SECRET`

### Step 5: Environment Variables

Copy `.env.example` to `.env` and fill in all values:

```
SLACK_BOT_TOKEN=xoxb-...
SLACK_SIGNING_SECRET=...
GOOGLE_CREDENTIALS_JSON=<base64 encoded service account JSON from Step 1.16>
GOOGLE_SHEET_ID=<spreadsheet ID from Step 2.7>
GOOGLE_CALENDAR_ID=<calendar ID from Step 3.7>
PORT=3000
```

### Step 6: Test Locally

1. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

2. Install ngrok (creates a public URL tunnel to your laptop):
   ```bash
   brew install ngrok
   ```

3. In **one terminal**, start the bot:
   ```bash
   python app.py
   ```

4. In **another terminal**, start ngrok:
   ```bash
   ngrok http 3000
   ```

5. ngrok will show a public URL like `https://abc123.ngrok-free.app` — **copy this**

6. Go back to https://api.slack.com/apps → your OOO Bot app:
   - **Slash Commands** → edit `/ooo` → change Request URL to: `https://abc123.ngrok-free.app/slack/events`
   - **Interactivity & Shortcuts** → change Request URL to: `https://abc123.ngrok-free.app/slack/events`
   - **Save both**

7. Go to Slack → type `/ooo` → the modal should appear
8. Pick dates, optionally add a reason, and submit
9. Verify:
   - Google Sheet has a new row with Name, Start Date, End Date, Reason, Submitted At
   - OOO Calendar has a new all-day event titled "Your Name OOO"
   - You received a DM confirmation from the bot

### Step 7: Deploy to Railway

1. Go to https://railway.com → sign up / log in with GitHub
2. Click **"New Project" → "Deploy from GitHub Repo"**
3. Select the repository containing this bot code
4. Go to the **Variables** tab and add all 5 environment variables from Step 5 (do NOT include `PORT` — Railway sets this automatically)
5. Railway will auto-detect the `Procfile` and deploy
6. Once deployed, copy the Railway public URL (something like `ooo-bot-production.up.railway.app`)
7. Go back to Slack app settings and update **both URLs** to the Railway URL:
   - **Slash Commands** → `/ooo` Request URL: `https://ooo-bot-production.up.railway.app/slack/events`
   - **Interactivity** → Request URL: `https://ooo-bot-production.up.railway.app/slack/events`
8. Test `/ooo` from Slack one more time to confirm it works in production

## Google Sheet Columns

| Column | Example |
|--------|---------|
| Name | Ashley Brunner |
| Start Date | 2026-03-20 |
| End Date | 2026-03-22 |
| Reason | Vacation |
| Submitted At | 2026-03-18 14:30:00 UTC |

## Status

🔄 In Progress
