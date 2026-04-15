import os
import requests
from dotenv import load_dotenv

load_dotenv()

HIBP_API_KEY = os.getenv("HIBP_API_KEY", "").strip()
HIBP_BASE_URL = "https://haveibeenpwned.com/api/v3/breachedaccount"


def check_breach_real(email):
    headers = {
        "hibp-api-key": HIBP_API_KEY,
        "user-agent": "LeakShield-App"
    }

    url = f"{HIBP_BASE_URL}/{email}"
    params = {
        "truncateResponse": "false",
        "includeUnverified": "true"
    }

    response = requests.get(url, headers=headers, params=params, timeout=20)

    if response.status_code == 200:
        return {
            "mode": "real",
            "found": True,
            "breaches": response.json()
        }

    if response.status_code == 404:
        return {
            "mode": "real",
            "found": False,
            "breaches": []
        }

    if response.status_code == 401:
        raise RuntimeError("Invalid HIBP API key")

    if response.status_code == 429:
        raise RuntimeError("API rate limit reached")

    raise RuntimeError(f"API Error: {response.status_code}")


def check_breach_demo(email):
    demo_breaches = [
        {
            "Name": "LinkedIn",
            "Title": "LinkedIn",
            "Domain": "linkedin.com",
            "BreachDate": "2021-06-22",
            "Description": "Demo breach record.",
            "DataClasses": ["Email addresses", "Passwords", "Phone numbers"]
        },
        {
            "Name": "Dropbox",
            "Title": "Dropbox",
            "Domain": "dropbox.com",
            "BreachDate": "2022-10-11",
            "Description": "Demo breach record.",
            "DataClasses": ["Email addresses", "Passwords"]
        }
    ]

    if "test" in email or email.endswith("@gmail.com"):
        return {
            "mode": "demo",
            "found": True,
            "breaches": demo_breaches
        }

    return {
        "mode": "demo",
        "found": False,
        "breaches": []
    }