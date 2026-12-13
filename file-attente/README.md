# File d'attente

Les brouillons attendent ici leur relecture. Le robot de publication ne prend qu'une note dont l'en-tête porte `valide: oui`.

1. Créer un brouillon : `python scripts/notes.py nouvelle "Titre" --domaine "GenAI" --tags rag`
2. Rédiger, relire, puis passer `valide: non` à `valide: oui`.
3. Pousser sur `main`. La note part au prochain passage de 19 h (heure de Paris), une par jour au plus, en alternant les domaines.

Vérifier l'état de la file : `python scripts/notes.py verifier`. Voir ce qui partirait ce soir, sans rien modifier : `python scripts/notes.py publier --dry-run`.
