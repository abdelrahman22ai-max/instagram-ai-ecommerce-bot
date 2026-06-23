# config.py
# -------------------------------------------------------------------
# This file loads all configuration settings from the .env file.
# Never hardcode real API keys here. Always use environment variables.
# -------------------------------------------------------------------

import os
from dotenv import load_dotenv

# Load the .env file so all variables become available via os.getenv()
load_dotenv()

# ------------------------------------------------------------------
# Flask Secret Key - used to sign session cookies securely
# ------------------------------------------------------------------
SECRET_KEY = os.getenv("SECRET_KEY", "dev-secret-key-change-in-production")

# ------------------------------------------------------------------
# Instagram Webhook Verification Token
# This must match the token you set in the Meta Developer Dashboard
# ------------------------------------------------------------------
VERIFY_TOKEN = os.getenv("VERIFY_TOKEN", "my_instagram_webhook_verify_token")

# ------------------------------------------------------------------
# Meta / Facebook Graph API settings
# ------------------------------------------------------------------
GRAPH_API_VERSION = os.getenv("GRAPH_API_VERSION", "v23.0")
META_APP_ID       = os.getenv("META_APP_ID", "")
META_APP_SECRET   = os.getenv("META_APP_SECRET", "")

# ------------------------------------------------------------------
# Instagram Professional Account ID
# (The numeric ID of the Instagram account you manage via the API)
# ------------------------------------------------------------------
INSTAGRAM_ACCOUNT_ID = os.getenv("INSTAGRAM_ACCOUNT_ID", "")

# ------------------------------------------------------------------
# Facebook Page ID connected to your Instagram Professional account
# ------------------------------------------------------------------
PAGE_ID = os.getenv("PAGE_ID", "")

# ------------------------------------------------------------------
# Long-lived Page Access Token from Meta
# ------------------------------------------------------------------
ACCESS_TOKEN = os.getenv("ACCESS_TOKEN", "")

# ------------------------------------------------------------------
# Log file paths - stored locally, no database needed
# ------------------------------------------------------------------
LOG_FILE       = "data/instagram_conversations.log"   # Chat interactions
EVENT_LOG_FILE = "data/instagram_events.log"          # Raw webhook events
