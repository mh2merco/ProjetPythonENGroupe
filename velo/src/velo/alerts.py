"""Commande velo alerts : stations hors service, vides ou pleines."""

import argparse
import textwrap
from dataclasses import dataclass, field

from velo.config import Config, check_minimum, resolve
from velo.models import Snapshot, Station, StationStatus
from velo.states import is_almost_empty, is_almost_full, is_out_of_service
from velo.status import load_current

Entry = tuple[Station, StationStatus]


@dataclass
class Alerts:
    """Stations à signaler, rangées par type d'alerte."""

    out_of_service: list[Entry] = field(default_factory=list)
    low_bikes: list[Entry] = field(default_factory=list)
    low_docks: list[Entry] = field(default_factory=list)

    def count(self) -> int:
        """Nombre total d'alertes."""
        return len(self.out_of_service) + len(self.low_bikes) + len(self.low_docks)


def compute_alerts(
    snapshot: Snapshot, stations: dict[str, Station], low_bikes: int, low_docks: int
) -> Alerts:
    """Classe chaque station dans au plus une catégorie d'alerte."""
    alerts = Alerts()
    statuses = sorted(snapshot.statuses, key=lambda s: (len(s.station_id), s.station_id))
    for status in statuses:
        station = stations.get(status.station_id)
        if station is None:
            continue
        if is_out_of_service(status):
            alerts.out_of_service.append((station, status))
        elif is_almost_empty(status, low_bikes):
            alerts.low_bikes.append((station, status))
        elif is_almost_full(status, low_docks):
            alerts.low_docks.append((station, status))
    return alerts


def format_alerts(alerts: Alerts) -> str:
    """Texte des alertes, réutilisé par le tableau de bord."""
    if alerts.count() == 0:
        return "Aucune alerte : toutes les stations fonctionnent normalement."
    out = [f"{st.station_id} {st.name}" for st, _ in alerts.out_of_service]
    low = [f"{st.station_id} {st.name} ({s.bikes})" for st, s in alerts.low_bikes]
    full = [f"{st.station_id} {st.name} ({s.docks} pl.)" for st, s in alerts.low_docks]
    groups = [("Hors service", out), ("Vide ou presque", low), ("Pleine ou presque", full)]
    wrapper = textwrap.TextWrapper(width=100, subsequent_indent=" " * 24)
    lines = []
    for title, items in groups:
        if items:
            wrapper.initial_indent = f"{title} ({len(items)})".ljust(24)
            lines.append(wrapper.fill(", ".join(items)))
    return "\n".join(lines)


def run(args: argparse.Namespace, config: Config) -> int:
    """Affiche toutes les alertes du réseau."""
    low_bikes = resolve(args.low_bikes, config, "alerts", "low_bikes")
    low_docks = resolve(args.low_docks, config, "alerts", "low_docks")
    check_minimum(low_bikes, 0, "--low-bikes")
    check_minimum(low_docks, 0, "--low-docks")
    name, snapshot, stations = load_current(config)
    print(f"{name} - alertes du {snapshot.last_updated:%d/%m/%Y à %H:%M}")
    print(format_alerts(compute_alerts(snapshot, stations, low_bikes, low_docks)))
    return 0