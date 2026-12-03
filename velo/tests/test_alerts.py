from velo.alerts import compute_alerts, format_alerts
from velo.config import network_folder
from velo.gbfs import download_rare_feeds
from velo.status import load_current


def current(config):
    download_rare_feeds(config["network"]["gbfs_url"], network_folder(config))
    _, snapshot, stations = load_current(config)
    return snapshot, stations


def test_each_station_in_one_category(config):
    snapshot, stations = current(config)
    alerts = compute_alerts(snapshot, stations, low_bikes=5, low_docks=2)
    assert [st.station_id for st, _ in alerts.out_of_service] == ["61"]
    assert [st.station_id for st, _ in alerts.low_bikes] == ["42", "43"]
    assert [st.station_id for st, _ in alerts.low_docks] == ["44"]
    assert alerts.count() == 4


def test_format(config):
    snapshot, stations = current(config)
    text = format_alerts(compute_alerts(snapshot, stations, 2, 2))
    assert "Hors service (1)" in text
    assert "43 Gare Lille Flandres (0)" in text
    assert "44 Gare Lille Europe (0 pl.)" in text


def test_no_alert(config):
    snapshot, stations = current(config)
    text = format_alerts(compute_alerts(snapshot, {}, 2, 2))
    assert text.startswith("Aucune alerte")