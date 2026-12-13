# File d'attente

Les brouillons attendent ici leur relecture. Le robot de publication ne prend qu'une note dont l'en-tête porte `valide: oui`.

## Format d'une note

Chaque note existe en deux fichiers : `<nom>.md` en français et `<nom>.en.md` en anglais. Elles partent ensemble, dans le même commit.

| Exigence | Contrôle automatique |
|---|---|
| Sept sections numérotées : Problématique, Contexte, Solution technique, Architecture ou implémentation, Résultats obtenus ou attendus, Limites et enseignements, Références et dépôt GitHub | oui, dans les deux langues |
| Entre 400 et 600 mots par langue, code exclu | oui |
| `statut: terminé` ou `statut: en cours` | oui |
| `medium: oui` si la note pourra devenir un article Medium, sinon `medium: non` | oui |
| `depot:` lien vers le dépôt GitHub concerné | oui |
| `medium_priorite` et `medium_sujet`, facultatifs : rang et titre prévus de l'article Medium | non |
| Pas de secret, d'adresse e-mail ni de mot interdit | oui, plus Gitleaks avant publication |
| Faits, chiffres et extraits de code repris des dépôts, sans résultat inventé | relecture humaine |

Les schémas d'architecture sont décrits dans `scripts/schemas.py`, qui écrit dans `img/notes/` un fichier Draw.io modifiable et son image SVG, en français et en anglais.

## Circuit

1. Créer un brouillon : `python scripts/notes.py nouvelle "Titre" --domaine "GenAI" --tags rag` (crée les deux fichiers).
2. Rédiger, relire, puis passer `valide: non` à `valide: oui` dans le fichier français.
3. Pousser sur `main`. La note part au prochain passage de 19 h (heure de Paris), une par jour au plus, en alternant les domaines.

Vérifier l'état de la file : `python scripts/notes.py verifier`. Voir ce qui partirait ce soir, sans rien modifier : `python scripts/notes.py publier --dry-run`.
