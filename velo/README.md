# velo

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
