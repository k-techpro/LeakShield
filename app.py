import os
from typing import Any, Dict, List

import requests
from dotenv import load_dotenv
from flask import Flask, jsonify, render_template, request

# NEW IMPORTS (IMPORTANT)
from database.db_manager import save_scan_result

load_dotenv()

app = Flask(__name__)

HIBP_API_KEY = os.getenv("HIBP_API_KEY", "").strip()
HIBP_BASE_URL = "https://haveibeenpwned.com/api/v3/breachedaccount"


# =========================
# HELPERS
# =========================

def mask_email(email: str) -> str:
    if "@" not in email:
        return email
    name, domain = email.split("@", 1)
    if len(name) <= 2:
        masked_name = name[0] + "*"
    else:
        masked_name = name[0] + "*" * (len(name) - 2) + name[-1]
    return f"{masked_name}@{domain}"


def calculate_risk(exposed_data: List[str]) -> Dict[str, Any]:
    sensitive = {
        "Passwords", "Password hints", "Password hashes", "Credit cards",
        "Bank account numbers", "PINs", "Security questions and answers"
    }
    medium = {
        "Phone numbers", "Physical addresses", "Dates of birth",
        "Geographic locations", "Government issued IDs"
    }

    score = 0

    if any(item in sensitive for item in exposed_data):
        score += 70
    if any(item in medium for item in exposed_data):
        score += 20

    score += min(len(exposed_data) * 3, 10)
    score = min(score, 100)

    if score >= 70:
        return {"score": score, "level": "High", "color": "red"}
    elif score >= 40:
        return {"score": score, "level": "Medium", "color": "orange"}
    else:
        return {"score": score, "level": "Low", "color": "green"}


def build_safety_steps(exposed_data: List[str]) -> List[str]:
    steps = [
        "Change the password immediately.",
        "Enable 2FA on all accounts.",
        "Avoid reusing passwords.",
        "Check login activity.",
        "Review browser permissions."
    ]

    if "Passwords" in exposed_data:
        steps.append("Update all accounts using same password")

    if "Phone numbers" in exposed_data:
        steps.append("Be careful of phishing calls")

    return steps


# =========================
# BREACH CHECK
# =========================

def check_breach_real(email: str) -> Dict[str, Any]:
    headers = {
        "hibp-api-key": HIBP_API_KEY,
        "user-agent": "LeakShield-App"
    }

    response = requests.get(
        f"{HIBP_BASE_URL}/{email}",
        headers=headers,
        params={"truncateResponse": "false"},
        timeout=20
    )

    if response.status_code == 200:
        return {"mode": "real", "found": True, "breaches": response.json()}
    elif response.status_code == 404:
        return {"mode": "real", "found": False, "breaches": []}
    else:
        raise RuntimeError("API Error")


def check_breach_demo(email: str) -> Dict[str, Any]:
    return {
        "mode": "demo",
        "found": True,
        "breaches": [
            {
                "Title": "LinkedIn",
                "Domain": "linkedin.com",
                "BreachDate": "2021",
                "Description": "Demo breach",
                "DataClasses": ["Email addresses", "Passwords"]
            }
        ]
    }


# =========================
# ROUTES
# =========================

@app.route("/")
def intro():
    return render_template("intro.html")


@app.route("/home")
def home():
    return render_template("home.html")


@app.route("/analysis")
def analysis():
    return render_template("analysis.html")


@app.route("/result")
def result():
    return render_template("result.html")


@app.route("/manual-help")
def manual_help():
    return render_template("manual_help.html")


# =========================
# API
# =========================

@app.route("/api/check-breach", methods=["POST"])
def api_check_breach():
    data = request.get_json()
    email = data.get("email", "").strip()

    if not email:
        return jsonify({"success": False, "message": "Enter email"}), 400

    try:
        result = check_breach_real(email) if HIBP_API_KEY else check_breach_demo(email)

        all_data = []
        simplified = []

        for b in result["breaches"]:
            all_data.extend(b.get("DataClasses", []))

            simplified.append({
                "name": b.get("Title"),
                "domain": b.get("Domain"),
                "breach_date": b.get("BreachDate"),
                "description": b.get("Description"),
                "data_classes": b.get("DataClasses", [])
            })

        exposed = list(set(all_data))
        risk = calculate_risk(exposed)
        steps = build_safety_steps(exposed)

        manual_help = [
            "Open browser settings",
            "Disable permissions",
            "Clear cookies",
            "Enable 2FA"
        ]

        # ✅ SAVE TO DATABASE
        scan_id = save_scan_result(
            email=email,
            masked_email=mask_email(email),
            mode=result["mode"],
            breach_found=result["found"],
            breach_count=len(simplified),
            risk=risk,
            breaches=simplified,
            exposed_data=exposed,
            safety_steps=steps,
            manual_help=manual_help
        )

        return jsonify({
            "success": True,
            "scan_id": scan_id,
            "masked_email": mask_email(email),
            "breach_found": result["found"],
            "breaches": simplified,
            "exposed_data": exposed,
            "risk": risk,
            "safety_steps": steps,
            "manual_help": manual_help
        })

    except Exception as e:
        return jsonify({"success": False, "message": str(e)}), 500


if __name__ == "__main__":
    app.run(debug=True)