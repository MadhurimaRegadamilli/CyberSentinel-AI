"""Verify configured provider credentials without writing any remote memories."""

import os
import sys
from pathlib import Path

from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parents[2]
load_dotenv(ROOT / ".env")


def main() -> int:
    missing = [
        name
        for name in (
            "GROQ_API_KEY",
            "HINDSIGHT_API_KEY",
            "HINDSIGHT_API_URL",
            "HINDSIGHT_BANK_ID",
        )
        if not os.getenv(name)
    ]
    if missing:
        print("Provider connectivity blocked; missing configuration: " + ", ".join(missing))
        return 2

    failed = False
    try:
        from groq import Groq

        with Groq(api_key=os.environ["GROQ_API_KEY"]) as client:
            response = client.chat.completions.create(
                model=os.getenv("GROQ_MODEL", "openai/gpt-oss-20b"),
                messages=[{"role": "user", "content": "Reply with CONNECTED only."}],
                max_tokens=96,
            )
        if not response.choices or not response.choices[0].message.content:
            raise RuntimeError("The provider returned no completion.")
        print("Groq connectivity: OK")
    except Exception as error:
        print(f"Groq connectivity: FAILED ({type(error).__name__})")
        failed = True

    try:
        from hindsight_client import Hindsight

        with Hindsight(
            base_url=os.environ["HINDSIGHT_API_URL"],
            api_key=os.environ["HINDSIGHT_API_KEY"],
        ) as client:
            client.recall(
                bank_id=os.environ["HINDSIGHT_BANK_ID"],
                query="CyberSentinel synthetic login provider connectivity check",
                tags=["app:cybersentinel-ai"],
                tags_match="all_strict",
            )
        print("Hindsight connectivity: OK (read-only recall)")
    except Exception as error:
        print(f"Hindsight connectivity: FAILED ({type(error).__name__})")
        failed = True

    return int(failed)


if __name__ == "__main__":
    sys.exit(main())
