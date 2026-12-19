from typing import Any


class SentinelAgent:
    name = "Sentinel"

    def analyze(self, event: dict[str, Any]) -> dict[str, Any]:
        reasons: list[str] = []
        score = 0
        usual_cities = [city.casefold() for city in event["usual_cities"]]
        usual_devices = [device.casefold() for device in event["usual_devices"]]
        if event["city"].casefold() not in usual_cities:
            score += 30
            reasons.append("Login city is outside the employee's synthetic baseline.")
        if event["device"].casefold() not in usual_devices:
            score += 25
            reasons.append("Device is not in the employee's synthetic baseline.")
        business_hours = event["business_hours"]
        if not business_hours["start"] <= event["hour"] < business_hours["end"]:
            score += 25
            reasons.append("Login occurred outside the configured business-hours window.")
        return {
            "agent": self.name,
            "risk_score": min(score, 100),
            "reasons": reasons,
            "baseline": {
                "usual_cities": event["usual_cities"],
                "usual_devices": event["usual_devices"],
                "business_hours": business_hours,
            },
        }
