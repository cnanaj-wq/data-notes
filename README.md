<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="img/entete-sombre.svg" />
    <img src="img/entete.svg" alt="Data &amp; AI Solutions Engineering : du besoin métier à la solution technique" width="100%" />
  </picture>
</p>

<h1 align="center">Journal data : une note réelle, publiée automatiquement</h1>

<p align="center">
  Mes notes de terrain Qlik, Power BI, Data Engineering, GenAI, Agentic AI et BI augmentée, vérifiées puis envoyées sur GitHub par une tâche planifiée.
</p>

<p align="center">
  <a href="README.md"><img src="img/langue-fr-actif.svg" alt="FR · Français (langue affichée)" height="36"></a>&nbsp;<a href="README.en.md"><img src="img/langue-us.svg" alt="US · English" height="36"></a>
</p>

<p align="center">
  <a href="LICENSE"><img src="https://img.shields.io/badge/licence-MIT%20%2B%20CC%20BY%204.0-1f6feb" alt="Licence MIT pour le code, CC BY 4.0 pour les notes" /></a>
  <img src="https://img.shields.io/github/last-commit/cnanaj-wq/data-notes?color=1f6feb&label=mis%20%C3%A0%20jour" alt="Dernière mise à jour" />
  <img src="https://img.shields.io/badge/python-3.12-1f6feb" alt="Python 3.12" />
</p>

<p align="center">
  <a href="INDEX.md"><b>Lire les notes</b></a>
  &nbsp;·&nbsp; <a href="#démarrage-rapide">Démarrage</a>
  &nbsp;·&nbsp; <a href="#architecture">Fonctionnement</a>
  &nbsp;·&nbsp; <a href="docs/automatisation.md">Automatisation</a>
  &nbsp;·&nbsp; <a href="CHANGELOG.md">Nouveautés</a>
</p>

## Démarrage rapide

Prérequis : Python 3.12 et git, dépôt cloné avec droits d'écriture.

```powershell
python scripts/notes.py nouvelle "Power BI : calculer un cumul glissant" --tags power-bi,dax
# rédiger la note dans le fichier créé sous notes/AAAA/MM/
python scripts/notes.py publier --push
```

Résultat attendu : `1 note(s) publiée(s), 0 refusée(s).` puis un commit `note: ajoute « … »` sur GitHub.

## Choisis ta prochaine étape

| Tu veux… | Va ici |
|---|---|
| Lire les notes par mois ou par sujet | [INDEX.md](INDEX.md) |
| Programmer la publication automatique | [docs/automatisation.md](docs/automatisation.md) |
| Écrire ta première note | [Démarrage rapide](#démarrage-rapide) |
| Comprendre les règles de validation | [Architecture](#architecture) |

## Pourquoi ce projet

Chaque mission apporte des solutions qu'on oublie six mois plus tard : un motif de chargement Qlik, une mesure DAX, un piège Airflow. Ce journal les garde sous une forme courte et réutilisable. La publication est automatique pour que l'écriture reste la seule étape manuelle. Le contrôle intégré refuse les notes vides : chaque commit correspond à du contenu réel.

## Ce qu'il y a dedans

| Élément | Nombre | Où |
|---|---|---|
| Notes publiées | 1 | [`notes/`](notes/) |
| Commandes du script | 4 (`nouvelle`, `verifier`, `index`, `publier`) | [`scripts/notes.py`](scripts/notes.py) |
| Tests automatiques | 7 | [`tests/`](tests/) |

Recompter les notes : `python scripts/notes.py verifier`. Recompter les tests : `python -m pytest -q`.

## Architecture

```mermaid
flowchart LR
  A[Tu écris une note<br/>notes/AAAA/MM/*.md] --> B{Tâche planifiée<br/>notes.py publier}
  B -->|en-tête complet<br/>et 80 mots ou plus| C[Commit par note<br/>+ INDEX.md]
  B -->|incomplète| D[Refusée, rien n'est commité]
  C --> E[git push vers GitHub]
```

- Une note valide a un en-tête `titre`, `date`, `tags` et au moins 80 mots de texte (le code n'est pas compté).
- Un commit par note, avec son titre dans le message. `INDEX.md` est régénéré dans la foulée.
- Un jour sans note ne produit aucun commit. Le graphe de contributions reflète ce qui a vraiment été écrit.

## Plan du dépôt

```
notes/AAAA/MM/   une note par fichier, en Markdown
img/             visuels du README et generer_entete.py (bandeau)
scripts/         notes.py (créer, vérifier, indexer, publier) et planifier.ps1 (tâche Windows)
tests/           tests pytest du script
docs/            mise en place de l'automatisation
INDEX.md         index généré, par mois et par sujet
```

## Limites

- La planification fournie vise Windows (Planificateur de tâches). Sous macOS ou Linux, une ligne `cron` fait le même travail ; voir [docs/automatisation.md](docs/automatisation.md).
- L'envoi automatique suppose que git peut pousser sans invite (gestionnaire d'identifiants déjà configuré).
- Le contrôle porte sur la forme (en-tête, longueur). Il ne juge pas la justesse technique d'une note.

## Nouveautés

- **2026-12-13 · v1.0.0** : première version, script de publication, tâche planifiée, première note.

Historique complet : [CHANGELOG.md](CHANGELOG.md).

## Contribuer, sécurité, licence

[Contribuer](CONTRIBUTING.md) · [Signaler un problème de sécurité](SECURITY.md) · Code sous licence [MIT](LICENSE), notes sous [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/deed.fr).

## Auteur

**Cédric NANA** · Consultant BI & Data · Qlik · Agentic AI · [GitHub](https://github.com/cnanaj-wq)

Journal personnel de notes techniques, sans données clients.
