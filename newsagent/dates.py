"""Date parsing helpers that always yield timezone-aware UTC datetimes."""

from __future__ import annotations

import time
from datetime import datetime, timezone

from dateutil import parser as date_parser


def to_utc(value: datetime) -> datetime:
    if value.tzinfo is None:
        return value.replace(tzinfo=timezone.utc)
    return value.astimezone(timezone.utc)


def parse_date(value: str | None) -> datetime | None:
    """Parse a human or machine readable date, returning ``None`` on failure."""
    if not value or not value.strip():
        return None
    try:
        return to_utc(date_parser.parse(value, fuzzy=True))
    except (ValueError, OverflowError, TypeError):
        return None


def from_struct_time(value: time.struct_time | None) -> datetime | None:
    """Convert a feedparser ``struct_time`` (always UTC) to a datetime."""
    if value is None:
        return None
    return datetime(*value[:6], tzinfo=timezone.utc)
