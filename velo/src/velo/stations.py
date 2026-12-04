"""Commande velo station : lister les stations et les chercher par leur nom."""

import argparse
import re
import unicodedata

from velo.config import Config, network_folder
from velo.display import table
from velo.errors import VeloError
from velo.gbfs import load_stations
from velo.models import Station


def normalize(text: str) -> str:
    """Minuscules, sans accents ni ponctuation : « Rihour-Hôtel » -> « rihour hotel »."""
    decomposed = unicodedata.normalize("NFD", text.lower())
    letters = "".join(c for c in decomposed if unicodedata.category(c) != "Mn")
    return re.sub(r"[^a-z0-9]+", " ", letters).strip()


def sort_key(station: Station) -> tuple[int, str]:
    """Tri naturel des identifiants : 9 avant 10."""
    return len(station.station_id), station.station_id


def search(stations: dict[str, Station], text: str) -> list[Station]:
    """Stations dont le nom contient un mot commençant par chaque mot du texte."""
    words = normalize(text).split()
    if not words:
        raise VeloError("texte de recherche vide")
    patterns = [re.compile(r"\b" + re.escape(word)) for word in words]
    found = [
        station
        for station in stations.values()
        if all(pattern.search(normalize(station.name)) for pattern in patterns)
    ]
    return sorted(found, key=sort_key)


def run(args: argparse.Namespace, config: Config) -> int:
    """Exécute velo station list ou velo station search <texte>."""
    stations = load_stations(network_folder(config))
    if args.action == "list":
        found = sorted(stations.values(), key=sort_key)
    else:
        found = search(stations, args.text)
        if not found:
            print(f"Aucune station ne correspond à « {args.text} »")
            return 0
    print(table(["ID", "Station"], [[s.station_id, s.name] for s in found]))
    return 0
