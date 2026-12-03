"""Lecture de l'historique, découpage en périodes et commande velo history."""

import argparse
import csv
import logging
from dataclasses import dataclass
from datetime import date, datetime, timedelta
from pathlib import Path

from velo.config import Config, network_folder
from velo.display import table
from velo.models import Snapshot, StationStatus

logger = logging.getLogger(__name__)

GAP_FACTOR = 3


@dataclass(frozen=True)
class Period:
    """Suite de relevés enregistrés sans interruption."""

    number: int
    snapshots: list[Snapshot]

    @property
    def start(self) -> datetime:
        """Date du premier relevé."""
        return self.snapshots[0].last_updated

    @property
    def end(self) -> datetime:
        """Date du dernier relevé."""
        return self.snapshots[-1].last_updated


def parse_bool(text: str) -> bool:
    """Convertit « true » ou « false » en booléen, sinon erreur."""
    if text not in ("true", "false"):
        raise ValueError(f"booléen invalide : {text!r}")
    return text == "true"


def parse_row(row: dict[str, str]) -> tuple[datetime, StationStatus]:
    """Convertit une ligne CSV en (date du relevé, état de la station)."""
    if not row["station_id"]:
        raise ValueError("station_id vide")
    status = StationStatus(
        station_id=row["station_id"],
        bikes=int(row["bikes"]),
        docks=int(row["docks"]),
        is_installed=parse_bool(row["is_installed"]),
        is_renting=parse_bool(row["is_renting"]),
        is_returning=parse_bool(row["is_returning"]),
        last_reported=datetime.fromisoformat(row["last_reported"]),
    )
    return datetime.fromisoformat(row["timestamp"]), status


def read_snapshots(folder: Path) -> list[Snapshot]:
    """Lit tous les CSV et renvoie les relevés triés ; les lignes invalides sont ignorées."""
    grouped: dict[datetime, list[StationStatus]] = {}
    for path in sorted(folder.glob("*.csv")):
        try:
            date.fromisoformat(path.stem)
        except ValueError:
            logger.warning("fichier ignoré (nom inattendu) : %s", path.name)
            continue
        with path.open(encoding="utf-8", newline="") as handle:
            for number, row in enumerate(csv.DictReader(handle), start=2):
                try:
                    moment, status = parse_row(row)
                except (KeyError, TypeError, ValueError):
                    logger.warning("%s, ligne %d invalide : ignorée", path.name, number)
                    continue
                grouped.setdefault(moment, []).append(status)
    return [Snapshot(moment, grouped[moment]) for moment in sorted(grouped)]


def split_periods(snapshots: list[Snapshot], max_gap: timedelta) -> list[Period]:
    """Découpe les relevés en périodes : un écart >= max_gap coupe la période."""
    groups: list[list[Snapshot]] = []
    for snapshot in snapshots:
        if groups and snapshot.last_updated - groups[-1][-1].last_updated < max_gap:
            groups[-1].append(snapshot)
        else:
            groups.append([snapshot])
    return [Period(number, group) for number, group in enumerate(groups, start=1)]


def load_periods(config: Config) -> list[Period]:
    """Toutes les périodes du réseau, numérotées de la plus ancienne à la plus récente."""
    snapshots = read_snapshots(network_folder(config) / "history")
    max_gap = timedelta(seconds=GAP_FACTOR * config["collect"]["interval_seconds"])
    return split_periods(snapshots, max_gap)


def format_duration(delta: timedelta) -> str:
    """Durée au format « 3 h 05 »."""
    minutes = int(delta.total_seconds() // 60)
    return f"{minutes // 60} h {minutes % 60:02d}"


def format_periods(periods: list[Period]) -> str:
    """Tableau des périodes, réutilisé par velo query."""
    rows: list[list[object]] = [
        [
            p.number,
            f"{p.start:%d/%m/%Y %H:%M}",
            f"{p.end:%d/%m/%Y %H:%M}",
            format_duration(p.end - p.start),
            len(p.snapshots),
        ]
        for p in periods
    ]
    return table(["#", "Début", "Fin", "Durée", "Relevés"], rows, right={4})


def run(args: argparse.Namespace, config: Config) -> int:
    """Affiche les périodes enregistrées, éventuellement entre deux dates."""
    periods = load_periods(config)
    if args.date_from:
        periods = [p for p in periods if p.end.date() >= args.date_from]
    if args.date_to:
        periods = [p for p in periods if p.start.date() <= args.date_to]
    if not periods:
        print("Aucun historique trouvé. Lancez 'velo collect' pour en enregistrer un.")
        return 0
    total = sum(len(p.snapshots) for p in periods)
    name = config["network"]["name"]
    print(f"Historique {name} : {len(periods)} période(s), {total} relevé(s)\n")
    print(format_periods(periods))
    return 0