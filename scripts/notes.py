"""Journal data-notes : créer, vérifier, indexer et publier des notes techniques.

Usage :
    python scripts/notes.py nouvelle "Titre" --domaine "Data Engineering" --tags airflow,etl
    python scripts/notes.py verifier
    python scripts/notes.py index
    python scripts/notes.py publier [--push] [--dry-run]

Circuit d'une note :
    file-attente/  brouillon rédigé, « valide: non », version française <nom>.md
                   et version anglaise <nom>.en.md
    → relecture humaine, passage à « valide: oui »
    → publication automatique (une note par jour au plus, domaine alterné)
    → notes/AAAA/MM/, journal/AAAA.md et INDEX.md mis à jour dans le même commit.

`publier` ne crée aucun commit si aucune note validée n'est prête, si une note
du jour a déjà été publiée, ou si la note candidate échoue à un contrôle
(en-tête, longueur, doublon, secret, mot interdit).
"""

from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import re
import subprocess
import sys
import unicodedata
from dataclasses import dataclass, field
from pathlib import Path
from zoneinfo import ZoneInfo

RACINE = Path(__file__).resolve().parent.parent
DOSSIER_NOTES = RACINE / "notes"
DOSSIER_ATTENTE = RACINE / "file-attente"
DOSSIER_JOURNAL = RACINE / "journal"
FICHIER_INDEX = RACINE / "INDEX.md"
FICHIER_MOTS_INTERDITS = RACINE / "controle" / "mots-interdits.txt"
FUSEAU = ZoneInfo("Europe/Paris")
MIN_MOTS = 80  # notes publiées avant le format en sept sections
MOTS_MIN, MOTS_MAX = 400, 600  # format en sept sections, par langue, code exclu
STATUTS = ("terminé", "en cours")
DEPOT_GITHUB = "https://github.com/cnanaj-wq/"
SECTIONS = {
    "fr": (
        "Problématique",
        "Contexte",
        "Solution technique",
        "Architecture ou implémentation",
        "Résultats obtenus ou attendus",
        "Limites et enseignements",
        "Références et dépôt GitHub",
    ),
    "en": (
        "Problem",
        "Context",
        "Technical solution",
        "Architecture or implementation",
        "Results achieved or expected",
        "Limits and lessons learned",
        "References and GitHub repository",
    ),
}
DOMAINES = (
    "Business Intelligence",
    "Data Engineering",
    "Software Engineering",
    "Cloud Engineering",
    "GenAI",
    "Agentic AI",
    "DataOps & Observability",
    "Governance & Security",
)
CHAMPS_OBLIGATOIRES = ("titre", "date", "domaine", "tags")
REPERES_MODELE = r"<(Le problème|L'idée clé|code, requête|point 1|À rédiger|To write)"

# Motifs de secrets et de données personnelles refusés dans une note.
MOTIFS_SECRETS = {
    "clé AWS": r"\b(AKIA|ASIA)[0-9A-Z]{16}\b",
    "jeton GitHub": r"\b(ghp|gho|ghu|ghs|ghr)_[A-Za-z0-9]{30,}\b|\bgithub_pat_[A-Za-z0-9_]{40,}",
    "clé d'API (sk-)": r"\bsk-(ant-|proj-)?[A-Za-z0-9_\-]{20,}",
    "clé Google": r"\bAIza[0-9A-Za-z_\-]{35}\b",
    "jeton Slack": r"\bxox[abprs]-[A-Za-z0-9\-]{10,}",
    "clé privée": r"-----BEGIN [A-Z ]*PRIVATE KEY-----",
    "jeton JWT": r"\beyJ[A-Za-z0-9_\-]{10,}\.[A-Za-z0-9_\-]{10,}\.[A-Za-z0-9_\-]{10,}",
    "mot de passe en clair": r"(?i)\b(password|passwd|pwd|mot[_ ]de[_ ]passe)\s*[:=]\s*['\"]?[^\s'\"<>]{4,}",
    "chaîne de connexion": r"(?i)\b[a-z+]+://[^\s:/@]+:[^\s@/]{3,}@",
    "adresse e-mail": r"\b[A-Za-z0-9._%+\-]+@(?!example\.(com|org)\b)[A-Za-z0-9.\-]+\.[A-Za-z]{2,}\b",
    "IBAN": r"\bFR\d{2}[ ]?(\d{4}[ ]?){5}\d{3}\b",
}


@dataclass
class Note:
    chemin: Path
    champs: dict[str, str] = field(default_factory=dict)
    corps: str = ""
    mots: int = 0
    erreurs: list[str] = field(default_factory=list)

    @property
    def titre(self) -> str:
        return self.champs.get("titre", "").strip("\"'")

    @property
    def date(self) -> str:
        return self.champs.get("date", "")

    @property
    def domaine(self) -> str:
        return self.champs.get("domaine", "")

    @property
    def tags(self) -> list[str]:
        brut = self.champs.get("tags", "").strip("[]")
        return [t.strip() for t in brut.split(",") if t.strip()]

    @property
    def valide(self) -> bool:
        return self.champs.get("valide", "").lower() in {"oui", "yes", "true"}

    @property
    def langue(self) -> str:
        return "en" if self.chemin.name.endswith(".en.md") else "fr"

    @property
    def anglaise(self) -> Path:
        return self.chemin.with_name(self.chemin.name[: -len(".md")] + ".en.md")

    @property
    def medium(self) -> bool:
        return self.champs.get("medium", "").lower() == "oui"

    @property
    def relatif(self) -> str:
        return self.chemin.relative_to(RACINE).as_posix()

    @property
    def empreinte(self) -> str:
        texte = re.sub(r"\W+", " ", self.corps.lower()).strip()
        return hashlib.sha256(texte.encode()).hexdigest()


def maintenant() -> dt.datetime:
    return dt.datetime.now(FUSEAU)


def slugifier(texte: str) -> str:
    texte = unicodedata.normalize("NFKD", texte).encode("ascii", "ignore").decode()
    texte = re.sub(r"[^a-zA-Z0-9]+", "-", texte).strip("-").lower()
    return texte[:60] or "note"


def compter_mots(corps: str) -> int:
    prose = re.sub(r"```.*?```", " ", corps, flags=re.DOTALL)
    return len(re.findall(r"\w+", re.sub(r"<[^>]+>", " ", prose)))


def controler_format(note: Note, langue: str) -> None:
    """Sept sections numérotées et 400 à 600 mots (format des notes depuis décembre 2026)."""
    for i, titre in enumerate(SECTIONS[langue], 1):
        if not re.search(rf"(?m)^## {i}\. {re.escape(titre)}\s*$", note.corps):
            note.erreurs.append(f"section « ## {i}. {titre} » absente")
    if not MOTS_MIN <= note.mots <= MOTS_MAX:
        note.erreurs.append(f"{note.mots} mots, attendu entre {MOTS_MIN} et {MOTS_MAX}")


def lire_note(chemin: Path, strict: bool = False) -> Note:
    """Lit une note. strict : format en sept sections exigé (toute note de la file d'attente)."""
    note = Note(chemin=chemin)
    contenu = chemin.read_text(encoding="utf-8").replace("\r\n", "\n")
    bloc = re.match(r"^---\n(.*?)\n---\n(.*)$", contenu, re.DOTALL)
    if not bloc:
        note.erreurs.append("en-tête --- manquant")
        return note
    entete, note.corps = bloc.groups()
    for ligne in entete.splitlines():
        if ":" in ligne:
            cle, valeur = ligne.split(":", 1)
            note.champs[cle.strip()] = valeur.strip()
    note.mots = compter_mots(note.corps)
    if re.search(REPERES_MODELE, note.corps):
        note.erreurs.append("le modèle contient encore des repères <…> à remplacer")
    if note.langue == "en":
        if not note.champs.get("titre"):
            note.erreurs.append("champ « titre » vide ou absent")
        controler_format(note, "en")
        return note
    for champ in CHAMPS_OBLIGATOIRES:
        if not note.champs.get(champ):
            note.erreurs.append(f"champ « {champ} » vide ou absent")
    if note.domaine and note.domaine not in DOMAINES:
        note.erreurs.append(f"domaine « {note.domaine} » inconnu (voir DOMAINES)")
    if note.date:
        try:
            dt.date.fromisoformat(note.date)
        except ValueError:
            note.erreurs.append(f"date invalide « {note.date} » (attendu AAAA-MM-JJ)")
    if not (strict or "statut" in note.champs):
        if note.mots < MIN_MOTS:
            note.erreurs.append(f"{note.mots} mots, minimum {MIN_MOTS} : note trop courte")
        return note
    if note.champs.get("statut") not in STATUTS:
        note.erreurs.append(f"statut attendu : {' ou '.join(STATUTS)}")
    if note.champs.get("medium") not in {"oui", "non"}:
        note.erreurs.append("champ « medium » attendu : oui ou non")
    if not note.champs.get("depot", "").startswith(DEPOT_GITHUB):
        note.erreurs.append(f"champ « depot » attendu : lien {DEPOT_GITHUB}…")
    controler_format(note, "fr")
    if not note.anglaise.exists():
        note.erreurs.append(f"version anglaise absente ({note.anglaise.name})")
    else:
        note.erreurs += [f"EN : {e}" for e in lire_note(note.anglaise).erreurs]
    return note


def mots_interdits() -> list[str]:
    if not FICHIER_MOTS_INTERDITS.exists():
        return []
    lignes = FICHIER_MOTS_INTERDITS.read_text(encoding="utf-8").splitlines()
    return [m.strip() for m in lignes if m.strip() and not m.lstrip().startswith("#")]


def controler_confidentialite(note: Note) -> list[str]:
    texte = note.chemin.read_text(encoding="utf-8")
    if note.langue == "fr" and note.anglaise.exists():
        texte += "\n" + note.anglaise.read_text(encoding="utf-8")
    alertes = [
        f"{nom} détecté(e)" for nom, motif in MOTIFS_SECRETS.items() if re.search(motif, texte)
    ]
    alertes += [
        f"mot interdit « {mot} »"
        for mot in mots_interdits()
        if re.search(rf"(?i)\b{re.escape(mot)}\b", texte)
    ]
    return alertes


def notes_publiees() -> list[Note]:
    return [
        lire_note(p) for p in sorted(DOSSIER_NOTES.rglob("*.md")) if not p.name.endswith(".en.md")
    ]


def notes_en_attente() -> list[Note]:
    if not DOSSIER_ATTENTE.exists():
        return []
    return [
        lire_note(p, strict=True)
        for p in sorted(DOSSIER_ATTENTE.glob("*.md"))
        if p.name != "README.md" and not p.name.endswith(".en.md")
    ]


def doublons(note: Note, publiees: list[Note]) -> list[str]:
    raisons = []
    for p in publiees:
        if slugifier(p.titre) == slugifier(note.titre):
            raisons.append(f"même titre que {p.relatif}")
        elif p.empreinte == note.empreinte:
            raisons.append(f"même contenu que {p.relatif}")
    return raisons


def choisir(candidates: list[Note], publiees: list[Note]) -> Note | None:
    """Note validée dont le domaine attend depuis le plus longtemps (alternance)."""
    if not candidates:
        return None
    derniere: dict[str, str] = {}
    for p in publiees:
        derniere[p.domaine] = max(derniere.get(p.domaine, ""), p.date)
    dernier_domaine = max(publiees, key=lambda p: (p.date, p.relatif)).domaine if publiees else ""
    autres = [c for c in candidates if c.domaine != dernier_domaine] or candidates
    return min(autres, key=lambda c: (derniere.get(c.domaine, ""), c.chemin.name))


def creer(titre: str, domaine: str, tags: list[str]) -> Path:
    """Crée le brouillon français et son pendant anglais, à rédiger puis à valider."""
    if domaine not in DOMAINES:
        raise ValueError(f"domaine inconnu : {domaine}. Choix : {', '.join(DOMAINES)}")
    DOSSIER_ATTENTE.mkdir(exist_ok=True)
    chemin = DOSSIER_ATTENTE / f"{slugifier(titre)}.md"
    if chemin.exists():
        raise FileExistsError(f"{chemin.relative_to(RACINE).as_posix()} existe déjà")
    sections = {
        langue: "".join(f"## {i}. {t}\n\n<{repere}>\n\n" for i, t in enumerate(noms, 1))
        for (langue, noms), repere in zip(SECTIONS.items(), ("À rédiger", "To write"), strict=True)
    }
    chemin.write_text(
        f"---\ntitre: {titre}\ndate: {maintenant().date().isoformat()}\ndomaine: {domaine}\n"
        f"tags: [{', '.join(tags)}]\nstatut: en cours\nmedium: non\ndepot: {DEPOT_GITHUB}\n"
        f"valide: non\n---\n\n{sections['fr']}",
        encoding="utf-8",
        newline="\n",
    )
    Note(chemin).anglaise.write_text(
        f"---\ntitre: {titre}\nlangue: en\n---\n\n{sections['en']}", encoding="utf-8", newline="\n"
    )
    return chemin


def generer_index(publiees: list[Note]) -> str:
    valides = sorted((n for n in publiees if not n.erreurs), key=lambda n: n.date, reverse=True)
    lignes = [
        "# Index des notes",
        "",
        (
            f"{len(valides)} notes. Fichier généré par `python scripts/notes.py index` : "
            "ne pas le modifier à la main."
        ),
        "",
        "## Par domaine",
        "",
    ]
    for d in DOMAINES:
        du_domaine = [n for n in valides if n.domaine == d]
        liens = ", ".join(f"[{n.titre}]({n.relatif})" for n in du_domaine) or "—"
        lignes.append(f"- **{d}** ({len(du_domaine)}) : {liens}")
    lignes += ["", "## Par mois", ""]
    mois_courant = None
    for n in valides:
        mois = n.date[:7]
        if mois != mois_courant:
            lignes += ([""] if mois_courant else []) + [f"### {mois}", ""]
            mois_courant = mois
        anglais = (
            f" · [EN]({n.anglaise.relative_to(RACINE).as_posix()})" if n.anglaise.exists() else ""
        )
        lignes.append(
            f"- {n.date} · [{n.titre}]({n.relatif}){anglais} · {n.domaine} · {', '.join(n.tags)}"
        )
    return "\n".join(lignes) + "\n"


def git(*args: str) -> str:
    resultat = subprocess.run(
        ["git", *args], check=False, cwd=RACINE, capture_output=True, text=True, encoding="utf-8"
    )
    if resultat.returncode != 0:
        raise RuntimeError(f"git {' '.join(args)} : {resultat.stderr.strip()}")
    return resultat.stdout


def journaliser(ligne: str, jour: dt.date) -> Path:
    DOSSIER_JOURNAL.mkdir(exist_ok=True)
    chemin = DOSSIER_JOURNAL / f"{jour:%Y}.md"
    if not chemin.exists():
        chemin.write_text(
            f"# Journal des publications {jour:%Y}\n\n"
            "| Date | Note | Domaine | Contrôles |\n|---|---|---|---|\n",
            encoding="utf-8",
            newline="\n",
        )
    with chemin.open("a", encoding="utf-8", newline="\n") as f:
        f.write(ligne + "\n")
    return chemin


def deja_publie(jour: dt.date) -> bool:
    return any(p.date == jour.isoformat() for p in notes_publiees())


def publier(pousser: bool, essai: bool) -> int:
    jour = maintenant().date()
    print(f"[{maintenant():%Y-%m-%d %H:%M %Z}] Publication : début")
    if deja_publie(jour):
        print("Une note est déjà publiée aujourd'hui : rien à faire.")
        return 0
    publiees = notes_publiees()
    attente = notes_en_attente()
    print(
        f"File d'attente : {len(attente)} note(s), dont {sum(n.valide for n in attente)} validée(s)."
    )
    candidates = []
    for n in attente:
        if not n.valide:
            continue
        problemes = n.erreurs + doublons(n, publiees) + controler_confidentialite(n)
        if problemes:
            print(f"Écartée {n.relatif} : {'; '.join(problemes)}")
        else:
            candidates.append(n)
    note = choisir(candidates, publiees)
    if note is None:
        print("Aucune note validée et conforme : aucun commit.")
        return 0
    print(f"Retenue : {note.relatif} ({note.domaine})")
    if essai:
        print("Mode essai : aucun fichier modifié.")
        return 0

    dossier = DOSSIER_NOTES / f"{jour:%Y}" / f"{jour:%m}"
    dossier.mkdir(parents=True, exist_ok=True)
    fichiers = [note.chemin] + ([note.anglaise] if note.anglaise.exists() else [])
    ajoutes = []
    for source in fichiers:
        cible = dossier / f"{jour.isoformat()}-{source.name}"
        contenu = source.read_text(encoding="utf-8").replace("\r\n", "\n")
        contenu = re.sub(r"(?m)^date: .*$", f"date: {jour.isoformat()}", contenu, count=1)
        contenu = re.sub(r"(?m)^valide: .*\n", "", contenu, count=1)
        contenu = contenu.replace(
            "](../img/", "](../../../img/"
        )  # schémas : chemin depuis notes/AAAA/MM/
        cible.write_text(contenu, encoding="utf-8", newline="\n")
        relatif = source.relative_to(RACINE).as_posix()
        if git("ls-files", "--", relatif).strip():
            git("rm", "-q", "--", relatif)
        else:
            source.unlink()
        ajoutes.append(cible.relative_to(RACINE).as_posix())
    destination = dossier / f"{jour.isoformat()}-{note.chemin.name}"
    publiee = lire_note(destination)
    journal = journaliser(
        f"| {jour.isoformat()} | [{publiee.titre}](../{publiee.relatif}) | {publiee.domaine} | "
        "en-tête, longueur, doublons, secrets |",
        jour,
    )
    FICHIER_INDEX.write_text(generer_index(notes_publiees()), encoding="utf-8", newline="\n")
    git("add", "--", *ajoutes, journal.relative_to(RACINE).as_posix(), "INDEX.md")
    git("commit", "-q", "-m", f"note({slugifier(publiee.domaine)}): {publiee.titre}")
    print(f"Commit : {publiee.relatif}")
    if pousser:
        git("push", "-q")
        print("Envoyé sur GitHub.")
    print("Publication : fin")
    return 0


def verifier() -> int:
    alertes = 0
    publiees = notes_publiees()
    for n in publiees:
        problemes = n.erreurs + controler_confidentialite(n)
        if problemes:
            alertes += 1
            print(f"KO {n.relatif} : {'; '.join(problemes)}")
    attente = notes_en_attente()
    for n in attente:
        secrets = controler_confidentialite(n)
        if secrets:
            alertes += 1
            print(f"KO {n.relatif} : {'; '.join(secrets)}")
        etat = "validée" if n.valide else "à relire"
        infos = f"{n.champs.get('statut', '?')} · {n.mots} mots · Medium : {n.champs.get('medium', '?')}"
        print(
            f"File d'attente · {n.relatif} · {etat} · {infos} · {'; '.join(n.erreurs) or 'conforme'}"
        )
    print(f"{len(publiees)} notes publiées, {len(attente)} en attente, {alertes} alerte(s).")
    return 1 if alertes else 0


def main(argv: list[str] | None = None) -> int:
    parseur = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sous = parseur.add_subparsers(dest="commande", required=True)
    p_nouv = sous.add_parser("nouvelle", help="créer un brouillon dans file-attente/")
    p_nouv.add_argument("titre")
    p_nouv.add_argument("--domaine", required=True, choices=DOMAINES)
    p_nouv.add_argument("--tags", default="", help="sujets séparés par des virgules")
    sous.add_parser("verifier", help="vérifier les notes publiées et la file d'attente")
    sous.add_parser("index", help="régénérer INDEX.md")
    p_pub = sous.add_parser("publier", help="publier la prochaine note validée")
    p_pub.add_argument("--push", action="store_true", help="envoyer sur GitHub après le commit")
    p_pub.add_argument(
        "--dry-run", action="store_true", help="afficher le choix sans rien modifier"
    )
    args = parseur.parse_args(argv)

    if args.commande == "nouvelle":
        tags = [t.strip() for t in args.tags.split(",") if t.strip()]
        chemin = creer(args.titre, args.domaine, tags)
        print(f"Brouillon créé : {chemin.relative_to(RACINE).as_posix()} (valide: non)")
        return 0
    if args.commande == "verifier":
        return verifier()
    if args.commande == "index":
        FICHIER_INDEX.write_text(generer_index(notes_publiees()), encoding="utf-8", newline="\n")
        print("INDEX.md régénéré.")
        return 0
    return publier(args.push, args.dry_run)


if __name__ == "__main__":
    sys.exit(main())
