def detect(login, history):
    score, reasons = 0, []
    safe = " ".join(m for m in history if "attack" not in m.lower()).lower()

    if login["city"].lower() not in safe:
        score += 40
        reasons.append("New city")
    if login["device"].lower() not in safe:
        score += 30
        reasons.append("New device")
    if not 9 <= login["hour"] < 18:
        score += 30
        reasons.append("Unusual hour")

    return score, reasons
    attacks = " ".join(m for m in history if "attack" in m.lower()).lower()
    if login["city"].lower() in attacks:
        score = min(score + 50, 100)
        reasons.append("City linked to a past attack")