"""Schémas d'architecture des notes : un fichier Draw.io modifiable et son image SVG.

Chaque schéma est décrit une seule fois ci-dessous (blocs et flèches), en français et
en anglais. Le script écrit, dans img/notes/ :
    <nom>.drawio      à ouvrir et retoucher dans draw.io (app.diagrams.net)
    <nom>.svg         l'image affichée dans la note
    <nom>.en.drawio / <nom>.en.svg   la version anglaise

Usage : python scripts/schemas.py
"""

from __future__ import annotations

from html import escape
from pathlib import Path

RACINE = Path(__file__).resolve().parent.parent
SORTIE = RACINE / "img" / "notes"
L, H, ECART_X, ECART_Y, MARGE = 150, 62, 42, 46, 20
COULEURS = {
    "bloc": ("#f6f8fa", "#2f81f7"),
    "controle": ("#fff8c5", "#9a6700"),
    "alerte": ("#ffebe9", "#cf222e"),
    "sortie": ("#dafbe1", "#1a7f37"),
}

# Un bloc : (identifiant, colonne, rangée, type, libellé FR, libellé EN).
# Une flèche : (de, vers, pointillé, libellé FR, libellé EN).
SCHEMAS = {
    "portes-qualite-airflow": {
        "blocs": [
            ("b", 0, 0, "bloc", "Bronze|tickets JSON bruts", "Bronze|raw JSON tickets"),
            ("s", 1, 0, "bloc", "Silver|lignes article", "Silver|item lines"),
            (
                "r1",
                2,
                0,
                "controle",
                "Porte RC01|bronze = silver, par devise",
                "Gate RC01|bronze = silver, by currency",
            ),
            ("g", 3, 0, "bloc", "Gold|3 tables + étoile", "Gold|3 tables + star"),
            (
                "r2",
                4,
                0,
                "controle",
                "Porte RC02|silver = gold, par devise",
                "Gate RC02|silver = gold, by currency",
            ),
            ("p", 5, 0, "sortie", "Power BI|bandeau de fraîcheur", "Power BI|freshness banner"),
            (
                "a",
                3,
                1,
                "alerte",
                "Écart détecté|mail KO, DAG arrêté",
                "Gap found|KO mail, DAG stops",
            ),
        ],
        "fleches": [
            ("b", "s", False, "", ""),
            ("s", "r1", False, "", ""),
            ("r1", "g", False, "OK", "OK"),
            ("g", "r2", False, "", ""),
            ("r2", "p", False, "OK", "OK"),
            ("r1", "a", True, "KO", "KO"),
            ("r2", "a", True, "KO", "KO"),
        ],
    },
    "conversion-verifiee-mistral": {
        "blocs": [
            (
                "c",
                0,
                0,
                "bloc",
                "Expression Spotfire|+ modèle Qlik",
                "Spotfire expression|+ Qlik model",
            ),
            ("m", 1, 0, "bloc", "Mistral|convertir.py", "Mistral|convertir.py"),
            (
                "q",
                2,
                0,
                "bloc",
                "Qlik Sense|exécute l'expression",
                "Qlik Sense|runs the expression",
            ),
            ("v", 3, 0, "controle", "Comparaison|valeur attendue", "Comparison|expected value"),
            ("o", 4, 0, "sortie", "Conforme", "Compliant"),
            (
                "e",
                3,
                1,
                "alerte",
                "Après 2 corrections|réécriture manuelle",
                "After 2 corrections|manual rewrite",
            ),
        ],
        "fleches": [
            ("c", "m", False, "", ""),
            ("m", "q", False, "", ""),
            ("q", "v", False, "", ""),
            ("v", "o", False, "égal", "equal"),
            ("v", "m", True, "constat de Qlik", "Qlik's feedback"),
            ("v", "e", True, "toujours KO", "still KO"),
        ],
    },
    "ingestion-cloud-first": {
        "blocs": [
            ("d", 0, 0, "bloc", "Documents|PDF", "Documents|PDF"),
            ("r", 1, 0, "bloc", "Cloudflare R2|raw/", "Cloudflare R2|raw/"),
            ("j", 2, 0, "bloc", "Cloud Run Job|worker Docling", "Cloud Run Job|Docling worker"),
            ("p", 3, 0, "bloc", "Cloudflare R2|processed/", "Cloudflare R2|processed/"),
            ("v", 4, 0, "sortie", "PostgreSQL|+ pgvector", "PostgreSQL|+ pgvector"),
            (
                "a",
                1,
                1,
                "controle",
                "Artifact Registry|image par digest",
                "Artifact Registry|image by digest",
            ),
            ("k", 3, 1, "controle", "Secret Manager|clés R2", "Secret Manager|R2 keys"),
        ],
        "fleches": [
            ("d", "r", False, "", ""),
            ("r", "j", False, "", ""),
            ("j", "p", False, "", ""),
            ("p", "v", False, "", ""),
            ("a", "j", True, "image", "image"),
            ("k", "j", True, "secrets", "secrets"),
        ],
    },
    "acces-avant-recherche": {
        "blocs": [
            ("i", 0, 0, "bloc", "Question|+ identité", "Question|+ identity"),
            ("acl", 1, 0, "controle", "ACL|pays, BU", "ACL|country, BU"),
            ("rbac", 2, 0, "controle", "RBAC|rôle", "RBAC|role"),
            ("abac", 3, 0, "controle", "ABAC|habilitation", "ABAC|clearance"),
            (
                "s",
                4,
                0,
                "bloc",
                "Recherche hybride|texte + vecteurs",
                "Hybrid search|text + vectors",
            ),
            ("l", 5, 0, "sortie", "Claude|réponse sourcée", "Claude|sourced answer"),
            (
                "j",
                2,
                1,
                "alerte",
                "Journal d'audit|profil audit seul",
                "Audit journal|audit profile only",
            ),
        ],
        "fleches": [
            ("i", "acl", False, "", ""),
            ("acl", "rbac", False, "", ""),
            ("rbac", "abac", False, "", ""),
            ("abac", "s", False, "", ""),
            ("s", "l", False, "contexte autorisé", "authorized context"),
            ("i", "j", True, "chaque question", "every question"),
        ],
    },
    "proxy-lecture-seule": {
        "blocs": [
            ("n", 0, 0, "bloc", "Navigateur|Pipeline Lens", "Browser|Pipeline Lens"),
            ("p", 1, 0, "controle", "Proxy local|GET seulement", "Local proxy|GET only"),
            ("a", 2, 0, "sortie", "API REST|Airflow 3", "REST API|Airflow 3"),
            ("x", 1, 1, "alerte", "Écriture refusée|405", "Write refused|405"),
            (
                "r",
                2,
                1,
                "controle",
                "Rejeu contrôlé|simuler, confirmer",
                "Controlled replay|simulate, confirm",
            ),
        ],
        "fleches": [
            ("n", "p", False, "", ""),
            ("p", "a", False, "jeton JWT", "JWT token"),
            ("p", "x", True, "POST, PATCH…", "POST, PATCH…"),
            ("p", "r", True, "seule exception", "only exception"),
            ("r", "a", False, "", ""),
        ],
    },
}


def position(col: int, rang: int) -> tuple[int, int]:
    return MARGE + col * (L + ECART_X), MARGE + 16 + rang * (H + ECART_Y)


def trace(src: tuple, dst: tuple) -> tuple[list[tuple[float, float]], tuple[float, float]]:
    """Points d'une flèche orthogonale et position de son libellé."""
    (x1, y1), (x2, y2) = position(src[1], src[2]), position(dst[1], dst[2])
    if src[2] == dst[2] and dst[1] > src[1]:  # même rangée, vers la droite
        pts = [(x1 + L, y1 + H / 2), (x2, y2 + H / 2)]
        return pts, ((pts[0][0] + pts[1][0]) / 2, y1 + H / 2 - 6)
    if src[2] == dst[2]:  # retour en arrière : par-dessus les blocs
        haut = y1 - 14
        pts = [(x1 + L / 2, y1), (x1 + L / 2, haut), (x2 + L / 2, haut), (x2 + L / 2, y2)]
        return pts, ((x1 + x2 + L) / 2, haut - 4)
    if dst[2] > src[2]:  # vers la rangée du dessous
        milieu = y1 + H + ECART_Y / 2
        pts = [(x1 + L / 2, y1 + H), (x1 + L / 2, milieu), (x2 + L / 2, milieu), (x2 + L / 2, y2)]
        return pts, ((x1 + x2 + L) / 2, milieu - 4)
    milieu = y2 + H + ECART_Y / 2  # vers la rangée du dessus
    pts = [(x1 + L / 2, y1), (x1 + L / 2, milieu), (x2 + L / 2, milieu), (x2 + L / 2, y2 + H)]
    return pts, ((x1 + x2 + L) / 2, milieu - 4)


def svg(schema: dict, langue: int) -> str:
    blocs = {b[0]: b for b in schema["blocs"]}
    largeur = MARGE * 2 + (max(b[1] for b in blocs.values()) + 1) * (L + ECART_X) - ECART_X
    hauteur = MARGE * 2 + 16 + (max(b[2] for b in blocs.values()) + 1) * (H + ECART_Y) - ECART_Y
    morceaux = [
        (
            f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {largeur} {hauteur}" '
            f'width="{largeur}" height="{hauteur}" font-family="Segoe UI, Helvetica, Arial, sans-serif">'
        ),
        f'<rect width="{largeur}" height="{hauteur}" rx="10" fill="#ffffff"/>',
        (
            '<defs><marker id="f" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" '
            'orient="auto"><path d="M0 0 10 5 0 10z" fill="#57606a"/></marker></defs>'
        ),
    ]
    for de, vers, pointille, *libelles in schema["fleches"]:
        pts, (lx, ly) = trace(blocs[de], blocs[vers])
        tirets = ' stroke-dasharray="5 4"' if pointille else ""
        chemin = " ".join(f"{x:.0f},{y:.0f}" for x, y in pts)
        morceaux.append(
            f'<polyline points="{chemin}" fill="none" stroke="#57606a" stroke-width="1.4"'
            f'{tirets} marker-end="url(#f)"/>'
        )
        if libelles[langue]:
            morceaux.append(
                f'<text x="{lx:.0f}" y="{ly:.0f}" font-size="11" fill="#57606a" '
                f'text-anchor="middle">{escape(libelles[langue])}</text>'
            )
    for ident, col, rang, genre, *libelles in schema["blocs"]:
        x, y = position(col, rang)
        fond, trait = COULEURS[genre]
        titre, _, detail = libelles[langue].partition("|")
        morceaux.append(
            f'<rect x="{x}" y="{y}" width="{L}" height="{H}" rx="8" fill="{fond}" stroke="{trait}" '
            'stroke-width="1.4"/>'
        )
        ty = y + (H / 2 - 4 if detail else H / 2 + 5)
        morceaux.append(
            f'<text x="{x + L / 2}" y="{ty:.0f}" font-size="13" font-weight="600" fill="#1f2328" '
            f'text-anchor="middle">{escape(titre)}</text>'
        )
        if detail:
            morceaux.append(
                f'<text x="{x + L / 2}" y="{ty + 17:.0f}" font-size="11" fill="#57606a" '
                f'text-anchor="middle">{escape(detail)}</text>'
            )
    morceaux.append("</svg>")
    return "\n".join(morceaux) + "\n"


def drawio(nom: str, schema: dict, langue: int) -> str:
    cellules = ['<mxCell id="0"/>', '<mxCell id="1" parent="0"/>']
    for ident, col, rang, genre, *libelles in schema["blocs"]:
        x, y = position(col, rang)
        fond, trait = COULEURS[genre]
        titre, _, detail = libelles[langue].partition("|")
        valeur = f"<b>{escape(titre)}</b>" + (f"<br>{escape(detail)}" if detail else "")
        style = (
            f"rounded=1;whiteSpace=wrap;html=1;fillColor={fond};strokeColor={trait};"
            "fontColor=#1f2328;fontSize=12;"
        )
        cellules.append(
            f'<mxCell id="{ident}" value="{escape(valeur)}" style="{style}" vertex="1" parent="1">'
            f'<mxGeometry x="{x}" y="{y}" width="{L}" height="{H}" as="geometry"/></mxCell>'
        )
    for i, (de, vers, pointille, *libelles) in enumerate(schema["fleches"]):
        style = (
            "edgeStyle=orthogonalEdgeStyle;rounded=0;html=1;endArrow=block;strokeColor=#57606a;"
            "fontColor=#57606a;fontSize=11;" + ("dashed=1;" if pointille else "")
        )
        cellules.append(
            f'<mxCell id="e{i}" value="{escape(libelles[langue])}" style="{style}" edge="1" '
            f'parent="1" source="{de}" target="{vers}"><mxGeometry relative="1" as="geometry"/></mxCell>'
        )
    return (
        f'<mxfile host="data-notes"><diagram id="{nom}" name="{nom}"><mxGraphModel grid="1" '
        f'gridSize="10"><root>{"".join(cellules)}</root></mxGraphModel></diagram></mxfile>\n'
    )


def main() -> None:
    SORTIE.mkdir(parents=True, exist_ok=True)
    for nom, schema in SCHEMAS.items():
        for langue, suffixe in ((0, ""), (1, ".en")):
            (SORTIE / f"{nom}{suffixe}.svg").write_text(
                svg(schema, langue), encoding="utf-8", newline="\n"
            )
            (SORTIE / f"{nom}{suffixe}.drawio").write_text(
                drawio(nom, schema, langue), encoding="utf-8", newline="\n"
            )
    print(f"{len(SCHEMAS)} schémas écrits dans img/notes/ (FR et EN, .drawio et .svg).")


if __name__ == "__main__":
    main()
