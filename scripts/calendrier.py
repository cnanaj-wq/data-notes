"""Relève le calendrier public des contributions GitHub pour la vitrine.

Les chiffres viennent de la page publique de GitHub, celle qu'un visiteur
voit sur le profil : rien n'est calculé, ajouté ou lissé ici.
Écrit _data/contributions.json, lu par la page d'accueil.
"""

from __future__ import annotations

import json
import re
import sys
import urllib.request
from datetime import date
from pathlib import Path

COMPTE = "cnanaj-wq"
RACINE = Path(__file__).resolve().parent.parent
SORTIE = RACINE / "_data" / "contributions.json"


def lire(html: str) -> dict:
    infos = {}
    for m in re.finditer(
        r'<tool-tip[^>]*for="(contribution-day-component-[\d-]+)"[^>]*>([^<]*)</tool-tip>', html
    ):
        nombre = re.match(r"(\d+) contribution", m.group(2))
        infos[m.group(1)] = int(nombre.group(1)) if nombre else 0
    jours = []
    for bloc in re.findall(r"<td[^>]*data-date=[^>]*>", html):
        jour = re.search(r'data-date="(\d{4}-\d{2}-\d{2})"', bloc)
        niveau = re.search(r'data-level="(\d)"', bloc)
        ident = re.search(r'id="(contribution-day-component-[\d-]+)"', bloc)
        if jour and niveau and ident:
            jours.append(
                {"d": jour.group(1), "n": infos.get(ident.group(1), 0), "l": int(niveau.group(1))}
            )
    jours.sort(key=lambda j: j["d"])
    total = re.search(
        r'id="js-contribution-activity-description"[^>]*>\s*([\d,]+)\s*contribution', html
    )
    if not jours or not total:
        raise ValueError("calendrier introuvable dans la page GitHub")
    debut = date.fromisoformat(jours[0]["d"])
    decalage = (debut.weekday() + 1) % 7  # semaines commençant le dimanche, comme GitHub
    mois = []
    for i, j in enumerate(jours):
        jd = date.fromisoformat(j["d"])
        if jd.day == 1 or i == 0:
            mois.append({"c": (i + decalage) // 7 + 1, "m": jd.month})
    if len(mois) > 1 and mois[1]["c"] - mois[0]["c"] < 3:
        mois.pop(0)  # premier mois trop court pour porter une étiquette
    return {
        "compte": COMPTE,
        "total": int(total.group(1).replace(",", "")),
        "decalage": decalage,
        "semaines": (len(jours) + decalage + 6) // 7,
        "mois": mois,
        "jours": jours,
    }


def main() -> int:
    requete = urllib.request.Request(
        f"https://github.com/users/{COMPTE}/contributions", headers={"User-Agent": "data-notes"}
    )
    with urllib.request.urlopen(requete, timeout=30) as reponse:
        donnees = lire(reponse.read().decode("utf-8"))
    if len(donnees["jours"]) < 300:
        print(f"Calendrier incomplet ({len(donnees['jours'])} jours) : fichier inchangé.")
        return 1
    texte = json.dumps(donnees, ensure_ascii=False, separators=(",", ":")) + "\n"
    SORTIE.parent.mkdir(exist_ok=True)
    SORTIE.write_text(texte, encoding="utf-8", newline="\n")
    actifs = sum(1 for j in donnees["jours"] if j["n"])
    print(f"Calendrier relevé : {donnees['total']} contributions, {actifs} jours actifs.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
