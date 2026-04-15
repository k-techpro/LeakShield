def generate_report(email, breaches, risk):
    report = {
        "email": email,
        "breach_count": len(breaches),
        "risk_level": risk["level"],
        "risk_score": risk["score"],
        "recommendation": "Take immediate security actions."
    }

    return report