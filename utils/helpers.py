import re
from typing import Any, Dict, List


def validate_email(email: str) -> bool:
    if not email:
        return False

    pattern = r"^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$"
    return re.match(pattern, email) is not None


def mask_email(email: str) -> str:
    if "@" not in email:
        return email

    name, domain = email.split("@", 1)

    if len(name) <= 2:
        masked_name = name[0] + "*"
    else:
        masked_name = name[0] + "*" * (len(name) - 2) + name[-1]

    return f"{masked_name}@{domain}"


def flatten_exposed_data(breaches: List[Dict[str, Any]]) -> List[str]:
    all_data = []

    for breach in breaches:
        all_data.extend(breach.get("DataClasses", []))

    return sorted(set(all_data))


def simplify_breach_records(breaches: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    simplified = []

    for breach in breaches:
        simplified.append({
            "name": breach.get("Title", breach.get("Name", "Unknown Breach")),
            "domain": breach.get("Domain", "Unknown"),
            "breach_date": breach.get("BreachDate", "Unknown"),
            "description": breach.get("Description", "No description available."),
            "data_classes": breach.get("DataClasses", [])
        })

    return simplified