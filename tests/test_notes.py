import datetime as dt
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
import notes

CORPS_LONG = " ".join(["mot"] * (notes.MIN_MOTS + 5))


@pytest.fixture
def racine(tmp_path, monkeypatch):
    monkeypatch.setattr(notes, "RACINE", tmp_path)
    monkeypatch.setattr(notes, "DOSSIER_NOTES", tmp_path / "notes")
    return tmp_path


def ecrire(racine: Path, nom: str, entete: str, corps: str) -> Path:
    chemin = racine / "notes" / nom
    chemin.parent.mkdir(parents=True, exist_ok=True)
    chemin.write_text(f"---\n{entete}\n---\n{corps}\n", encoding="utf-8")
    return chemin


def test_slugifier_retire_accents_et_ponctuation():
    assert notes.slugifier("Qlik : chargement incrémental !") == "qlik-chargement-incremental"


def test_note_complete_est_valide(racine):
    chemin = ecrire(racine, "a.md", "titre: A\ndate: 2026-12-13\ntags: [qlik]", CORPS_LONG)
    note = notes.lire_note(chemin)
    assert note.erreurs == []
    assert note.tags == ["qlik"]


def test_note_trop_courte_est_refusee(racine):
    chemin = ecrire(racine, "b.md", "titre: B\ndate: 2026-12-13\ntags: [qlik]", "trop court")
    assert any("trop courte" in e for e in notes.lire_note(chemin).erreurs)


def test_code_ne_compte_pas_dans_les_mots(racine):
    code = "```\n" + CORPS_LONG + "\n```"
    chemin = ecrire(racine, "c.md", "titre: C\ndate: 2026-12-13\ntags: [sql]", code)
    assert notes.lire_note(chemin).mots == 0


def test_champs_et_date_controles(racine):
    chemin = ecrire(racine, "d.md", "titre: D\ndate: 13/12/2026\ntags:", CORPS_LONG)
    erreurs = notes.lire_note(chemin).erreurs
    assert any("tags" in e for e in erreurs)
    assert any("date invalide" in e for e in erreurs)


def test_modele_cree_est_refuse_tant_que_vide(racine):
    chemin = notes.creer("Ma note", ["dbt"], dt.date(2026, 12, 13))
    assert chemin.name == "2026-12-13-ma-note.md"
    assert notes.lire_note(chemin).erreurs  # le modèle seul ne suffit pas


def test_index_ignore_les_notes_invalides(racine):
    ecrire(racine, "ok.md", "titre: OK\ndate: 2026-12-13\ntags: [qlik]", CORPS_LONG)
    ecrire(racine, "ko.md", "titre: KO\ndate: 2026-12-13\ntags: [qlik]", "court")
    index = notes.generer_index(notes.toutes_les_notes())
    assert "1 notes" in index
    assert "[OK]" in index and "[KO]" not in index
