# Vélo — mode d'emploi

**Vélo** est un outil qui s'utilise dans un terminal. Il donne l'état des vélos V'Lille de
Lille en temps réel, garde vos stations préférées, signale les stations vides ou pleines,
et enregistre l'état du réseau au fil du temps pour répondre à des questions comme
« quelles stations sont souvent vides le matin ? ».

Projet réalisé par Ndir, Arrdo, Fall et Barro — ISEN Lille, Langage Interprété 2026-2027.

---

## Sommaire

1. [Installer l'outil](#1-installer-loutil)
2. [Préparer l'outil (une seule fois)](#2-préparer-loutil-une-seule-fois)
3. [Voir l'état du réseau maintenant](#3-voir-létat-du-réseau-maintenant)
4. [Trouver une station](#4-trouver-une-station)
5. [Gérer ses stations favorites](#5-gérer-ses-stations-favorites)
6. [Voir les stations à problème](#6-voir-les-stations-à-problème)
7. [Le tableau de bord](#7-le-tableau-de-bord)
8. [Enregistrer l'historique](#8-enregistrer-lhistorique)
9. [Voir ce qui a été enregistré](#9-voir-ce-qui-a-été-enregistré)
10. [Analyser l'historique](#10-analyser-lhistorique)
11. [Modifier les réglages](#11-modifier-les-réglages)
12. [En cas de problème](#12-en-cas-de-problème)
13. [Résumé de toutes les commandes](#13-résumé-de-toutes-les-commandes)
14. [Choix faits par le groupe](#14-choix-faits-par-le-groupe)
15. [Pour les développeurs](#15-pour-les-développeurs)

---

## 1. Installer l'outil

Ouvrez un terminal, puis tapez les commandes suivantes, une ligne à la fois.

**Étape 1 — Installer `uv`** (l'outil qui installe les programmes Python)

- Linux ou macOS :
  ```
  curl -LsSf https://astral.sh/uv/install.sh | sh
  ```
- Windows (PowerShell) :
  ```
  powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"
  ```

Fermez puis rouvrez le terminal. Vérifiez que `uv` est installé :
```
uv --version
```
Un numéro de version doit s'afficher, par exemple `uv 0.13.12`.

**Étape 2 — Télécharger le projet**
```
git clone https://github.com/mh2merco/ProjetPythonENGroupe.git
cd ProjetPythonENGroupe/velo
```

**Étape 3 — Installer la commande `velo`**
```
uv tool install .
```
Vérifiez que tout marche :
```
velo --help
```
La liste des commandes doit s'afficher.

> Si le terminal répond `velo: command not found`, tapez `uv tool update-shell`, fermez et
> rouvrez le terminal, puis réessayez.

---

## 2. Préparer l'outil (une seule fois)

```
velo init
```
Résultat attendu :
```
Configuration créée : /home/vous/.config/velo/config.yaml
Dossier de données créé : /home/vous/.local/share/velo/vlille
Connexion à V'Lille : OK (268 stations)
```
Cette commande crée le fichier de réglages, le dossier où l'outil range ses données, et
télécharge la liste des stations.

- Relancer `velo init` ne casse rien : vos réglages sont conservés.
- Pour remettre les réglages à zéro : `velo init --force`

**Mettre à jour la liste des stations** (à faire de temps en temps, par exemple une fois par
semaine, ou quand l'outil vous le demande) :
```
velo refresh
```
Résultat :
```
V'Lille mis à jour le 10/12/2026 à 08:46 : 268 stations
```

---

## 3. Voir l'état du réseau maintenant

```
velo status
```
Résultat :
```
V'Lille - données du 10/12/2026 à 07:20

Stations   en service 263 / 268   hors service 4
           vides 14   pleines 6
Vélos      disponibles 1984   places libres 3097
           taux de remplissage 39 %
```

---

## 4. Trouver une station

Chaque station a un **numéro (ID)**. Il sert pour les favoris et les analyses.

**Chercher une station par son nom :**
```
velo station search gare
```
Résultat :
```
ID    Station
25    Gare Lille Flandres
82    Gare Lille Europe
97    La Madeleine Gare
```
Astuces :
- les majuscules et les accents ne comptent pas : `velo station search REPUBLIQUE` ;
- on peut taper le début des mots, dans n'importe quel ordre : `velo station search "europe gar"` ;
- s'il y a plusieurs mots, mettez-les entre guillemets.

**Voir toutes les stations :**
```
velo station list
```

---

## 5. Gérer ses stations favorites

Vous pouvez suivre jusqu'à **10 stations**.

**Ajouter une station** (avec son numéro, trouvé à l'étape 4) :
```
velo favorites add 25
```

**Voir ses favoris :**
```
velo favorites
```
Résultat :
```
ID   Station               Vélos   Places
25   Gare Lille Flandres       0      40   vide
43   Theatre Sebastopol        1      31   presque vide
```

**Retirer une station :**
```
velo favorites remove 25
```

Messages possibles : la station n'existe pas, elle est déjà en favori, ou vous avez déjà
10 favoris. Chaque fois, l'outil explique quoi faire.

---

## 6. Voir les stations à problème

```
velo alerts
```
Résultat :
```
V'Lille - alertes du 10/12/2026 à 07:20
Hors service (4)        180 Square Jean Monnet, 224 Centre Nautique, ...
Vide ou presque (53)    5 Massena (0), 8 Place Richebe (0), ...
Pleine ou presque (12)  18 Voltaire (0 pl.), 19 Rue Royale (0 pl.), ...
```
Le nombre entre parenthèses donne les vélos restants, ou les places restantes (« pl. »).

Par défaut, une station est « presque vide » à 2 vélos ou moins, et « presque pleine » à
2 places ou moins. Pour changer ces seuils pour une seule fois :
```
velo alerts --low-bikes 5
velo alerts --low-docks 3
velo alerts --low-bikes 5 --low-docks 3
```

---

## 7. Le tableau de bord

Un écran qui regroupe le résumé, vos favoris et les alertes, et qui se met à jour tout seul :
```
velo dashboard
```
- Un compte à rebours indique la prochaine mise à jour (toutes les 60 secondes).
- À côté de vos favoris, l'évolution s'affiche : `3 (+2)` veut dire 3 vélos, soit 2 de plus
  qu'à la mise à jour précédente.
- Si Internet coupe, l'écran le signale et garde les dernières données.
- **Pour quitter : appuyez sur Ctrl+C.**

Pour mettre à jour toutes les 2 minutes :
```
velo dashboard --refresh 120
```

---

## 8. Enregistrer l'historique

L'API V'Lille ne donne que l'état actuel. Pour étudier le passé, il faut **enregistrer
l'état du réseau régulièrement**. Laissez le terminal ouvert pendant l'enregistrement.

| Ce que vous voulez | Commande |
|---|---|
| Enregistrer jusqu'à ce que vous appuyiez sur Ctrl+C | `velo collect` |
| Enregistrer pendant 3 heures | `velo collect --duration 3h` |
| Enregistrer pendant 45 minutes | `velo collect --duration 45m` |
| Enregistrer pendant 1 h 30 | `velo collect --duration 1h30m` |
| Enregistrer jusqu'à une heure précise | `velo collect --until "2026-12-11 09:00"` |
| Faire un seul relevé | `velo collect --once` |
| Changer l'intervalle (ici 5 minutes) | `velo collect --interval 300 --duration 2h` |

Par défaut, un relevé est fait toutes les 2 minutes. L'intervalle ne peut pas descendre
sous 60 secondes. On ne peut donner qu'**une seule** des options `--duration`, `--until`
et `--once`.

Pendant l'enregistrement :
```
Relevé n°1 : données de 07:20:03 enregistrées
Relevé n°2 : données de 07:22:03 enregistrées
```
À la fin (ou après Ctrl+C), un bilan s'affiche :
```
Bilan : 2 relevé(s), début 10/12/2026 07:20:03, fin 10/12/2026 07:22:03
```

> Conseil : pour des analyses intéressantes, enregistrez plusieurs matins et plusieurs
> soirs, en semaine et le week-end.

---

## 9. Voir ce qui a été enregistré

```
velo history
```
Résultat :
```
Historique V'Lille : 3 période(s), 292 relevé(s)

#   Début              Fin                Durée    Relevés
1   08/12/2026 07:00   08/12/2026 10:00   3 h 00        91
2   08/12/2026 17:00   08/12/2026 19:00   2 h 00        61
3   09/12/2026 07:00   09/12/2026 11:40   4 h 40       140
```
Une **période** est un enregistrement sans interruption. Le numéro (`#`) sert dans
`velo query --period`.

Pour ne voir que certaines dates :
```
velo history --from 2026-12-08
velo history --to 2026-12-09
velo history --from 2026-12-08 --to 2026-12-09
```

---

## 10. Analyser l'historique

`velo query` calcule des statistiques sur ce qui a été enregistré. Une requête répond
à trois questions.

**Question 1 — Que mesurer ?** (`--metric`, obligatoire)

| Métrique | Signification |
|---|---|
| `avg_bikes` | nombre moyen de vélos disponibles |
| `avg_docks` | nombre moyen de places libres |
| `empty_rate` | pourcentage du temps où la station est vide |
| `full_rate` | pourcentage du temps où la station est pleine |

On peut en demander plusieurs : `--metric avg_bikes empty_rate`

**Question 2 — Sur quelles données ?** (facultatif ; sans filtre, tout l'historique est utilisé)

| Option | Exemple | Garde |
|---|---|---|
| `--date` | `--date 2026-12-08` | un seul jour |
| `--from` / `--to` | `--from "2026-12-08 07:00" --to "2026-12-08 09:00"` | un intervalle |
| `--period` | `--period 1 3` | certaines périodes (voir `velo history`) |
| `--days` | `--days weekdays` | du lundi au vendredi |
| | `--days weekend` | samedi et dimanche |
| | `--days lundi mardi` | certains jours |
| `--hours` | `--hours 7-9` | de 7 h 00 à 9 h 00 (9 h exclu) |
| `--station` | `--station 25` | une seule station |

**Question 3 — Comment présenter le résultat ?** (facultatif)

| Option | Résultat |
|---|---|
| (aucune) | un seul chiffre pour tout le réseau |
| `--by station` | une ligne par station |
| `--by hour` | une ligne par heure |
| `--by weekday` | une ligne par jour de la semaine |
| `--by day` | une ligne par date |
| `--top 3` | seulement les 3 premiers résultats |

**Exemples prêts à l'emploi**

Les 3 stations les plus souvent vides le matin en semaine :
```
velo query --metric empty_rate --days weekdays --hours 7-9 --by station --top 3
```
Résultat :
```
Données : périodes 1, 3 - 92 relevés
Avertissement : la sélection comporte des interruptions.

Station                   empty_rate   Relevés
25 Gare Lille Flandres          72 %        92
44 Gambetta Utrecht             58 %        92
12 Opera                        41 %        92
```

Nombre moyen de vélos heure par heure :
```
velo query --metric avg_bikes --by hour
```

Tout sur une station précise :
```
velo query --metric avg_bikes avg_docks empty_rate full_rate --station 25
```

Comparer les jours de la semaine :
```
velo query --metric empty_rate --by weekday
```

Ce qu'il faut savoir :
- le nombre de relevés utilisés est toujours affiché ;
- si les données viennent de plusieurs périodes, un avertissement le signale ;
- les stations hors service ne sont pas comptées ;
- s'il n'y a aucune donnée pour votre demande, l'outil affiche les périodes disponibles.

---

## 11. Modifier les réglages

Les réglages sont dans le fichier `config.yaml` :
- Linux / macOS : `~/.config/velo/config.yaml`
- Windows : `C:\Users\<vous>\AppData\Roaming\velo\config.yaml`

Ouvrez-le avec un éditeur de texte :
```yaml
network:
  name: V'Lille
  gbfs_url: https://media.ilevia.fr/opendata/gbfs.json
data:
  folder: /home/vous/.local/share/velo
refresh:
  max_age_days: 7
collect:
  interval_seconds: 120
alerts:
  low_bikes: 2
  low_docks: 2
dashboard:
  refresh_seconds: 60
logging:
  level: INFO
```

| Réglage | Rôle | Valeur minimale |
|---|---|---|
| `network.gbfs_url` | adresse des données (une autre ville au format GBFS fonctionne aussi) | — |
| `data.folder` | où ranger les données | — |
| `refresh.max_age_days` | après combien de jours `velo refresh` est conseillé | 1 |
| `collect.interval_seconds` | secondes entre deux relevés | 60 |
| `alerts.low_bikes` | seuil « presque vide » | 0 |
| `alerts.low_docks` | seuil « presque pleine » | 0 |
| `dashboard.refresh_seconds` | secondes entre deux mises à jour du tableau de bord | 60 |
| `logging.level` | détail du journal : `DEBUG`, `INFO`, `WARNING` ou `ERROR` | — |

**Ordre de priorité** : une option tapée dans la commande (par exemple `--low-bikes 5`)
l'emporte sur `config.yaml`, qui l'emporte sur la valeur par défaut.

Si une valeur est incorrecte, l'outil indique laquelle :
```
Erreur : config.yaml : collect.interval_seconds doit être un entier >= 60
```

---

## 12. En cas de problème

| Message | Solution |
|---|---|
| `velo: command not found` | `uv tool update-shell`, puis rouvrir le terminal |
| `configuration introuvable : lancez 'velo init'` | `velo init` |
| `fichier station_information.json absent : lancez 'velo refresh'` | `velo refresh` |
| `Avertissement : données de référence anciennes` | `velo refresh` |
| `réseau indisponible` | vérifier la connexion Internet, puis réessayer |
| `station ... inconnue` | trouver le bon numéro avec `velo station search` |
| `Aucun historique trouvé` | enregistrer d'abord avec `velo collect` |
| `aucune donnée pour la sélection demandée` | élargir les filtres, ou regarder `velo history` |
| un réglage est signalé invalide | corriger la valeur dans `config.yaml` (voir section 11) |

L'aide de chaque commande s'affiche avec `--help`, par exemple :
```
velo --help
velo query --help
```

Le journal détaillé se trouve dans le fichier `velo.log`, dans le dossier de données
(`~/.local/share/velo/vlille/velo.log` sous Linux).

---

## 13. Résumé de toutes les commandes

| Commande | Rôle |
|---|---|
| `velo init` | préparer l'outil (une fois) |
| `velo init --force` | remettre les réglages à zéro |
| `velo refresh` | mettre à jour la liste des stations |
| `velo status` | résumé du réseau |
| `velo station list` | toutes les stations |
| `velo station search <texte>` | chercher une station |
| `velo favorites` | voir ses favoris |
| `velo favorites add <id>` | ajouter un favori |
| `velo favorites remove <id>` | retirer un favori |
| `velo alerts [--low-bikes N] [--low-docks N]` | stations à problème |
| `velo dashboard [--refresh S]` | tableau de bord (Ctrl+C pour quitter) |
| `velo collect [--interval S] [--duration D \| --until "AAAA-MM-JJ HH:MM" \| --once]` | enregistrer |
| `velo history [--from AAAA-MM-JJ] [--to AAAA-MM-JJ]` | périodes enregistrées |
| `velo query --metric M ... [filtres] [--by G] [--top N]` | analyser l'historique |

---

## 14. Choix faits par le groupe

**États d'une station**
- *Hors service* : la station n'est pas installée, ou on ne peut pas y louer, ou on ne peut
  pas y rendre un vélo. Elle ne rend pas le service attendu.
- *Vide* : 0 vélo. *Presque vide* : vélos ≤ `alerts.low_bikes`.
- *Pleine* : 0 place. *Presque pleine* : places ≤ `alerts.low_docks`.
- Une station hors service n'est jamais comptée comme vide ou pleine, ni dans les analyses.

**Recherche de station** : le texte et les noms sont comparés en minuscules, sans accents
ni ponctuation. Chaque mot cherché doit être le début d'un mot du nom (expression régulière
`\bmot`), dans n'importe quel ordre : `gare` trouve toutes les gares, `europe gar` trouve
« Gare Lille Europe », mais `telle` ne trouve pas « Bagatelle ».

**Périodes** : deux relevés consécutifs font partie de la même période si leur écart est
inférieur à 3 fois l'intervalle de collecte. Un ou deux relevés manqués ne coupent pas la
période, une vraie interruption si. Une période peut s'étendre sur deux jours.

**Heures** : `--hours 7-9` va de 7 h 00 inclus à 9 h 00 exclu, pour que deux plages
consécutives (`7-9` puis `9-11`) ne se chevauchent pas.

**Historique** : un fichier CSV par jour, dans `<dossier de données>/vlille/history/`, au
format `timestamp,station_id,bikes,docks,is_installed,is_renting,is_returning,last_reported`,
avec des dates ISO 8601 et le décalage horaire. Un relevé identique au précédent n'est pas
enregistré deux fois. Les trous ne sont jamais comblés.

**Erreurs** : toute erreur affiche une phrase claire et renvoie un code de sortie non nul,
sans trace d'erreur Python. Les détails techniques vont dans `velo.log`.

---

## 15. Pour les développeurs

Depuis le dossier `velo`, sans installer la commande :
```
uv sync
uv run velo status
uv run pytest
uv run ruff check .
```
Les tests simulent l'API (`tests/conftest.py`) : ils n'utilisent pas Internet.

| Module | Rôle | Auteur |
|---|---|---|
| `cli.py`, `config.py`, `logs.py`, `errors.py` | commandes, réglages, journal, erreurs | Ndir |
| `init.py`, `refresh.py` | mise en place | Ndir |
| `selection.py`, `query.py` | analyse de l'historique | Ndir |
| `models.py`, `gbfs.py` | objets du modèle, seul module qui lit les données GBFS | Arrdo |
| `status.py`, `stations.py` | résumé du réseau, recherche | Arrdo |
| `states.py`, `display.py` | états d'une station, tableaux | Fall |
| `favorites.py`, `alerts.py`, `dashboard.py` | favoris, alertes, tableau de bord (Rich) | Fall |
| `storage.py`, `collect.py`, `history.py` | fichiers CSV, collecte, périodes | Barro |