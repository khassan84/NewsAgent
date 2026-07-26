"""Date parsing helpers that always yield timezone-aware UTC datetimes."""

from __future__ import annotations

import re
import time
from datetime import datetime, timedelta, timezone

from dateutil import parser as date_parser

_RELATIVE_UNITS = {
    "minute": timedelta(minutes=1),
    "hour": timedelta(hours=1),
    "day": timedelta(days=1),
    "week": timedelta(weeks=1),
    "month": timedelta(days=30),
    "year": timedelta(days=365),
}
_AGO_RE = re.compile(r"(\d+)\s*(minute|hour|day|week|month|year)s?\s+ago", re.IGNORECASE)


def to_utc(value: datetime) -> datetime:
    if value.tzinfo is None:
        return value.replace(tzinfo=timezone.utc)
    return value.astimezone(timezone.utc)


def parse_relative_date(value: str, now: datetime | None = None) -> datetime | None:
    """Parse listing-page wording such as ``Yesterday`` or ``2 days ago``."""
    now = now or datetime.now(timezone.utc)
    text = value.strip().lower()
    if text == "today":
        return now
    if text == "yesterday":
        return now - timedelta(days=1)
    match = _AGO_RE.search(text)
    if match:
        return now - int(match.group(1)) * _RELATIVE_UNITS[match.group(2).lower()]
    return None


def parse_date(value: str | None, now: datetime | None = None) -> datetime | None:
    """Parse a human or machine readable date, returning ``None`` on failure."""
    if not value or not value.strip():
        return None
    relative = parse_relative_date(value, now)
    if relative is not None:
        return relative
    try:
        return to_utc(date_parser.parse(value, fuzzy=True))
    except (ValueError, OverflowError, TypeError):
        return None


def from_struct_time(value: time.struct_time | None) -> datetime | None:
    """Convert a feedparser ``struct_time`` (always UTC) to a datetime."""
    if value is None:
        return None
    return datetime(*value[:6], tzinfo=timezone.utc)
