import argparse
from datetime import date, datetime, timedelta, timezone

import pytest

from velo.errors import VeloError
from velo.history import split_periods
from velo.models import Snapshot, StationStatus
from velo.query import build_rows, compute
from velo.selection import Selection, parse_days, parse_hours, select

TZ = timezone(timedelta(hours=1))


def snap(moment, bikes):
    status = StationStatus("43", bikes, 10 - bikes, True, True, True, moment)
    return Snapshot(moment, [status])


def periods_fixture():
    monday = datetime(2026, 11, 16, 7, 0, tzinfo=TZ)
    saturday = datetime(2026, 11, 21, 7, 0, tzinfo=TZ)
    snapshots = [snap(monday + timedelta(minutes=30 * i), i % 2) for i in range(4)]
    snapshots += [snap(saturday, 5)]
    return split_periods(snapshots, timedelta(minutes=90))


def test_parse_days():
    assert parse_days(["weekdays"]) == {0, 1, 2, 3, 4}
    assert parse_days(["samedi", "dimanche"]) == {5, 6}
    assert parse_days(None) is None
    with pytest.raises(VeloError):
        parse_days(["funday"])


def test_parse_hours():
    assert parse_hours("7-9") == (7, 9)
    with pytest.raises(VeloError):
        parse_hours("9-7")


def test_select_by_days_and_hours():
    periods = periods_fixture()
    selection = Selection(weekdays={0}, hours=(7, 8))
    chosen = select(periods, selection)
    assert [n for n, _ in chosen] == [1, 1]


def test_unknown_period_is_an_error():
    with pytest.raises(VeloError, match="inconnue"):
        select(periods_fixture(), Selection(periods=[9]))


def test_empty_rate_and_average():
    selected = select(periods_fixture(), Selection(day=date(2026, 11, 16)))
    groups = compute(selected, None, None)
    group = groups[(0, "réseau")]
    assert group.value("empty_rate") == 0.5
    assert group.value("avg_bikes") == 0.5


def test_rows_sorted_and_limited():
    selected = select(periods_fixture(), Selection())
    groups = compute(selected, "day", None)
    args = argparse.Namespace(by="day", top=1, metric=["avg_bikes"])
    rows = build_rows(groups, args, {})
    assert rows == [["21/11/2026", "5.0", 1]]