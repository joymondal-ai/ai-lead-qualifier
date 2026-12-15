"""Settings, read once from environment variables (or a .env file)."""

import os
from dataclasses import dataclass, field
from pathlib import Path


def _load_dotenv(path: Path) -> None:
    """Tiny .env loader so the project has no extra dependency for it."""
    if not path.exists():
        return
    for raw in path.read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        os.environ.setdefault(key.strip(), value.strip().strip('"').strip("'"))


_load_dotenv(Path(__file__).resolve().parent.parent / ".env")


def _list(name: str, default: str = "") -> list[str]:
    return [item.strip() for item in os.getenv(name, default).split(",") if item.strip()]


@dataclass(frozen=True)
class Settings:
    business_name: str = os.getenv("BUSINESS_NAME", "Your Company")
    business_offer: str = os.getenv(
        "BUSINESS_OFFER",
        "AI automation, AI agents and custom software for small and mid-sized businesses",
    )
    ideal_customer: str = os.getenv(
        "IDEAL_CUSTOMER",
        "Companies with 5-500 employees, a clear problem to automate, budget above $1,000 "
        "and a timeline within the next 3 months",
    )
    sender_name: str = os.getenv("SENDER_NAME", "The Team")
    booking_link: str = os.getenv("BOOKING_LINK", "")

    claude_model: str = os.getenv("CLAUDE_MODEL", "claude-opus-5-5")
    claude_effort: str = os.getenv("CLAUDE_EFFORT", "low")

    database_path: str = os.getenv("DATABASE_PATH", "leads.db")
    admin_token: str = os.getenv("ADMIN_TOKEN", "")
    webhook_url: str = os.getenv("WEBHOOK_URL", "")
    notify_min_score: int = int(os.getenv("NOTIFY_MIN_SCORE", "60"))
    allowed_origins: list[str] = field(default_factory=lambda: _list("ALLOWED_ORIGINS", "*"))

    @property
    def ai_enabled(self) -> bool:
        return bool(os.getenv("ANTHROPIC_API_KEY") or os.getenv("ANTHROPIC_AUTH_TOKEN"))


settings = Settings()
