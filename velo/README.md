# velo

Outil en ligne de commande pour suivre en temps réel les vélos en libre-service V'Lille (format GBFS) et analyser leur historique.

## Installation

### 1. Installer uv

uv installe Python, les dépendances et la commande `velo`.

- **Windows** (PowerShell) :

  ```powershell
  powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"
  ```

- **Linux / macOS** :

  ```bash
  curl -LsSf https://astral.sh/uv/install.sh | sh
  ```

Fermez puis rouvrez le terminal, et vérifiez avec `uv --version`.

### 2. Récupérer le projet

```
git clone https://github.com/mh2merco/ProjetPythonENGroupe.git
cd ProjetPythonENGroupe/velo
```

### 3. Installer la commande velo

```
uv tool install .
```

La commande `velo` est alors disponible dans n'importe quel terminal. Si le terminal ne la trouve pas, lancez `uv tool update-shell`, puis rouvrez-le. Après une mise à jour du code (`git pull`), réinstallez avec `uv tool install . --force`.

### 4. Premier lancement

```
velo init
```

`velo init` crée le fichier de configuration et le dossier de données, puis télécharge la liste des stations :

```
Configuration créée : ...\velo\config.yaml
Dossier de données créé : ...\velo\vlille
Connexion à V'Lille : OK (268 stations)
```

| | Windows | Linux |
|---|---|---|
| Configuration | `%APPDATA%\velo\config.yaml` | `~/.config/velo/config.yaml` |
| Données | `%LOCALAPPDATA%\velo\` | `~/.local/share/velo/` |

La variable d'environnement `VELO_CONFIG` permet d'utiliser un autre fichier de configuration. Sans connexion Internet, `velo init` réussit quand même et affiche un avertissement : relancez-le une fois connecté.

Ensuite : `velo status` pour l'état du réseau, `velo --help` pour la liste des commandes.

### Pour développer

```
uv sync
uv run pytest
uv run ruff check .
```

Les tests n'accèdent jamais à Internet : les appels à l'API sont simulés (`tests/conftest.py`).

## Recherche de stations (`velo station search`)

```
velo station list
velo station search gare
velo station search "HOTEL de vi"
```

La recherche se fait sur le nom des stations, avec des expressions régulières (module `re`). Nous avons fait les choix suivants :

- **Majuscules, accents et ponctuation ne comptent pas.** Le texte cherché et le nom de chaque station sont d'abord normalisés : passage en minuscules, suppression des accents (décomposition Unicode NFD, puis retrait des accents combinants) et remplacement de toute ponctuation par un espace. Ainsi `SOLFERINO` trouve « Solférino » et `hotel` trouve « Rihour-Hôtel de Ville ».
- **Chaque mot cherché doit être le début d'un mot du nom.** Pour chaque mot, on construit le motif `\b` + mot : `\b` signifie « début de mot ». `gar` trouve donc « Gare Lille Flandres » mais pas « Hangar » ; `telle` ne trouve pas « Bagatelle ». Cela évite les résultats parasites tout en permettant de taper des mots incomplets. Les caractères spéciaux tapés par l'utilisateur sont protégés avec `re.escape`.
- **Tous les mots doivent être présents, dans n'importe quel ordre.** `europe gar` trouve « Gare Lille Europe ». Plus on tape de mots, plus la recherche est précise.
- **Les résultats sont triés par identifiant, dans l'ordre naturel** (9 avant 10), comme `velo station list`.
- **Aucun résultat n'est pas une erreur** : l'outil l'indique et renvoie le code 0. En revanche, un texte sans lettre ni chiffre (par exemple `-`) est refusé avec un message clair et le code 1.

La recherche ne lit que le fichier `station_information.json` déjà enregistré par `velo init` ou `velo refresh` : elle fonctionne sans connexion Internet.
