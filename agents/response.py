def respond(score):
    if score >= 70:
        return "Block and alert"
    if score >= 40:
        return "Require MFA"
    return "Allow"