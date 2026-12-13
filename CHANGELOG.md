# Journal des changements

Format : [Keep a Changelog](https://keepachangelog.com/fr/1.1.0/). Versions : [SemVer](https://semver.org/lang/fr/).

## [Non publié]

### Ajouté
- Format des notes en sept sections, en français et en anglais (`<nom>.md` et `<nom>.en.md`), publiées ensemble.
- Contrôle de longueur : 400 à 600 mots par langue, code exclu.
- Champs `statut` (terminé ou en cours), `medium` (candidate à un article Medium) et `depot`.
- Schémas d'architecture Draw.io et SVG générés par `scripts/schemas.py`.
- Vitrine : calendrier des contributions relevé deux fois par jour sur la page publique de GitHub.

## [1.1.0] - 2026-12-13

### Ajouté
- Publication quotidienne par GitHub Actions à 19 h, heure de Paris (gestion heure d'été / heure d'hiver).
- File d'attente `file-attente/` : une note ne part qu'après validation humaine (`valide: oui`).
- Alternance des 8 domaines, une note par jour au plus.
- Contrôles anti-doublons, anti-secrets (motifs + Gitleaks) et liste de mots interdits.
- Journal annuel des publications `journal/AAAA.md` et résumé de chaque exécution dans Actions.
- Pause et reprise par la variable `PUBLICATION_ACTIVE`.

### Retiré
- Tâche planifiée Windows `scripts/planifier.ps1`, remplacée par GitHub Actions.

## [1.0.0] - 2026-12-13

### Ajouté
- Script `scripts/notes.py` : créer une note depuis un modèle, vérifier, régénérer l'index, publier (un commit par note valide, envoi optionnel).
- Tâche planifiée Windows `scripts/planifier.ps1`, heure et jours réglables.
- Contrôle qui refuse les notes sans en-tête complet ou de moins de 80 mots.
- Première note : chargement incrémental Qlik Sense.
