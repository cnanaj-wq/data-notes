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
python scripts/notes.py nouvelle "Airflow : relancer une tâche sans tout le DAG" --domaine "Data Engineering" --tags airflow
# rédiger le brouillon créé dans file-attente/, le relire, puis passer « valide: non » à « valide: oui »
git add file-attente ; git commit -m "brouillon : Airflow" ; git push
```

Résultat attendu : à 19 h (heure de Paris), GitHub Actions publie la note dans `notes/AAAA/MM/` avec un commit `note(data-engineering): …`. Voir avant ce qui partira ce soir : `python scripts/notes.py publier --dry-run`.

## Choisis ta prochaine étape

| Tu veux… | Va ici |
|---|---|
| Lire les notes par domaine ou par mois | [INDEX.md](INDEX.md) |
| Écrire et faire valider une note | [file-attente/](file-attente/) |
| Comprendre le dispositif de publication | [Architecture](#architecture) |
| Mettre en pause, reprendre, diagnostiquer | [docs/automatisation.md](docs/automatisation.md) |
| Consulter l'historique des publications | [journal/](journal/) |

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
  A[Brouillon<br/>file-attente/] -->|relecture humaine<br/>valide: oui| B[git push sur main]
  B --> C{GitHub Actions<br/>19 h Paris}
  C --> D[Tests + verifier<br/>+ Gitleaks]
  D --> E{Note validée<br/>et conforme ?}
  E -->|non| F[Aucun commit<br/>résumé dans Actions]
  E -->|oui| G[1 commit : note + journal + index]
  G --> H[notes/AAAA/MM/ · journal/AAAA.md · INDEX.md]
```

**Ce qui est contrôlé avant chaque publication**

| Règle | Comment |
|---|---|
| Contenu utile et documenté | en-tête `titre`, `date`, `domaine`, `tags` ; au moins 80 mots de texte hors code ; plus aucun repère `<…>` du modèle |
| Validation humaine | seule une note marquée `valide: oui` peut partir |
| Alternance des sujets | parmi les notes validées, priorité au domaine publié il y a le plus longtemps ; jamais deux fois de suite le même si un autre est prêt |
| Pas de doublon ni de commit vide | titre ou contenu déjà publié : note écartée ; une note par jour au plus ; file vide : aucun commit |
| Pas de secret ni de donnée confidentielle | motifs de clés, jetons, mots de passe, chaînes de connexion, e-mails, IBAN ; liste de mots interdits dans [`controle/mots-interdits.txt`](controle/mots-interdits.txt) ; Gitleaks sur tout le dépôt |
| Journalisation | chaque exécution : résumé dans l'onglet Actions ; chaque publication : ligne dans [`journal/AAAA.md`](journal/) ; chaque échec : exécution en rouge et e-mail de GitHub |

**Pause et reprise** : variable de dépôt `PUBLICATION_ACTIVE` à `false` pour suspendre, à `true` (ou supprimée) pour reprendre. Détails et commandes : [docs/automatisation.md](docs/automatisation.md).

**Continuité 2026 → 2027** : les notes sont rangées par année et par mois (`notes/2026/12/`, `notes/2027/01/`…), le journal ouvre un fichier par année (`journal/2027.md` est créé à la première publication de 2027), l'index couvre toutes les années. Rien à changer au passage d'année.

## Plan du dépôt

```
file-attente/        brouillons à relire ; seuls ceux marqués « valide: oui » sont publiés
notes/AAAA/MM/       notes publiées, une par fichier
journal/AAAA.md      une ligne par publication, un fichier par année
controle/            mots interdits (clients, projets confidentiels)
scripts/notes.py     créer, vérifier, indexer, publier
tests/               tests pytest du script
img/                 visuels du README et generer_entete.py (bandeau)
docs/                pause, reprise, diagnostic
.github/workflows/   controle.yml (chaque push) et publication.yml (19 h Paris)
INDEX.md             index généré, par domaine et par mois
```

## Limites

- Le contrôle porte sur la forme et la confidentialité. La justesse technique d'une note reste vérifiée par la relecture humaine.
- La détection de secrets repose sur des motifs connus : un secret au format inhabituel peut passer. La liste de mots interdits est à tenir à jour.
- GitHub peut décaler un déclenchement planifié de quelques minutes à forte charge. GitHub suspend aussi les workflows planifiés d'un dépôt public sans activité pendant 60 jours ; une note publiée suffit à l'éviter.

## Nouveautés

- **2026-12-13 · v1.1.0** : publication par GitHub Actions à 19 h (Paris), file d'attente avec validation humaine, alternance des 8 domaines, contrôles anti-doublons et anti-secrets, journal annuel, pause et reprise.
- **2026-12-13 · v1.0.0** : première version et première note.

Historique complet : [CHANGELOG.md](CHANGELOG.md).

## Contribuer, sécurité, licence

[Contribuer](CONTRIBUTING.md) · [Signaler un problème de sécurité](SECURITY.md) · Code sous licence [MIT](LICENSE), notes sous [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/deed.fr).

## Auteur

**Cédric NANA** · Consultant BI & Data · Qlik · Agentic AI · [GitHub](https://github.com/cnanaj-wq)

Journal personnel de notes techniques, sans données clients.
