from flask import Blueprint, jsonify, request

from modules.breach_checker import check_breach_demo, check_breach_real
from modules.protection_module import generate_protection_steps
from modules.risk_engine import calculate_risk
from utils.helpers import mask_email, validate_email
from database.db_manager import save_scan_result

api_bp = Blueprint("api", __name__, url_prefix="/api")


@api_bp.route("/check-breach", methods=["POST"])
def check_breach():
    data = request.get_json(silent=True) or {}
    email = str(data.get("email", "")).strip()

    if not validate_email(email):
        return jsonify({
            "success": False,
            "message": "Please enter a valid email address."
        }), 400

    try:
        from utils.constants import HIBP_API_KEY

        if HIBP_API_KEY:
            result = check_breach_real(email)
        else:
            result = check_breach_demo(email)

        all_exposed_data = []
        simplified_breaches = []

        for breach in result["breaches"]:
            data_classes = breach.get("DataClasses", [])
            all_exposed_data.extend(data_classes)

            simplified_breaches.append({
                "name": breach.get("Title", breach.get("Name", "Unknown Breach")),
                "domain": breach.get("Domain", "Unknown"),
                "breach_date": breach.get("BreachDate", "Unknown"),
                "description": breach.get("Description", "No description available."),
                "data_classes": data_classes
            })

        unique_exposed_data = sorted(set(all_exposed_data))
        risk = calculate_risk(unique_exposed_data)
        safety_steps = generate_protection_steps(unique_exposed_data)

        manual_help = [
            "Open your browser settings.",
            "Go to Privacy and Security.",
            "Open Site Settings / Permissions.",
            "Disable Location, Camera, Microphone, and Notifications for unknown or unnecessary sites.",
            "Clear cookies and cached data.",
            "Change passwords and enable 2FA."
        ]

        scan_id = save_scan_result(
            email=email,
            masked_email=mask_email(email),
            mode=result["mode"],
            breach_found=result["found"],
            breach_count=len(simplified_breaches),
            risk=risk,
            breaches=simplified_breaches,
            exposed_data=unique_exposed_data,
            safety_steps=safety_steps,
            manual_help=manual_help
        )

        return jsonify({
            "success": True,
            "scan_id": scan_id,
            "email": email,
            "masked_email": mask_email(email),
            "mode": result["mode"],
            "breach_found": result["found"],
            "breach_count": len(simplified_breaches),
            "breaches": simplified_breaches,
            "exposed_data": unique_exposed_data,
            "risk": risk,
            "safety_steps": safety_steps,
            "manual_help": manual_help
        })

    except Exception as e:
        return jsonify({
            "success": False,
            "message": str(e)
        }), 500


@api_bp.route("/recent-scans", methods=["GET"])
def recent_scans():
    try:
        from database.db_manager import get_recent_scans

        limit = request.args.get("limit", default=10, type=int)
        scans = get_recent_scans(limit=limit)

        return jsonify({
            "success": True,
            "count": len(scans),
            "scans": scans
        })

    except Exception as e:
        return jsonify({
            "success": False,
            "message": str(e)
        }), 500


@api_bp.route("/scan/<int:scan_id>", methods=["GET"])
def scan_by_id(scan_id):
    try:
        from database.db_manager import get_scan_by_id

        result = get_scan_by_id(scan_id)

        if not result:
            return jsonify({
                "success": False,
                "message": "Scan not found."
            }), 404

        return jsonify({
            "success": True,
            "data": result
        })

    except Exception as e:
        return jsonify({
            "success": False,
            "message": str(e)
        }), 500