# Contribuer

Les corrections et les idées sont les bienvenues.

## Signaler une anomalie ou proposer une idée

Ouvre une issue avec le modèle proposé. Indique ce que tu as lancé, ce que tu attendais et ce que tu as obtenu. Une erreur technique dans une note se signale de la même façon.

## Proposer une modification

1. Crée une branche à partir de `main`.
2. Lance les contrôles avant de pousser :

   ```powershell
   ruff check . ; ruff format --check .
   python -m pytest -q
   python scripts/notes.py verifier
   ```

3. Ouvre une pull request qui explique le pourquoi du changement.

## Proposer une note

Crée un brouillon avec `python scripts/notes.py nouvelle "Titre" --domaine "…"`. Il reste dans `file-attente/` avec `valide: non` jusqu'à sa relecture.

## Règles

- Aucune donnée personnelle, aucun secret, aucune donnée client dans les notes.
- Tout chiffre ajouté à la documentation doit pouvoir être recalculé par une commande du dépôt.
