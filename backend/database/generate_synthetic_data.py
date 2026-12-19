"""Generate deterministic, synthetic login events and their verified outcomes."""

import json
import random
from datetime import datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
EMPLOYEES = [
    ("Avery Chen", "Seattle", "Windows laptop"),
    ("Jordan Patel", "Austin", "MacBook Pro"),
    ("Morgan Lee", "Toronto", "Windows laptop"),
    ("Riley Singh", "London", "Android phone"),
    ("Casey Morgan", "Dublin", "MacBook Pro"),
    ("Taylor Kim", "Singapore", "Windows laptop"),
    ("Quinn Rivera", "Denver", "iPhone"),
    ("Parker Shah", "Mumbai", "Windows laptop"),
    ("Drew Williams", "Amsterdam", "Linux workstation"),
    ("Reese Nguyen", "Sydney", "MacBook Pro"),
]
UNFAMILIAR_CITIES = [
    "Reykjavik",
    "Cape Town",
    "Osaka",
    "Lima",
    "Prague",
    "Helsinki",
    "Manila",
    "Cairo",
    "Bogota",
    "Tallinn",
]
UNFAMILIAR_DEVICES = ["Unknown browser", "Unregistered tablet", "Linux VM"]


def build_events() -> tuple[list[dict[str, object]], list[dict[str, str]]]:
    randomizer = random.Random(1729)
    events: list[dict[str, object]] = []
    verified: list[dict[str, str]] = []
    first_event = datetime(2026, 11, 1, tzinfo=timezone.utc)

    for index in range(50):
        employee, usual_city, usual_device = EMPLOYEES[index % len(EMPLOYEES)]
        is_attack = index % 4 == 2 or index % 11 == 0
        city = randomizer.choice(UNFAMILIAR_CITIES) if is_attack else usual_city
        device = (
            randomizer.choice(UNFAMILIAR_DEVICES)
            if is_attack and index % 3 != 0
            else usual_device
        )
        hour = randomizer.choice([0, 2, 4, 23]) if is_attack else randomizer.randint(9, 17)
        occurred_at = first_event + timedelta(hours=index * 5)
        event_id = f"evt-{index + 1:03d}"
        event = {
            "event_id": event_id,
            "employee": employee,
            "city": city,
            "device": device,
            "hour": hour,
            "timestamp": occurred_at.isoformat(),
            "ip_address": f"{'198.51.100' if is_attack else '192.0.2'}.{index + 1}",
            "usual_cities": [usual_city],
            "usual_devices": [usual_device],
            "business_hours": {"start": 9, "end": 18},
            "synthetic": True,
            "verified_outcome": "attack" if is_attack else "legitimate",
        }
        events.append(event)
        if is_attack:
            verified.append(
                {
                    "event_id": event_id,
                    "verified_outcome": "attack",
                    "verification_note": (
                        "Synthetic benchmark label: this event has multiple "
                        "profile deviations."
                    ),
                }
            )
        else:
            verified.append(
                {
                    "event_id": event_id,
                    "verified_outcome": "legitimate",
                    "verification_note": (
                        "Synthetic benchmark label: this event matches the "
                        "employee's established profile."
                    ),
                }
            )

    return events, verified


def main() -> None:
    events, verified = build_events()
    (ROOT / "data" / "synthetic_logins.json").write_text(
        json.dumps(events, indent=2) + "\n", encoding="utf-8"
    )
    (ROOT / "data" / "verified_incidents.json").write_text(
        json.dumps(verified, indent=2) + "\n", encoding="utf-8"
    )
    print(f"Generated {len(events)} synthetic events and {len(verified)} verified outcomes.")


if __name__ == "__main__":
    main()
