import pytest

from velo.errors import VeloError
from velo.models import Station
from velo.stations import normalize, search

STATIONS = {
    sid: Station(sid, name, 50.6, 3.0, 20)
    for sid, name in [
        ("43", "Gare Lille Flandres"),
        ("44", "Gare Lille Europe"),
        ("12", "Solférino"),
        ("9", "Rihour-Hôtel de Ville"),
        ("100", "Bagatelle"),
    ]
}


def test_normalize():
    assert normalize("Rihour-Hôtel de Ville") == "rihour hotel de ville"


def test_search_is_case_and_accent_insensitive():
    assert [s.station_id for s in search(STATIONS, "SOLFERINO")] == ["12"]
    assert [s.station_id for s in search(STATIONS, "hôtel")] == ["9"]


def test_search_partial_words_in_any_order():
    assert [s.station_id for s in search(STATIONS, "gare")] == ["43", "44"]
    assert [s.station_id for s in search(STATIONS, "europe gar")] == ["44"]


def test_search_matches_word_starts_only():
    assert search(STATIONS, "telle") == []


def test_empty_search_is_an_error():
    with pytest.raises(VeloError):
        search(STATIONS, " - ")
