"""Commande velo query : métriques calculées sur l'historique."""

import argparse
import logging
from dataclasses import dataclass, field
from datetime import datetime

from velo.config import Config, network_folder
from velo.display import table
from velo.errors import VeloError
from velo.gbfs import load_stations
from velo.history import format_periods, load_periods
from velo.models import Snapshot, Station, StationStatus
from velo.selection import WEEKDAYS, select, selection_from_args
from velo.states import is_empty, is_full, is_out_of_service

logger = logging.getLogger(__name__)

TITLES = {"station": "Station", "hour": "Heure", "weekday": "Jour", "day": "Date"}

GroupKey = tuple[object, str]


@dataclass
class Accumulator:
    """Sommes nécessaires au calcul des métriques d'un groupe."""

    observations: int = 0
    bikes: int = 0
    docks: int = 0
    empty: int = 0
    full: int = 0
    moments: set[datetime] = field(default_factory=set)

    def add(self, moment: datetime, status: StationStatus) -> None:
        """Ajoute l'état d'une station à un instant donné."""
        self.observations += 1
        self.bikes += status.bikes
        self.docks += status.docks
        self.empty += is_empty(status)
        self.full += is_full(status)
        self.moments.add(moment)

    def value(self, metric: str) -> float:
        """Valeur d'une métrique pour ce groupe."""
        totals = {
            "avg_bikes": self.bikes,
            "avg_docks": self.docks,
            "empty_rate": self.empty,
            "full_rate": self.full,
        }
        return totals[metric] / self.observations


def group_key(by: str | None, moment: datetime, status: StationStatus) -> GroupKey:
    """Clé du groupe : (valeur de tri, libellé affiché)."""
    if by == "station":
        return (len(status.station_id), status.station_id), status.station_id
    if by == "hour":
        return moment.hour, f"{moment.hour:02d} h"
    if by == "weekday":
        return moment.weekday(), WEEKDAYS[moment.weekday()]
    if by == "day":
        return moment.date(), f"{moment:%d/%m/%Y}"
    return 0, "réseau"


def compute(
    selected: list[tuple[int, Snapshot]], by: str | None, station: str | None
) -> dict[GroupKey, Accumulator]:
    """Regroupe les états retenus ; les stations hors service ne sont pas comptées."""
    groups: dict[GroupKey, Accumulator] = {}
    for _, snapshot in selected:
        for status in snapshot.statuses:
            if station is not None and status.station_id != station:
                continue
            if is_out_of_service(status):
                continue
            key = group_key(by, snapshot.last_updated, status)
            groups.setdefault(key, Accumulator()).add(snapshot.last_updated, status)
    return groups


def format_value(metric: str, value: float) -> str:
    """Pourcentage pour les taux, une décimale pour les moyennes."""
    return f"{value * 100:.0f} %" if metric.endswith("_rate") else f"{value:.1f}"


def build_rows(
    groups: dict[GroupKey, Accumulator],
    args: argparse.Namespace,
    stations: dict[str, Station],
) -> list[list[object]]:
    """Lignes du résultat, triées puis limitées par --top."""
    keys = list(groups)
    if args.by in (None, "station") or args.top:
        keys.sort(key=lambda k: groups[k].value(args.metric[0]), reverse=True)
    else:
        keys.sort()
    if args.top:
        keys = keys[: args.top]
    rows: list[list[object]] = []
    for key in keys:
        text = key[1]
        if args.by == "station" and text in stations:
            text = f"{text} {stations[text].name}"
        values = [format_value(m, groups[key].value(m)) for m in args.metric]
        rows.append([text, *values, len(groups[key].moments)])
    return rows


def run(args: argparse.Namespace, config: Config) -> int:
    """Exécute la requête et affiche le résultat."""
    if args.top is not None and args.top < 1:
        raise VeloError("--top doit être supérieur ou égal à 1")
    selection = selection_from_args(args)
    periods = load_periods(config)
    selected = select(periods, selection)
    groups = compute(selected, args.by, args.station)
    if not groups:
        print("Périodes disponibles :")
        print(format_periods(periods) if periods else "aucune (lancez 'velo collect')")
        raise VeloError("aucune donnée pour la sélection demandée")
    numbers = sorted({number for number, _ in selected})
    used = {moment for group in groups.values() for moment in group.moments}
    print(f"Données : périodes {', '.join(map(str, numbers))} - {len(used)} relevés")
    if len(numbers) > 1:
        logger.warning("la sélection comporte des interruptions.")
    stations = load_stations(network_folder(config)) if args.by == "station" else {}
    headers = [TITLES.get(args.by, "Réseau"), *args.metric, "Relevés"]
    right = set(range(1, len(headers)))
    print()
    print(table(headers, build_rows(groups, args, stations), right=right))
    return 0