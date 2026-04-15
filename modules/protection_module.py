def generate_protection_steps(exposed_data):
    steps = [
        "Change your password immediately",
        "Enable Two-Factor Authentication (2FA)",
        "Avoid using same password on multiple sites",
        "Check login activity and logout unknown devices",
        "Review browser permissions"
    ]

    if "Passwords" in exposed_data:
        steps.append("Update all accounts using same password")

    if "Phone numbers" in exposed_data:
        steps.append("Beware of phishing calls and OTP scams")

    if "Credit cards" in exposed_data:
        steps.append("Monitor bank transactions regularly")

    return steps