<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="img/entete-sombre.svg" />
    <img src="img/entete.svg" alt="Data &amp; AI Solutions Engineering : du besoin métier à la solution technique" width="100%" />
  </picture>
</p>

<h1 align="center">Journal data : une note publiée automatiquement</h1>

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
python scripts/notes.py nouvelle "Airflow : relancer une tâche sans tout le DAG" --domaine "Data Engineering" --tags airflow
# rédiger le brouillon créé dans file-attente/, le relire, puis passer « valide: non » à « valide: oui »
git add file-attente ; git commit -m "brouillon : Airflow" ; git push
```

## Pourquoi ce projet

Chaque mission apporte des solutions qu'on oublie six mois plus tard : un motif de chargement Qlik, une mesure DAX, un piège Airflow. Ce journal les garde sous une forme courte et réutilisable. La publication est automatique, mais rien ne part sans relecture humaine ni sans contrôles : chaque commit correspond à une note réelle, documentée et vérifiable.

## Ce qu'il y a dedans

| Élément | Nombre | Où |
|---|---|---|
| Notes publiées | 1 | [`notes/`](notes/) |
| Domaines alternés | 8 | [`scripts/notes.py`](scripts/notes.py) (`DOMAINES`) |
| Contrôles avant publication | 6 (en-tête, longueur, validation humaine, doublons, secrets, mots interdits) | [Architecture](#architecture) |
| Tests automatiques | 17 | [`tests/`](tests/) |
| Workflows GitHub Actions | 2 (contrôle à chaque push, publication quotidienne) | [`.github/workflows/`](.github/workflows/) |

Recompter : `python scripts/notes.py verifier` (notes) et `python -m pytest -q` (tests).

## Architecture

```mermaid
flowchart LR
  A["Brouillon"] --> B["Relecture humaine"]
  B --> C["GitHub Actions<br/>19 h, Paris"]
  C --> D["Contrôles<br/>qualité · secrets · doublons"]
  D --> E["Note publiée<br/>journal · index"]
```

## Nouveautés

- **2026-12-13 · v1.1.0** : publication par GitHub Actions à 19 h (Paris), file d'attente avec validation humaine, alternance des 8 domaines, contrôles anti-doublons et anti-secrets, journal annuel, pause et reprise.
- **2026-12-13 · v1.0.0** : première version et première note.

Historique complet : [CHANGELOG.md](CHANGELOG.md).

## Contribuer, sécurité, licence

[Contribuer](CONTRIBUTING.md) · [Signaler un problème de sécurité](SECURITY.md) · Code sous licence [MIT](LICENSE), notes sous [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/deed.fr).

## Auteur

**Cédric NANA** · Consultant BI & Data · Qlik · Agentic AI · [GitHub](https://github.com/cnanaj-wq)
