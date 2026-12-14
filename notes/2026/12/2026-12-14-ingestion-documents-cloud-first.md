---
titre: Ingestion de documents cloud-first — Cloud Run Job, Cloudflare R2 et aucun secret dans Git
date: 2026-12-14
domaine: Cloud Engineering
tags: [gcp, cloud-run, cloudflare-r2, docling, secret-manager, docker]
statut: en cours
medium: non
depot: https://github.com/cnanaj-wq/RAG-Enterprise-Lab
---

## 1. Problématique

Un système RAG d'entreprise doit lire des milliers de documents : contrats, procédures, grilles tarifaires. Les analyser sur un poste de développeur pose trois problèmes : le corpus complet n'a rien à faire sur un PC, l'extraction (OCR, tableaux) demande de la mémoire, et les clés d'accès au stockage finissent trop souvent dans un fichier versionné.

## 2. Contexte

Dans `RAG-Enterprise-Lab`, le catalogue simulé modélise 5 000 ressources documentaires. L'architecture est pensée cloud-first : le poste de travail sert à développer, pas à stocker ni à traiter le corpus. L'extraction des documents est confiée à Docling, une bibliothèque open source qui convertit des PDF en texte structuré.

## 3. Solution technique

Le traitement tourne dans un job Cloud Run, une exécution éphémère qui démarre, traite un lot de documents et s'arrête. Les documents bruts sont lus dans un bucket Cloudflare R2 (`raw/`), le résultat est écrit dans `processed/` ; le bucket compte aussi un dossier `quarantine/`. Les clés R2 ne sont jamais dans le dépôt : Secret Manager les injecte au moment de l'exécution.

```yaml
env:
  - name: R2_ACCESS_KEY_ID
    valueFrom: { secretKeyRef: { name: r2-access-key-id, key: latest } }
  - name: LIMIT
    value: "50" # progression 1 -> 10 -> 50 -> 500 -> 5000, voir docs/ingestion
```

## 4. Architecture ou implémentation

![Ingestion cloud-first : R2, Cloud Run Job, R2, PostgreSQL et pgvector](../../../img/notes/ingestion-cloud-first.svg)

Schéma modifiable : [ingestion-cloud-first.drawio](../../../img/notes/ingestion-cloud-first.drawio).

Cloud Build construit l'image du worker et la publie dans Artifact Registry ; le job la référence par son empreinte (`@sha256`), ce qui garantit que l'image exécutée est bien celle qui a été construite. Le job est limité à 15 minutes, 2 processeurs et 8 Go de mémoire, sans redémarrage automatique. PyTorch est installé dans sa version CPU, car le job n'a pas de GPU. Les textes extraits alimentent ensuite PostgreSQL avec l'extension pgvector. Cloud Shell sert à administrer et diagnostiquer, il ne fait pas partie de l'exécution.

## 5. Résultats obtenus ou attendus

Obtenu : une chaîne d'ingestion qui tourne sans secret dans Git et sans corpus sur le poste, avec des images traçables. La démonstration interactive repose sur un sous-ensemble contrôlé de documents réellement analysés, découpés et indexés. Attendu : la montée en volume par paliers, de 1 à 10, 50, 500 puis 5 000 documents. Le dépôt est réglé sur le palier de 50 : c'est la partie en cours.

## 6. Limites et enseignements

Le corpus est synthétique. Le passage aux paliers supérieurs dira si 15 minutes et 8 Go suffisent par lot, ou s'il faut paralléliser les tâches du job.

Enseignement : la montée en charge par paliers est plus utile qu'un essai sur tout le corpus. Chaque palier révèle un problème différent (format de fichier, mémoire, durée) tant qu'il coûte encore peu à corriger.

## 7. Références et dépôt GitHub

- Dépôt : [cnanaj-wq/RAG-Enterprise-Lab](https://github.com/cnanaj-wq/RAG-Enterprise-Lab)
- Google Cloud, créer des jobs Cloud Run : [Create jobs](https://cloud.google.com/run/docs/create-jobs)
- Google Cloud, secrets dans un job Cloud Run : [Configure secrets for jobs](https://cloud.google.com/run/docs/configuring/jobs/secrets)
- Cloudflare R2, compatibilité avec l'API S3 : [S3 API compatibility](https://developers.cloudflare.com/r2/api/s3/api/)
- Docling, dépôt officiel : [docling-project/docling](https://github.com/docling-project/docling)
