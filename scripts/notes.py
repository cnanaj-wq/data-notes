"""Outils du journal data-notes : créer, vérifier, indexer et publier des notes.

Usage :
    python scripts/notes.py nouvelle "Titre de la note" --tags qlik,etl
    python scripts/notes.py verifier
    python scripts/notes.py index
    python scripts/notes.py publier [--push]

`publier` ne crée un commit que pour une note réelle : elle doit passer `verifier`
(en-tête complet, au moins MIN_MOTS mots hors en-tête). Sans note nouvelle ou
modifiée, rien n'est commité.
"""

from __future__ import annotations

import argparse
import datetime as dt
import re
import subprocess
import sys
import unicodedata
from dataclasses import dataclass, field
from pathlib import Path

RACINE = Path(__file__).resolve().parent.parent
DOSSIER_NOTES = RACINE / "notes"
FICHIER_INDEX = RACINE / "INDEX.md"
MIN_MOTS = 80
CHAMPS_OBLIGATOIRES = ("titre", "date", "tags")


@dataclass
class Note:
    chemin: Path
    titre: str = ""
    date: str = ""
    tags: list[str] = field(default_factory=list)
    mots: int = 0
    erreurs: list[str] = field(default_factory=list)

    @property
    def relatif(self) -> str:
        return self.chemin.relative_to(RACINE).as_posix()


def slugifier(texte: str) -> str:
    texte = unicodedata.normalize("NFKD", texte).encode("ascii", "ignore").decode()
    texte = re.sub(r"[^a-zA-Z0-9]+", "-", texte).strip("-").lower()
    return texte[:60] or "note"


def lire_note(chemin: Path) -> Note:
    note = Note(chemin=chemin)
    contenu = chemin.read_text(encoding="utf-8")
    bloc = re.match(r"^---\n(.*?)\n---\n(.*)$", contenu, re.DOTALL)
    if not bloc:
        note.erreurs.append("en-tête --- manquant")
        return note
    entete, corps = bloc.groups()
    champs = {}
    for ligne in entete.splitlines():
        if ":" in ligne:
            cle, valeur = ligne.split(":", 1)
            champs[cle.strip()] = valeur.strip()
    for champ in CHAMPS_OBLIGATOIRES:
        if not champs.get(champ):
            note.erreurs.append(f"champ « {champ} » vide ou absent")
    note.titre = champs.get("titre", "").strip("\"'")
    note.date = champs.get("date", "")
    note.tags = [t.strip() for t in champs.get("tags", "").strip("[]").split(",") if t.strip()]
    if note.date:
        try:
            dt.date.fromisoformat(note.date)
        except ValueError:
            note.erreurs.append(f"date invalide « {note.date} » (attendu AAAA-MM-JJ)")
    texte = re.sub(r"```.*?```", " ", corps, flags=re.DOTALL)
    note.mots = len(re.findall(r"\w+", texte))
    if note.mots < MIN_MOTS:
        note.erreurs.append(f"{note.mots} mots, minimum {MIN_MOTS} : note trop courte")
    return note


def toutes_les_notes() -> list[Note]:
    return [lire_note(p) for p in sorted(DOSSIER_NOTES.rglob("*.md"))]


def creer(titre: str, tags: list[str], jour: dt.date | None = None) -> Path:
    jour = jour or dt.date.today()
    dossier = DOSSIER_NOTES / f"{jour:%Y}" / f"{jour:%m}"
    dossier.mkdir(parents=True, exist_ok=True)
    chemin = dossier / f"{jour.isoformat()}-{slugifier(titre)}.md"
    if chemin.exists():
        raise FileExistsError(f"{chemin.relative_to(RACINE)} existe déjà")
    chemin.write_text(
        f"---\ntitre: {titre}\ndate: {jour.isoformat()}\ntags: [{', '.join(tags)}]\n---\n\n"
        "## Contexte\n\n<Le problème rencontré, dans quel projet.>\n\n"
        "## Ce que j'ai appris\n\n<L'idée clé, en quelques phrases.>\n\n"
        "## Exemple\n\n```\n<code, requête ou script>\n```\n\n"
        "## À retenir\n\n- <point 1>\n",
        encoding="utf-8",
        newline="\n",
    )
    return chemin


def generer_index(notes: list[Note]) -> str:
    valides = sorted((n for n in notes if not n.erreurs), key=lambda n: n.date, reverse=True)
    lignes = [
        "# Index des notes",
        "",
        f"{len(valides)} notes. Fichier généré par `python scripts/notes.py index` : ne pas le modifier à la main.",
        "",
        "## Par mois",
        "",
    ]
    mois_courant = None
    for n in valides:
        mois = n.date[:7]
        if mois != mois_courant:
            lignes += ["", f"### {mois}", ""] if mois_courant else [f"### {mois}", ""]
            mois_courant = mois
        lignes.append(f"- {n.date} · [{n.titre}]({n.relatif}) · {', '.join(n.tags)}")
    lignes += ["", "## Par sujet", ""]
    par_tag: dict[str, list[Note]] = {}
    for n in valides:
        for t in n.tags:
            par_tag.setdefault(t, []).append(n)
    for tag in sorted(par_tag):
        liens = ", ".join(f"[{n.titre}]({n.relatif})" for n in par_tag[tag])
        lignes.append(f"- **{tag}** ({len(par_tag[tag])}) : {liens}")
    return "\n".join(lignes) + "\n"


def git(*args: str) -> str:
    resultat = subprocess.run(
        ["git", *args], check=False, cwd=RACINE, capture_output=True, text=True, encoding="utf-8"
    )
    if resultat.returncode != 0:
        raise RuntimeError(f"git {' '.join(args)} : {resultat.stderr.strip()}")
    return resultat.stdout


def fichiers_changes() -> list[Path]:
    sortie = git("status", "--porcelain", "-uall", "--", "notes")
    chemins = []
    for ligne in sortie.splitlines():
        chemin = ligne[3:].strip().strip('"')
        if chemin.endswith(".md"):
            chemins.append(RACINE / chemin)
    return chemins


def publier(pousser: bool) -> int:
    changes = fichiers_changes()
    if not changes:
        print("Aucune note nouvelle ou modifiée : rien à publier.")
        return 0
    refusees = 0
    commits = 0
    for chemin in changes:
        if not chemin.exists():
            continue
        note = lire_note(chemin)
        if note.erreurs:
            refusees += 1
            print(f"Refusée {note.relatif} : {'; '.join(note.erreurs)}")
            continue
        nouvelle = not git("ls-files", "--", note.relatif).strip()
        git("add", "--", note.relatif)
        git("commit", "-m", f"note: {'ajoute' if nouvelle else 'complète'} « {note.titre} »")
        commits += 1
        print(f"Commit : {note.relatif}")
    if commits:
        FICHIER_INDEX.write_text(generer_index(toutes_les_notes()), encoding="utf-8", newline="\n")
        if git("status", "--porcelain", "--", "INDEX.md").strip():
            git("add", "INDEX.md")
            git("commit", "-m", "index: mise à jour")
        if pousser:
            git("push")
            print("Envoyé sur GitHub.")
    print(f"{commits} note(s) publiée(s), {refusees} refusée(s).")
    return 1 if refusees and not commits else 0


def main(argv: list[str] | None = None) -> int:
    parseur = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sous = parseur.add_subparsers(dest="commande", required=True)
    p_nouv = sous.add_parser("nouvelle", help="créer une note à partir du modèle")
    p_nouv.add_argument("titre")
    p_nouv.add_argument("--tags", default="", help="sujets séparés par des virgules")
    sous.add_parser("verifier", help="vérifier toutes les notes")
    sous.add_parser("index", help="régénérer INDEX.md")
    p_pub = sous.add_parser("publier", help="commiter les notes valides")
    p_pub.add_argument("--push", action="store_true", help="envoyer sur GitHub après les commits")
    args = parseur.parse_args(argv)

    if args.commande == "nouvelle":
        tags = [t.strip() for t in args.tags.split(",") if t.strip()]
        chemin = creer(args.titre, tags)
        print(f"Note créée : {chemin.relative_to(RACINE).as_posix()}")
        return 0
    if args.commande == "verifier":
        notes = toutes_les_notes()
        ko = [n for n in notes if n.erreurs]
        for n in ko:
            print(f"KO {n.relatif} : {'; '.join(n.erreurs)}")
        print(f"{len(notes) - len(ko)}/{len(notes)} notes valides.")
        return 1 if ko else 0
    if args.commande == "index":
        FICHIER_INDEX.write_text(generer_index(toutes_les_notes()), encoding="utf-8", newline="\n")
        print("INDEX.md régénéré.")
        return 0
    return publier(args.push)


if __name__ == "__main__":
    sys.exit(main())
