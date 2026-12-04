from dataclasses import replace

from velo.config import network_folder
from velo.dashboard import render, with_change
from velo.gbfs import download_rare_feeds
from velo.status import load_current


def test_with_change():
    assert with_change(5, 3) == "5 (+2)"
    assert with_change(5, None) == 5
    assert with_change("-", 3) == "-"


def test_render_contains_every_part(config):
    download_rare_feeds(config["network"]["gbfs_url"], network_folder(config))
    name, snapshot, stations = load_current(config)
    before = replace(snapshot.statuses[0], bikes=1, docks=19)
    screen = render(name, snapshot, stations, {"42": before}, ["42"], config, 42, "")
    assert "prochaine mise à jour dans 42 s" in screen
    assert "en service 3 / 4" in screen
    assert "3 (+2)" in screen and "17 (-2)" in screen
    assert "Hors service (1)" in screen


def test_render_shows_network_error(config):
    download_rare_feeds(config["network"]["gbfs_url"], network_folder(config))
    name, snapshot, stations = load_current(config)
    screen = render(name, snapshot, stations, {}, [], config, 10, "délai dépassé")
    assert "Erreur réseau : délai dépassé" in screen
    assert "Aucun favori." in screen