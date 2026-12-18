"""Warsaw-local date context for each demo session."""

from datetime import datetime, timedelta
from zoneinfo import ZoneInfo

WARSAW_TZ = ZoneInfo("Europe/Warsaw")
WEEKDAYS = (
    "poniedziałek",
    "wtorek",
    "środa",
    "czwartek",
    "piątek",
    "sobota",
    "niedziela",
)


def poland_now(now: datetime | None = None) -> datetime:
    return datetime.now(WARSAW_TZ) if now is None else now.astimezone(WARSAW_TZ)


def current_poland_context(now: datetime | None = None) -> str:
    local = poland_now(now)
    return (
        "Current date and time in Poland: "
        f"{local.strftime('%A, %Y-%m-%d, %H:%M')} "
        "(Europe/Warsaw)."
    )


def runtime_calendar_context(now: datetime | None = None) -> str:
    local = poland_now(now)
    tomorrow = local.date() + timedelta(days=1)
    after_tomorrow = local.date() + timedelta(days=2)
    return (
        f"- {current_poland_context(local)}\n"
        f"- Tomorrow in Poland: {WEEKDAYS[tomorrow.weekday()]}, {tomorrow.isoformat()}.\n"
        f"- Day after tomorrow in Poland: "
        f"{WEEKDAYS[after_tomorrow.weekday()]}, {after_tomorrow.isoformat()}."
    )
