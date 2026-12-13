# Publication automatique : fonctionnement, pause, reprise, diagnostic

La publication tourne sur GitHub Actions ([`publication.yml`](../.github/workflows/publication.yml)) : elle fonctionne ordinateur éteint.

## Quand elle tourne

Chaque jour à **19 h, heure de Paris**. GitHub planifie en UTC : le workflow est déclaré à 17 h et 18 h UTC, et l'étape « Créneau » ne garde que celui qui tombe à 19 h à Paris (18 h UTC en hiver, 17 h UTC en été). L'autre créneau s'arrête aussitôt, sans rien faire.

## Ce qu'elle fait

1. Lance les tests, `notes.py verifier` et Gitleaks. Un échec arrête tout, sans commit.
2. Si une note est déjà publiée aujourd'hui : s'arrête.
3. Parmi les brouillons de `file-attente/` marqués `valide: oui`, écarte ceux qui échouent à un contrôle (en-tête, sept sections, 400 à 600 mots par langue, version anglaise, repères du modèle, doublon, secret, mot interdit).
4. Choisit la note dont le domaine attend depuis le plus longtemps, sans répéter le domaine de la veille si un autre est prêt.
5. La déplace dans `notes/AAAA/MM/`, ajoute une ligne à `journal/AAAA.md`, régénère `INDEX.md` et fait **un seul commit**, au nom de l'auteur des notes, puis l'envoie.

## Valider une note

```powershell
python scripts/notes.py nouvelle "Titre" --domaine "GenAI" --tags rag,pgvector
# rédiger file-attente/titre.md, relire, puis remplacer « valide: non » par « valide: oui »
python scripts/notes.py verifier
python scripts/notes.py publier --dry-run
git add file-attente ; git commit -m "brouillon : Titre" ; git push
```

Domaines acceptés : Business Intelligence, Data Engineering, Software Engineering, Cloud Engineering, GenAI, Agentic AI, DataOps & Observability, Governance & Security.

## Journaux

| Quoi | Où |
|---|---|
| Chaque exécution (note retenue, notes écartées et pourquoi) | onglet **Actions** → « Publication quotidienne » → résumé de l'exécution |
| Chaque publication | [`journal/AAAA.md`](../journal/) |
| Chaque erreur | exécution en rouge dans Actions ; GitHub envoie un e-mail au propriétaire du dépôt |

## Mettre en pause et reprendre

Pause sans toucher au code, avec une variable de dépôt :

```powershell
gh variable set PUBLICATION_ACTIVE --body false --repo cnanaj-wq/data-notes
```

Reprise :

```powershell
gh variable set PUBLICATION_ACTIVE --body true --repo cnanaj-wq/data-notes
```

Arrêt complet du workflow, puis réactivation :

```powershell
gh workflow disable publication.yml --repo cnanaj-wq/data-notes
gh workflow enable publication.yml --repo cnanaj-wq/data-notes
```

À la reprise, rien n'est rattrapé : le robot publie au plus une note par jour, à partir du jour de reprise.

## Lancer à la main

Essai à blanc (affiche la note qui partirait, ne publie rien) :

```powershell
gh workflow run publication.yml --repo cnanaj-wq/data-notes -f essai=true
```

Publication réelle immédiate (toujours une note par jour au plus) :

```powershell
gh workflow run publication.yml --repo cnanaj-wq/data-notes -f essai=false
```

## Diagnostic

| Symptôme | Cause probable | Que faire |
|---|---|---|
| « Aucune note validée et conforme » | file vide ou aucune note `valide: oui` | valider une note, ou lire les lignes « Écartée … » du résumé |
| « Écartée … secret détecté » | motif de secret ou e-mail dans la note | retirer la donnée, pousser, attendre 19 h |
| Étape Gitleaks en échec | secret dans un fichier du dépôt | retirer le secret, le révoquer chez le fournisseur, repousser |
| Aucune exécution visible | workflow désactivé, ou pause par `PUBLICATION_ACTIVE=false` | voir « Mettre en pause et reprendre » |
