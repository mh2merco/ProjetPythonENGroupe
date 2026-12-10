"""Sélection des relevés de l'historique pour velo query."""

import argparse
import re
from dataclasses import dataclass
from datetime import date, datetime

from velo.errors import VeloError
from velo.history import Period
from velo.models import Snapshot

WEEKDAYS = ["lundi", "mardi", "mercredi", "jeudi", "vendredi", "samedi", "dimanche"]
GROUPS = {"weekdays": {0, 1, 2, 3, 4}, "weekend": {5, 6}}


@dataclass(frozen=True)
class Selection:
    """Critères de sélection ; None signifie « pas de filtre »."""

    day: date | None = None
    start: datetime | None = None
    end: datetime | None = None
    periods: list[int] | None = None
    weekdays: set[int] | None = None
    hours: tuple[int, int] | None = None

    def matches(self, moment: datetime) -> bool:
        """Vrai si un relevé pris à cette date respecte tous les critères."""
        if self.day is not None and moment.date() != self.day:
            return False
        if self.start is not None and moment < self.start:
            return False
        if self.end is not None and moment > self.end:
            return False
        if self.weekdays is not None and moment.weekday() not in self.weekdays:
            return False
        if self.hours is not None and not self.hours[0] <= moment.hour < self.hours[1]:
            return False
        return True


def parse_days(values: list[str] | None) -> set[int] | None:
    """Convertit weekdays, weekend ou des noms de jours en numéros (lundi = 0)."""
    if not values:
        return None
    days: set[int] = set()
    for word in " ".join(values).lower().replace(",", " ").split():
        if word in GROUPS:
            days |= GROUPS[word]
        elif word in WEEKDAYS:
            days.add(WEEKDAYS.index(word))
        else:
            raise VeloError(f"--days : jour inconnu '{word}' (weekdays, weekend, lundi...)")
    return days


def parse_hours(text: str | None) -> tuple[int, int] | None:
    """Convertit « 7-9 » en (7, 9) : de 7 h 00 inclus à 9 h 00 exclu."""
    if text is None:
        return None
    match = re.fullmatch(r"(\d{1,2})-(\d{1,2})", text.strip())
    if not match:
        raise VeloError("--hours : format attendu DEBUT-FIN, par exemple 7-9")
    start, end = int(match.group(1)), int(match.group(2))
    if not 0 <= start < end <= 24:
        raise VeloError("--hours : il faut 0 <= début < fin <= 24")
    return start, end


def selection_from_args(args: argparse.Namespace) -> Selection:
    """Construit la sélection à partir des options de la commande."""
    return Selection(
        day=args.date,
        start=args.date_from,
        end=args.date_to,
        periods=args.period,
        weekdays=parse_days(args.days),
        hours=parse_hours(args.hours),
    )


def select(periods: list[Period], selection: Selection) -> list[tuple[int, Snapshot]]:
    """Relevés retenus, chacun avec le numéro de sa période."""
    if selection.periods:
        unknown = set(selection.periods) - {p.number for p in periods}
        if unknown:
            raise VeloError(f"période(s) inconnue(s) : {sorted(unknown)} (voir 'velo history')")
    chosen: list[tuple[int, Snapshot]] = []
    for period in periods:
        if selection.periods and period.number not in selection.periods:
            continue
        for snapshot in period.snapshots:
            if selection.matches(snapshot.last_updated):
                chosen.append((period.number, snapshot))
    return chosen