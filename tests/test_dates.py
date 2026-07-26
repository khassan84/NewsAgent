import time
from datetime import datetime, timezone

import pytest

from newsagent.dates import from_struct_time, parse_date, to_utc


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
