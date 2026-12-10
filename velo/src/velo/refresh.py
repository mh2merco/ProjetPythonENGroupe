"""Commande velo refresh et contrôle de l'âge des données de référence."""

import argparse
import logging
from datetime import datetime, timedelta

from velo.config import Config, network_folder
from velo.gbfs import RARE_FEEDS, download_rare_feeds

logger = logging.getLogger(__name__)


def run(args: argparse.Namespace, config: Config) -> int:
    """Retélécharge les trois fichiers qui changent rarement."""
    folder = network_folder(config)
    count = download_rare_feeds(config["network"]["gbfs_url"], folder)
    now = datetime.now()
    name = config["network"]["name"]
    print(f"{name} mis à jour le {now:%d/%m/%Y à %H:%M} : {count} stations")
    return 0


def warn_if_outdated(config: Config) -> None:
    """Avertit si un fichier de référence date de plus de refresh.max_age_days."""
    folder = network_folder(config)
    limit = datetime.now() - timedelta(days=config["refresh"]["max_age_days"])
    for name in RARE_FEEDS:
        path = folder / f"{name}.json"
        if path.exists() and datetime.fromtimestamp(path.stat().st_mtime) < limit:
            logger.warning("données de référence anciennes : lancez 'velo refresh'")
            return
