"""Commande velo dashboard : tableau de bord mis à jour en temps réel."""

import argparse
import logging
import time

from velo.alerts import compute_alerts, format_alerts
from velo.config import Config, check_minimum, network_folder, resolve
from rich.live import Live
from rich.text import Text
from velo.display import table
from velo.errors import VeloError
from velo.favorites import HEADERS, favorite_rows, load_favorites
from velo.gbfs import fetch_snapshot
from velo.models import Snapshot, Station, StationStatus
from velo.status import format_summary, load_current, summarize

logger = logging.getLogger(__name__)


def with_change(value: object, before: int | None) -> object:
    """Ajoute l'évolution depuis la mise à jour précédente : « 5 (+2) »."""
    if before is None or not isinstance(value, int):
        return value
    return f"{value} ({value - before:+d})"


def render(
    name: str,
    snapshot: Snapshot,
    stations: dict[str, Station],
    previous: dict[str, StationStatus],
    favorites: list[str],
    config: Config,
    remaining: float,
    error: str,
) -> str:
    """Construit tout l'écran du tableau de bord sous forme de texte."""
    low_bikes = config["alerts"]["low_bikes"]
    low_docks = config["alerts"]["low_docks"]
    lines = [
        f"{name} - données du {snapshot.last_updated:%d/%m/%Y à %H:%M:%S}"
        f"   prochaine mise à jour dans {remaining:.0f} s"
    ]
    if error:
        lines.append(f"Erreur réseau : {error} (dernières données conservées)")
    lines += ["", format_summary(summarize(name, snapshot, stations)), "", "FAVORIS"]
    rows = favorite_rows(favorites, stations, snapshot, low_bikes, low_docks)
    for row in rows:
        before = previous.get(str(row[0]))
        row[2] = with_change(row[2], before.bikes if before else None)
        row[3] = with_change(row[3], before.docks if before else None)
    lines.append(table(HEADERS, rows, right={2, 3}) if rows else "Aucun favori.")
    alerts = compute_alerts(snapshot, stations, low_bikes, low_docks)
    lines += ["", "ALERTES", format_alerts(alerts), "", "Ctrl+C pour quitter"]
    return "\n".join(lines)


def run(args: argparse.Namespace, config: Config) -> int:
    """Affiche le tableau de bord jusqu'à Ctrl+C."""
    interval = resolve(args.refresh, config, "dashboard", "refresh_seconds")
    check_minimum(interval, 60, "--refresh")
    name, snapshot, stations = load_current(config)
    favorites = load_favorites(network_folder(config))
    previous: dict[str, StationStatus] = {}
    error = ""
    try:
        with Live(screen=True, auto_refresh=False) as live:
            while True:
                next_update = time.monotonic() + interval
                while (remaining := next_update - time.monotonic()) > 0:
                    screen = render(
                        name, snapshot, stations, previous, favorites, config, remaining, error
                    )
                    live.update(Text(screen), refresh=True)
                    time.sleep(min(1.0, remaining))
                try:
                    new_snapshot = fetch_snapshot(config["network"]["gbfs_url"])
                except VeloError as exc:
                    logger.info("Tableau de bord : %s", exc)
                    error = str(exc)
                    continue
                previous = {status.station_id: status for status in snapshot.statuses}
                snapshot = new_snapshot
                error = ""
    except KeyboardInterrupt:
        print("\nTableau de bord fermé.")
    return 0