import time
from datetime import datetime, timedelta, timezone

import pytest

from newsagent.dates import from_struct_time, parse_date, parse_relative_date, to_utc

NOW = datetime(2026, 7, 26, 12, 0, tzinfo=timezone.utc)


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        ("Today", NOW),
        ("yesterday", NOW - timedelta(days=1)),
        ("3 hours ago", NOW - timedelta(hours=3)),
        ("2 days ago", NOW - timedelta(days=2)),
        ("1 week ago", NOW - timedelta(weeks=1)),
        ("Published 15 minutes ago", NOW - timedelta(minutes=15)),
    ],
)
def test_relative_dates(text, expected):
    assert parse_relative_date(text, now=NOW) == expected
    assert parse_date(text, now=NOW) == expected


def test_relative_parser_ignores_absolute_dates():
    assert parse_relative_date("2026-07-20", now=NOW) is None


def test_parse_naive_date_is_assumed_utc():
    assert parse_date("2026-07-20") == datetime(2026, 7, 20, tzinfo=timezone.utc)


def test_parse_date_converts_to_utc():
    assert parse_date("2026-07-20T10:00:00+05:30") == datetime(
        2026, 7, 20, 4, 30, tzinfo=timezone.utc
    )


@pytest.mark.parametrize("value", [None, "", "   ", "not a date"])
def test_unparseable_dates_return_none(value):
    assert parse_date(value) is None


def test_to_utc_leaves_aware_datetimes_equivalent():
    aware = datetime(2026, 7, 20, tzinfo=timezone.utc)
    assert to_utc(aware) == aware


def test_from_struct_time():
    struct = time.struct_time((2026, 7, 20, 10, 0, 0, 0, 201, 0))
    assert from_struct_time(struct) == datetime(2026, 7, 20, 10, 0, tzinfo=timezone.utc)
    assert from_struct_time(None) is None
