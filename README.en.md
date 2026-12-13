<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="img/entete-sombre.svg" />
    <img src="img/entete.svg" alt="Data &amp; AI Solutions Engineering: from business needs to working solutions" width="100%" />
  </picture>
</p>

<h1 align="center">Data journal: one real note, published automatically</h1>

<p align="center">
  My field notes on Qlik, Power BI, Data Engineering, GenAI, Agentic AI and augmented BI, checked and pushed to GitHub by a scheduled task. Notes are written in French.
</p>

<p align="center">
  <a href="README.md"><img src="img/langue-fr.svg" alt="FR · Français" height="36"></a>&nbsp;<a href="README.en.md"><img src="img/langue-us-actif.svg" alt="US · English (current language)" height="36"></a>
</p>

<p align="center">
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-MIT%20%2B%20CC%20BY%204.0-1f6feb" alt="MIT license for code, CC BY 4.0 for notes" /></a>
  <img src="https://img.shields.io/github/last-commit/cnanaj-wq/data-notes?color=1f6feb&label=updated" alt="Last update" />
  <img src="https://img.shields.io/badge/python-3.12-1f6feb" alt="Python 3.12" />
</p>

<p align="center">
  <a href="INDEX.md"><b>Read the notes</b></a>
  &nbsp;·&nbsp; <a href="#quick-start">Quick start</a>
  &nbsp;·&nbsp; <a href="#architecture">How it works</a>
  &nbsp;·&nbsp; <a href="docs/automatisation.md">Automation</a>
  &nbsp;·&nbsp; <a href="CHANGELOG.md">Changelog</a>
</p>

## Quick start

Requirements: Python 3.12 and git, repository cloned with write access.

```powershell
python scripts/notes.py nouvelle "Airflow: rerun one task without the whole DAG" --domaine "Data Engineering" --tags airflow
# write the draft created in file-attente/, review it, then change "valide: non" to "valide: oui"
git add file-attente ; git commit -m "draft: Airflow" ; git push
```

Expected result: at 7 pm Paris time, GitHub Actions publishes the note under `notes/YYYY/MM/` with a `note(data-engineering): …` commit. Preview tonight's pick: `python scripts/notes.py publier --dry-run`.

## Pick your next step

| You want to… | Go here |
|---|---|
| Read notes by domain or month | [INDEX.md](INDEX.md) |
| Write and approve a note | [file-attente/](file-attente/) |
| Understand the publishing pipeline | [Architecture](#architecture) |
| Pause, resume, troubleshoot | [docs/automatisation.md](docs/automatisation.md) |
| Browse the publication history | [journal/](journal/) |

## Why this project

Every engagement brings solutions that are forgotten six months later: a Qlik load pattern, a DAX measure, an Airflow pitfall. This journal keeps them short and reusable. Publishing is automatic, but nothing goes out without human review and checks: every commit is a real, documented and verifiable note.

## What's inside

| Item | Count | Where |
|---|---|---|
| Published notes | 1 | [`notes/`](notes/) |
| Rotated domains | 8 | [`scripts/notes.py`](scripts/notes.py) (`DOMAINES`) |
| Pre-publication checks | 6 (header, length, human approval, duplicates, secrets, banned words) | [Architecture](#architecture) |
| Automated tests | 17 | [`tests/`](tests/) |
| GitHub Actions workflows | 2 (checks on every push, daily publishing) | [`.github/workflows/`](.github/workflows/) |

## Architecture

```mermaid
flowchart LR
  A[Draft<br/>file-attente/] -->|human review<br/>valide: oui| B[git push to main]
  B --> C{GitHub Actions<br/>7 pm Paris}
  C --> D[Tests + verifier<br/>+ Gitleaks]
  D --> E{Approved and<br/>compliant note?}
  E -->|no| F[No commit<br/>summary in Actions]
  E -->|yes| G[1 commit: note + journal + index]
  G --> H[notes/YYYY/MM/ · journal/YYYY.md · INDEX.md]
```

| Rule | How |
|---|---|
| Useful, documented content | `titre`, `date`, `domaine`, `tags` header; 80+ words of prose excluding code; no template `<…>` markers left |
| Human approval | only a note marked `valide: oui` can be published |
| Topic rotation | among approved notes, the domain published longest ago wins; never the same domain twice in a row if another is ready |
| No duplicates, no empty commits | title or content already published: rejected; one note per day at most; empty queue: no commit |
| No secrets or confidential data | patterns for keys, tokens, passwords, connection strings, e-mails, IBAN; banned words in [`controle/mots-interdits.txt`](controle/mots-interdits.txt); Gitleaks on the whole repository |
| Logging | every run: summary in the Actions tab; every publication: a line in [`journal/YYYY.md`](journal/); every failure: red run and GitHub e-mail |

**Pause and resume**: repository variable `PUBLICATION_ACTIVE` set to `false` to pause, `true` (or deleted) to resume. Commands in [docs/automatisation.md](docs/automatisation.md).

**2026 → 2027 continuity**: notes are stored by year and month, the journal opens one file per year, the index covers all years. Nothing to change at year end.

## Repository map

```
file-attente/        drafts awaiting review; only "valide: oui" ones are published
notes/YYYY/MM/       published notes, one per file
journal/YYYY.md      one line per publication, one file per year
controle/            banned words (clients, confidential projects)
scripts/notes.py     create, check, index, publish
tests/               pytest tests
img/                 README visuals and generer_entete.py (banner)
docs/                pause, resume, troubleshooting
.github/workflows/   controle.yml (every push) and publication.yml (7 pm Paris)
INDEX.md             generated index, by domain and month
```

## Limits

- Checks cover form and confidentiality. Technical accuracy is verified by human review.
- Secret detection relies on known patterns; an unusual format can slip through. Keep the banned-word list up to date.
- GitHub may delay a scheduled run by a few minutes under load, and suspends scheduled workflows of a public repository after 60 days without activity; one published note is enough to prevent it.

## Contributing, security, license

[Contributing](CONTRIBUTING.md) · [Report a security issue](SECURITY.md) · Code under [MIT](LICENSE), notes under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).

## Author

**Cédric NANA** · BI & Data Consultant · Qlik · Agentic AI · [GitHub](https://github.com/cnanaj-wq)

Personal journal of technical notes, no client data.
