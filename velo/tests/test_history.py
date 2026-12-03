from datetime import datetime, timedelta, timezone

from velo.history import format_duration, read_snapshots, split_periods
from velo.models import Snapshot

TZ = timezone(timedelta(hours=1))
HEADER = "timestamp,station_id,bikes,docks,is_installed,is_renting,is_returning,last_reported"


def line(moment, station="42", bikes="3"):
    stamp = moment.isoformat()
    return f"{stamp},{station},{bikes},17,true,true,true,{stamp}"


def test_periods_are_cut_by_large_gaps():
    start = datetime(2026, 11, 18, 7, 0, tzinfo=TZ)
    moments = [start + timedelta(minutes=2 * i) for i in range(5)]
    moments.append(start + timedelta(hours=5))
    snapshots = [Snapshot(m, []) for m in moments]
    periods = split_periods(snapshots, timedelta(minutes=6))
    assert [len(p.snapshots) for p in periods] == [5, 1]
    assert [p.number for p in periods] == [1, 2]
    assert format_duration(periods[0].end - periods[0].start) == "0 h 08"


def test_invalid_lines_are_skipped(tmp_path, caplog):
    moment = datetime(2026, 11, 18, 8, 14, tzinfo=TZ)
    rows = [HEADER, line(moment), line(moment, "43", "abc"), "n'importe quoi"]
    (tmp_path / "2026-11-18.csv").write_text("\n".join(rows), encoding="utf-8")
    snapshots = read_snapshots(tmp_path)
    assert len(snapshots) == 1
    assert [s.station_id for s in snapshots[0].statuses] == ["42"]
    assert "ligne 3 invalide" in caplog.text