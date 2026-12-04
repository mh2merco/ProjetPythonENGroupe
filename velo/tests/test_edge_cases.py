import argparse
from datetime import datetime, timedelta

from velo.collect import run
from velo.config import network_folder
from velo.history import load_periods
from velo.models import Snapshot, StationStatus
from velo.storage import append_snapshot

TZ = datetime.now().astimezone().tzinfo


def save(config, moment):
    status = StationStatus("42", 3, 17, True, True, True, moment)
    append_snapshot(network_folder(config) / "history", Snapshot(moment, [status]))


def test_period_across_midnight_spans_two_files(config):
    start = datetime(2026, 11, 20, 23, 50, tzinfo=TZ)
    for i in range(10):
        save(config, start + timedelta(minutes=2 * i))
    periods = load_periods(config)
    assert len(periods) == 1
    assert periods[0].start.day == 20 and periods[0].end.day == 21


def test_one_file_can_hold_several_periods(config):
    save(config, datetime(2026, 11, 18, 7, 0, tzinfo=TZ))
    save(config, datetime(2026, 11, 18, 18, 0, tzinfo=TZ))
    assert len(load_periods(config)) == 2


def test_network_error_does_not_stop_collect(config, fake_api, monkeypatch, capsys):
    del fake_api["https://exemple.test/station_status.json"]
    pauses = []

    def fake_sleep(seconds):
        pauses.append(seconds)
        if len(pauses) == 3:
            raise KeyboardInterrupt

    monkeypatch.setattr("velo.collect.time.sleep", fake_sleep)
    args = argparse.Namespace(interval=60, duration=None, until=None, once=False)
    assert run(args, config) == 0
    assert len(pauses) == 3
    assert "aucun relevé" in capsys.readouterr().out