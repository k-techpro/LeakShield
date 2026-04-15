import os
from dotenv import load_dotenv

load_dotenv()

APP_NAME = "LeakShield"
APP_VERSION = "1.0.0"

HIBP_API_KEY = os.getenv("HIBP_API_KEY", "").strip()
HIBP_BASE_URL = "https://haveibeenpwned.com/api/v3/breachedaccount"

DEFAULT_MANUAL_HELP = [
    "Open your browser settings.",
    "Go to Privacy and Security.",
    "Open Site Settings / Permissions.",
    "Disable Location, Camera, Microphone, and Notifications for unknown or unnecessary sites.",
    "Clear cookies and cached data.",
    "Change passwords and enable 2FA."
]