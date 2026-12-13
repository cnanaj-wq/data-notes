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
python scripts/notes.py nouvelle "Power BI: rolling total" --tags power-bi,dax
# write the note in the file created under notes/YYYY/MM/
python scripts/notes.py publier --push
```

Expected output: `1 note(s) publiée(s), 0 refusée(s).` then a `note: ajoute « … »` commit on GitHub.

## Pick your next step

| You want to… | Go here |
|---|---|
| Read notes by month or topic | [INDEX.md](INDEX.md) |
| Schedule automatic publishing | [docs/automatisation.md](docs/automatisation.md) |
| Write your first note | [Quick start](#quick-start) |
| Understand the validation rules | [Architecture](#architecture) |

## Why this project

Every engagement brings solutions that are forgotten six months later: a Qlik load pattern, a DAX measure, an Airflow pitfall. This journal keeps them short and reusable. Publishing is automatic so writing is the only manual step. The built-in check rejects empty notes: every commit is real content.

## What's inside

| Item | Count | Where |
|---|---|---|
| Published notes | 1 | [`notes/`](notes/) |
| Script commands | 4 (`nouvelle`, `verifier`, `index`, `publier`) | [`scripts/notes.py`](scripts/notes.py) |
| Automated tests | 7 | [`tests/`](tests/) |

## Architecture

```mermaid
flowchart LR
  A[You write a note<br/>notes/YYYY/MM/*.md] --> B{Scheduled task<br/>notes.py publier}
  B -->|complete header<br/>and 80+ words| C[One commit per note<br/>+ INDEX.md]
  B -->|incomplete| D[Rejected, nothing committed]
  C --> E[git push to GitHub]
```

- A valid note has a `titre`, `date`, `tags` header and at least 80 words of prose (code blocks are not counted).
- One commit per note, titled after it. `INDEX.md` is regenerated right after.
- A day without a note produces no commit. The contribution graph reflects what was actually written.

## Repository map

```
notes/YYYY/MM/   one note per file, Markdown
img/             README visuals and generer_entete.py (banner)
scripts/         notes.py (create, check, index, publish) and planifier.ps1 (Windows task)
tests/           pytest tests for the script
docs/            automation setup
INDEX.md         generated index, by month and topic
```

## Limits

- The bundled scheduler targets Windows (Task Scheduler). On macOS or Linux a `cron` line does the same job; see [docs/automatisation.md](docs/automatisation.md).
- Automatic push assumes git can push without a prompt (credential manager already set up).
- The check covers form (header, length), not the technical accuracy of a note.

## Contributing, security, license

[Contributing](CONTRIBUTING.md) · [Report a security issue](SECURITY.md) · Code under [MIT](LICENSE), notes under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).

## Author

**Cédric NANA** · BI & Data Consultant · Qlik · Agentic AI · [GitHub](https://github.com/cnanaj-wq)

Personal journal of technical notes, no client data.
