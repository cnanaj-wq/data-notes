import subprocess
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
import notes

AROBASE = chr(64)  # « @ », assemblé pour que les faux secrets ne figurent pas en clair
CORPS = " ".join(["mot"] * (notes.MIN_MOTS + 5))


@pytest.fixture
def depot(tmp_path, monkeypatch):
    for nom, valeur in {
        "RACINE": tmp_path,
        "DOSSIER_NOTES": tmp_path / "notes",
        "DOSSIER_ATTENTE": tmp_path / "file-attente",
        "DOSSIER_JOURNAL": tmp_path / "journal",
        "FICHIER_INDEX": tmp_path / "INDEX.md",
        "FICHIER_MOTS_INTERDITS": tmp_path / "controle" / "mots-interdits.txt",
    }.items():
        monkeypatch.setattr(notes, nom, valeur)
    (tmp_path / "notes").mkdir()
    git = ["git", "-C", str(tmp_path)]
    subprocess.run([*git, "init", "-q", "-b", "main"], check=True)
    subprocess.run([*git, "config", "user.name", "Test"], check=True)
    subprocess.run([*git, "config", "user.email", "test" + AROBASE + "example.com"], check=True)
    return tmp_path


def ecrire(
    dossier: Path,
    nom: str,
    *,
    titre="Note",
    date="2026-12-01",
    domaine="GenAI",
    valide=None,
    corps=CORPS,
) -> Path:
    dossier.mkdir(parents=True, exist_ok=True)
    ligne_valide = f"valide: {valide}\n" if valide else ""
    chemin = dossier / nom
    chemin.write_text(
        f"---\ntitre: {titre}\ndate: {date}\ndomaine: {domaine}\ntags: [test]\n"
        f"{ligne_valide}---\n{corps}\n",
        encoding="utf-8",
    )
    return chemin


def corps_v2(langue: str, mots: int = 450, extra: str = "") -> str:
    sections = notes.SECTIONS[langue]
    par_section = (mots - sum(len(t.split()) + 1 for t in sections)) // len(sections)
    texte = "".join(
        f"## {i}. {t}\n\n{' '.join(['mot'] * par_section)}\n\n" for i, t in enumerate(sections, 1)
    )
    return texte + extra


def ecrire_v2(
    dossier: Path,
    nom: str,
    *,
    titre="Note",
    domaine="GenAI",
    valide="non",
    extra="",
    anglais=True,
    mots=450,
) -> Path:
    dossier.mkdir(parents=True, exist_ok=True)
    chemin = dossier / nom
    chemin.write_text(
        f"---\ntitre: {titre}\ndate: 2026-12-01\ndomaine: {domaine}\ntags: [test]\n"
        f"statut: terminé\nmedium: oui\ndepot: https://github.com/cnanaj-wq/data-notes\n"
        f"valide: {valide}\n---\n\n{corps_v2('fr', mots, extra)}",
        encoding="utf-8",
    )
    if anglais:
        chemin.with_name(nom[:-3] + ".en.md").write_text(
            f"---\ntitre: {titre} EN\nlangue: en\n---\n\n{corps_v2('en', mots, extra)}",
            encoding="utf-8",
        )
    return chemin


def test_slugifier():
    assert notes.slugifier("Qlik : chargement incrémental !") == "qlik-chargement-incremental"


def test_note_complete_valide(depot):
    note = notes.lire_note(ecrire(depot / "notes", "a.md"))
    assert note.erreurs == []


def test_controles_en_tete_et_longueur(depot):
    chemin = ecrire(depot / "notes", "b.md", date="13/12/2026", domaine="Inconnu", corps="court")
    erreurs = " ".join(notes.lire_note(chemin).erreurs)
    assert "date invalide" in erreurs and "domaine" in erreurs and "trop courte" in erreurs


def test_code_non_compte(depot):
    chemin = ecrire(depot / "notes", "c.md", corps="```\n" + CORPS + "\n```")
    assert notes.lire_note(chemin).mots == 0


def test_brouillon_cree_non_valide_et_refuse(depot):
    chemin = notes.creer("Ma note", "GenAI", ["rag"])
    note = notes.lire_note(chemin, strict=True)
    assert chemin.with_name("ma-note.en.md").exists()
    assert not note.valide
    assert any("repères" in e for e in note.erreurs)


@pytest.mark.parametrize(
    "secret",
    [
        "AK" + "IA" + "ABCDEFGHIJKLMNOP",
        "gh" + "p_" + "a" * 36,
        "pass" + "word = Sup3rSecret",
        "postgres://admin:motdepasse" + AROBASE + "serveur/base",
        "contact : jean.dupont" + AROBASE + "entreprise.fr",
        "-----BEGIN RSA " + "PRIVATE KEY-----",
    ],
)
def test_secrets_detectes(depot, secret):
    chemin = ecrire(depot / "notes", "s.md", corps=CORPS + "\n" + secret)
    assert notes.controler_confidentialite(notes.lire_note(chemin))


def test_mots_interdits(depot):
    (depot / "controle").mkdir()
    (depot / "controle" / "mots-interdits.txt").write_text(
        "# clients\nAcmeCorp\n", encoding="utf-8"
    )
    chemin = ecrire(depot / "notes", "m.md", corps=CORPS + " chez AcmeCorp")
    assert notes.controler_confidentialite(notes.lire_note(chemin)) == ["mot interdit « AcmeCorp »"]


def test_doublons(depot):
    publiee = notes.lire_note(ecrire(depot / "notes", "p.md", titre="Même titre"))
    meme_titre = notes.lire_note(ecrire(depot / "file-attente", "q.md", titre="Même   titre"))
    meme_corps = notes.lire_note(ecrire(depot / "file-attente", "r.md", titre="Autre"))
    assert notes.doublons(meme_titre, [publiee])
    assert notes.doublons(meme_corps, [publiee])


def test_alternance_des_domaines(depot):
    publiees = [
        notes.lire_note(
            ecrire(depot / "notes", "1.md", titre="A", date="2026-12-01", domaine="GenAI")
        ),
        notes.lire_note(
            ecrire(depot / "notes", "2.md", titre="B", date="2026-12-02", domaine="Agentic AI")
        ),
    ]
    attente = depot / "file-attente"
    c1 = notes.lire_note(
        ecrire(attente, "x.md", titre="X", domaine="Agentic AI", corps=CORPS + " x")
    )
    c2 = notes.lire_note(ecrire(attente, "y.md", titre="Y", domaine="GenAI", corps=CORPS + " y"))
    c3 = notes.lire_note(
        ecrire(attente, "z.md", titre="Z", domaine="Cloud Engineering", corps=CORPS + " z")
    )
    assert notes.choisir([c1, c2, c3], publiees).titre == "Z"  # domaine jamais publié
    assert notes.choisir([c1, c2], publiees).titre == "Y"  # pas deux fois de suite le même


def test_publication_complete(depot):
    ecrire_v2(depot / "file-attente", "brouillon.md", titre="À relire", extra="a")
    ecrire_v2(
        depot / "file-attente",
        "prete.md",
        titre="Prête",
        valide="oui",
        extra="![Schéma](../img/notes/prete.svg)",
    )
    assert notes.publier(pousser=False, essai=False) == 0
    jour = notes.maintenant().date()
    dossier = depot / "notes" / f"{jour:%Y}" / f"{jour:%m}"
    publiee = dossier / f"{jour.isoformat()}-prete.md"
    texte = publiee.read_text(encoding="utf-8")
    assert publiee.exists() and "valide:" not in texte
    assert "](../../../img/notes/prete.svg)" in texte  # chemin du schéma recalé
    assert (dossier / f"{jour.isoformat()}-prete.en.md").exists()  # version anglaise publiée avec
    assert not (depot / "file-attente" / "prete.md").exists()
    assert not (depot / "file-attente" / "prete.en.md").exists()
    assert (depot / "file-attente" / "brouillon.md").exists()
    assert "Prête" in (depot / "journal" / f"{jour:%Y}.md").read_text(encoding="utf-8")
    log = subprocess.run(
        ["git", "-C", str(depot), "log", "--oneline"], check=False, capture_output=True, text=True
    )
    assert log.stdout.count("\n") == 1
    # Deuxième passage le même jour : aucun nouveau commit.
    ecrire_v2(depot / "file-attente", "autre.md", titre="Autre", valide="oui", extra="c")
    notes.publier(pousser=False, essai=False)
    log = subprocess.run(
        ["git", "-C", str(depot), "log", "--oneline"], check=False, capture_output=True, text=True
    )
    assert log.stdout.count("\n") == 1


def test_rien_a_publier_sans_validation(depot):
    ecrire_v2(depot / "file-attente", "b.md", valide="non")
    assert notes.publier(pousser=False, essai=False) == 0
    log = subprocess.run(
        ["git", "-C", str(depot), "log"], check=False, capture_output=True, text=True
    )
    assert log.returncode != 0  # aucun commit


def test_format_sept_sections_conforme(depot):
    note = notes.lire_note(ecrire_v2(depot / "file-attente", "v2.md"), strict=True)
    assert note.erreurs == []


def test_format_sept_sections_refuse(depot):
    attente = depot / "file-attente"
    courte = notes.lire_note(ecrire_v2(attente, "courte.md", mots=200), strict=True)
    sans_en = notes.lire_note(ecrire_v2(attente, "sans-en.md", anglais=False), strict=True)
    ancien = notes.lire_note(ecrire(attente, "ancien.md"), strict=True)
    assert any("entre 400 et 600" in e for e in courte.erreurs)
    assert any("version anglaise absente" in e for e in sans_en.erreurs)
    assert any("section" in e for e in ancien.erreurs) and any(
        "statut" in e for e in ancien.erreurs
    )


def test_publication_refuse_une_note_hors_format(depot):
    ecrire_v2(depot / "file-attente", "longue.md", valide="oui", mots=700)
    assert notes.publier(pousser=False, essai=False) == 0
    assert (depot / "file-attente" / "longue.md").exists()


def test_index_par_domaine(depot):
    ecrire(depot / "notes", "ok.md", titre="OK", domaine="Business Intelligence")
    ecrire(depot / "notes", "ko.md", titre="KO", corps="court")
    index = notes.generer_index(notes.notes_publiees())
    assert "1 notes" in index and "**Business Intelligence** (1)" in index and "[KO]" not in index
