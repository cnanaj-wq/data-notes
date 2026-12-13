<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="img/entete-en-sombre.svg" />
    <img src="img/entete-en.svg" alt="Data &amp; AI Solutions Engineering: from business needs to working solutions" width="100%" />
  </picture>
</p>

<h1 align="center">Data journal: one note published automatically</h1>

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
  A["Draft"] --> B["Human review"]
  B --> C["GitHub Actions<br/>7 pm, Paris"]
  C --> D["Checks<br/>quality · secrets · duplicates"]
  D --> E["Published note<br/>journal · index"]
```

## Contributing, security, license

[Contributing](CONTRIBUTING.md) · [Report a security issue](SECURITY.md) · Code under [MIT](LICENSE), notes under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).

## Author

**Cédric NANA** · BI & Data Consultant · Qlik · Agentic AI · [GitHub](https://github.com/cnanaj-wq)
