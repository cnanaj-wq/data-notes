# Programmer la publication automatique

La tâche planifiée lance `python scripts/notes.py publier --push`. Elle ne commite que les notes nouvelles ou modifiées qui passent la vérification. Un jour sans note ne produit aucun commit.

## Windows

```powershell
.\scripts\planifier.ps1 -Heure 19:00
```

Publier seulement certains jours :

```powershell
.\scripts\planifier.ps1 -Heure 19:00 -Jours Monday,Wednesday,Friday
```

Vérifier, lancer à la main, retirer :

```powershell
Get-ScheduledTask -TaskName "data-notes - publication"
Start-ScheduledTask -TaskName "data-notes - publication"
.\scripts\planifier.ps1 -Retirer
```

Le résultat de chaque passage s'ajoute à `publication.log` (ignoré par git).

## macOS et Linux

```bash
crontab -e
# chaque jour à 19 h
0 19 * * * cd /chemin/vers/data-notes && python3 scripts/notes.py publier --push >> publication.log 2>&1
```

## Prérequis pour l'envoi

git doit pouvoir pousser sans invite : Git Credential Manager (installé avec Git pour Windows) ou une clé SSH. Lance une fois `git push` à la main pour enregistrer l'accès.

## Pourquoi une note refusée ne part pas

`publier` vérifie l'en-tête (`titre`, `date` au format AAAA-MM-JJ, `tags`) et compte au moins 80 mots hors blocs de code. Une note créée par `nouvelle` et laissée telle quelle est refusée : elle reste en local jusqu'à ce qu'elle soit rédigée.
