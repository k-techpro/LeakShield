def calculate_risk(exposed_data):
    sensitive = [
        "Passwords", "Password hashes", "Credit cards",
        "Bank account numbers", "PINs"
    ]

    medium = [
        "Phone numbers", "Addresses", "Date of birth"
    ]

    score = 0

    if any(item in exposed_data for item in sensitive):
        score += 70

    if any(item in exposed_data for item in medium):
        score += 20

    score += min(len(exposed_data) * 3, 10)

    if score >= 70:
        return {"level": "High", "color": "red", "score": score}
    elif score >= 40:
        return {"level": "Medium", "color": "orange", "score": score}
    else:
        return {"level": "Low", "color": "green", "score": score}