"""Génère img/entete.svg et img/entete-sombre.svg (bandeau du README)."""

from pathlib import Path

# Chaque domaine : une liste de groupes ; chaque groupe commence une nouvelle ligne
# et passe lui-même à la ligne s'il dépasse la largeur de la colonne.
DOMAINES = [
    (
        "Business Intelligence",
        [
            ["QlikView", "Qlik Sense", "Qlik Cloud"],
            ["Power BI", "Spotfire", "IronPython"],
            ["Augmented BI"],
        ],
    ),
    (
        "Data Engineering",
        [
            ["Python", "SQL", "Spark"],
            ["Apache Airflow", "PostgreSQL"],
            ["BigQuery", "Snowflake"],
            ["ETL", "Medallion Architecture"],
        ],
    ),
    (
        "Software Engineering",
        [
            ["FastAPI", "REST API", "React"],
            ["Next.js", "TypeScript", "Tailwind"],
            ["Pydantic", "Pytest", "Playwright"],
        ],
    ),
    (
        "Cloud Engineering",
        [
            ["AWS", "GCP", "Kubernetes", "Terraform"],
            ["Cloud Run", "Cloud Shell", "Cloud Build"],
            ["Artifact Registry", "Cloudflare R2"],
            ["Vercel", "Docker"],
        ],
    ),
    ("GenAI", [["OpenAI", "Claude", "Mistral", "Ollama"], ["RAG", "pgvector", "Docling"]]),
    (
        "Agentic AI",
        [
            ["LangGraph", "LangChain"],
            ["MCP", "Agents Hermes"],
            ["Human-in-the-loop"],
            ["Multi-Agent Orchestration"],
        ],
    ),
    (
        "DataOps & Observability",
        [
            ["CI/CD", "GitHub Actions"],
            ["Grafana", "Prometheus"],
            ["OpenTelemetry", "FinOps"],
            ["Root Cause Analysis"],
        ],
    ),
    (
        "Governance & Security",
        [
            ["Secret Manager", "Data Quality"],
            ["RBAC", "ABAC", "Audit trail"],
            ["Gitleaks", "pip-audit", "RGPD"],
        ],
    ),
]
THEMES = {
    "entete-sombre.svg": {
        "fond": "#000000",
        "carte": "#0d1117",
        "titre": "#f0f6fc",
        "texte": "#9198a1",
        "trait": "#30363d",
        "petit": "#7d8590",
    },
    "entete.svg": {
        "fond": "#f6f8fa",
        "carte": "#ffffff",
        "titre": "#1f2328",
        "texte": "#59636e",
        "trait": "#d0d7de",
        "petit": "#6e7781",
    },
}
# Textes par langue ; pour l'anglais, quelques technos sont aussi traduites.
LANGUES = {
    "": {
        "titre": "Du besoin métier à la solution technique.",
        "role": "Consultant BI &amp; Data · Qlik · Agentic AI",
        "sous_titre": "Conception, développement et déploiement de solutions Data &amp; IA intégrant sécurité, gouvernance et observabilité.",
        "traduction": {},
    },
    "-en": {
        "titre": "From business needs to working solutions.",
        "role": "BI &amp; Data Consultant · Qlik · Agentic AI",
        "sous_titre": "Design, development and deployment of Data &amp; AI solutions with built-in security, governance and observability.",
        "traduction": {"Agents Hermes": "Hermes agents", "RGPD": "GDPR"},
    },
}
X0, LARG_COL, COLS, T_DOM, T_TECH, INTERLIGNE = 100, 270, 4, 21, 16, 22


def largeur(texte: str, taille: int) -> float:
    return sum(0.27 if c in " ·.il|I" else 0.5 for c in texte) * taille


def couper(techs: list[str], maxi: float) -> list[str]:
    lignes, courante = [], ""
    for t in techs:
        essai = f"{courante} · {t}" if courante else t
        if largeur(essai, T_TECH) <= maxi:
            courante = essai
        else:
            lignes.append(courante)
            courante = t
    return lignes + [courante]


def esc(s: str) -> str:
    return s.replace("&", "&amp;")


def svg(c: dict, langue: dict) -> str:
    blocs, y_rang, hauteur_rang = [], 375, 0
    for i, (dom, techs) in enumerate(DOMAINES):
        col = i % COLS
        if col == 0 and i:
            y_rang += hauteur_rang + 50
            hauteur_rang = 0
        x = X0 + col * LARG_COL
        tr = langue["traduction"]
        groupes = [[tr.get(t, t) for t in g] for g in techs]
        lignes = [ligne for groupe in groupes for ligne in couper(groupe, LARG_COL - 22)]
        blocs.append(
            f'<text x="{x}" y="{y_rang}" font-size="{T_DOM}" font-weight="600" fill="{c["titre"]}">{esc(dom)}</text>'
        )
        for j, l in enumerate(lignes):
            blocs.append(
                f'<text x="{x}" y="{y_rang + 28 + j * INTERLIGNE}" font-size="{T_TECH}" fill="{c["petit"]}">{esc(l)}</text>'
            )
        hauteur_rang = max(hauteur_rang, 28 + (len(lignes) - 1) * INTERLIGNE)
    h = y_rang + hauteur_rang + 70
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="1280" height="{h + 40}" viewBox="0 0 1280 {h + 40}">
  <rect width="1280" height="{h + 40}" fill="{c["fond"]}"/>
  <rect x="40" y="40" width="1200" height="{h - 40}" rx="28" fill="{c["carte"]}"/>
  <g font-family="Segoe UI, Helvetica, Arial, sans-serif">
    <text x="100" y="135" font-size="28" font-weight="600" fill="#2f81f7" letter-spacing="1.5">DATA &amp; AI SOLUTIONS ENGINEERING</text>
    <text x="1180" y="122" text-anchor="end" font-size="24" font-weight="700" fill="{c["titre"]}">Cédric NANA</text>
    <text x="1180" y="150" text-anchor="end" font-size="17" fill="{c["texte"]}">{langue["role"]}</text>
    <text x="100" y="215" font-size="54" font-weight="700" fill="{c["titre"]}">{langue["titre"]}</text>
    <text x="100" y="278" font-size="21" font-style="italic" fill="{c["texte"]}">{langue["sous_titre"]}</text>
    <rect x="100" y="320" width="1080" height="2" fill="{c["trait"]}"/>
    {chr(10).join("    " + b for b in blocs).strip()}
  </g>
</svg>
"""


if __name__ == "__main__":
    ici = Path(__file__).parent
    for suffixe, langue in LANGUES.items():
        for nom, couleurs in THEMES.items():
            fichier = nom.replace("entete", f"entete{suffixe}", 1)
            (ici / fichier).write_text(svg(couleurs, langue), encoding="utf-8", newline="\n")
            print(f"{fichier} généré")
