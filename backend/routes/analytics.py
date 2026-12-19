from collections import defaultdict
from statistics import mean

from fastapi import APIRouter

from backend.agents.orchestrator import risk_band
from backend.agents.sentinel import SentinelAgent
from backend.database import store

router = APIRouter(prefix="/api/analytics", tags=["analytics"])
sentinel = SentinelAgent()


@router.get("")
def analytics() -> dict:
    events = store.list_events()
    investigations = store.list_investigations()
    feedback = store.list_feedback()
    risk_counts = {"low": 0, "medium": 0, "high": 0}
    activity: dict[str, dict[str, int | str]] = defaultdict(
        lambda: {"date": "", "logins": 0, "flagged": 0}
    )

    for event in events:
        findings = sentinel.analyze(event)
        band = risk_band(findings["risk_score"])
        risk_counts[band] += 1
        day = event["timestamp"][:10]
        activity[day]["date"] = day
        activity[day]["logins"] += 1
        if findings["risk_score"] >= 40:
            activity[day]["flagged"] += 1

    durations = [
        item["timings_ms"]["total"]
        for item in investigations
        if item.get("timings_ms", {}).get("total") is not None
    ]
    return {
        "totals": {
            "synthetic_events": len(events),
            "investigations": len(investigations),
            "analyst_feedback": len(feedback),
            "average_investigation_ms": round(mean(durations), 2) if durations else None,
        },
        "risk_distribution": [
            {"risk": band, "count": count} for band, count in risk_counts.items()
        ],
        "activity": [activity[day] for day in sorted(activity)][-10:],
        "recent_investigations": investigations[:6],
    }
