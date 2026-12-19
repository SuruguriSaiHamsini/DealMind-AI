import os
from pathlib import Path

from dotenv import load_dotenv


PROJECT_ROOT = Path(__file__).resolve().parent.parent
load_dotenv(PROJECT_ROOT / ".env")


def get_groq_config() -> dict:
    """Load and validate Groq configuration."""
    api_key = os.getenv("GROQ_API_KEY", "").strip()

    if not api_key:
        raise RuntimeError("Missing required environment variable: GROQ_API_KEY")

    return {
        "api_key": api_key,
    }


def get_hindsight_config() -> dict:
    """Load and validate Hindsight configuration."""
    api_key = os.getenv("HINDSIGHT_API_KEY", "").strip()
    base_url = os.getenv("HINDSIGHT_BASE_URL", "https://api.hindsight.ai").strip()
    bank_id = os.getenv("HINDSIGHT_BANK_ID", "").strip()

    missing = []
    if not api_key:
        missing.append("HINDSIGHT_API_KEY")
    if not bank_id:
        missing.append("HINDSIGHT_BANK_ID")

    if missing:
        raise RuntimeError(
            "Missing required environment variables: " + ", ".join(missing)
        )

    return {
        "api_key": api_key,
        "base_url": base_url,
        "bank_id": bank_id,
    }