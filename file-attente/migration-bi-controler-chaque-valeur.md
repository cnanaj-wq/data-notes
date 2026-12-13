---
titre: Migration Spotfire vers Qlik Sense — contrôler chaque valeur, pas seulement chaque formule
date: 2026-12-13
domaine: Business Intelligence
tags: [qlik-sense, spotfire, migration, sql, qualite-des-donnees]
statut: terminé
medium: oui
medium_priorite: 4
medium_sujet: Spotfire to Qlik Sense — Automated Regression Testing
depot: https://github.com/cnanaj-wq/migration-spotfire-qlik-sense
valide: oui
---

## 1. Problématique

Une migration BI réussie ne se juge pas au nombre de formules converties. Une expression peut être syntaxiquement correcte dans l'outil cible et renvoyer un chiffre faux. Pour un tableau de bord de contrôle de gestion, cette erreur silencieuse est la pire : la direction continue de piloter avec un indicateur qui a l'air juste.

## 2. Contexte

Dans le dépôt `migration-spotfire-qlik-sense`, j'ai migré le même tableau de bord deux fois, de Spotfire vers Qlik Sense Cloud. L'entreprise est fictive (Orvane Distribution) et les données sont générées : 14 892 lignes réparties dans neuf tables CSV. Le tableau couvre cinq domaines : synthèse de direction, chiffre d'affaires et marge, performance des agences, écarts budgétaires, BFR et trésorerie.

- **LAB 01, migration manuelle** : adaptation du modèle, réécriture des expressions, reconstruction des feuilles, sécurité par région.
- **LAB 02, migration automatisée** : extraction des composants Spotfire, conversion des expressions par règles, génération des objets par les API Qlik Sense.

## 3. Solution technique

Le principe retenu : aucune conversion n'est acceptée sur sa seule apparence. Chaque valeur produite dans Qlik Sense est comparée à une valeur recalculée en SQL à partir des mêmes données, avec une tolérance de 0,005 par valeur. Un écart bloque la migration jusqu'à correction, puis on relance le contrôle.

## 4. Architecture ou implémentation

Le LAB 02 enchaîne cinq étapes, chacune portée par un script du dossier `lab02/` :

```text
extraire.py → convertir.py → generer.py → controler.py → correction → nouveau contrôle
```

Les règles de conversion sont décrites dans un fichier `regles.json`, séparé du code. Ajouter un cas revient à ajouter une règle, pas à modifier le programme. Le résultat du contrôle est écrit dans `lab02/sorties/controle.md`, ce qui garde une trace lisible de chaque passage.

## 5. Résultats obtenus ou attendus

Résultats publiés dans le dépôt :

- LAB 01 : 5 feuilles migrées, 11 indicateurs sur 11 identiques entre les deux outils.
- LAB 02 : 103 formules converties sur 103, 39 objets générés sur 41.
- Premier contrôle SQL : 518 valeurs conformes sur 611.
- Après correction : 611 valeurs conformes sur 611.

Le premier contrôle a révélé une seule erreur de conversion, qui faussait neuf indicateurs. Toutes les formules étaient « converties » : seul le contrôle des valeurs l'a montrée.

## 6. Limites et enseignements

Le projet porte sur des données fictives : ce sont deux démonstrateurs techniques, et une validation métier reste indispensable avant toute mise en production. Deux objets sur 41 n'ont pas été générés automatiquement.

L'enseignement principal : automatiser une migration ne suffit pas, il faut automatiser sa vérification. Je placerais désormais le contrôle SQL dès le début du projet, avant la première conversion, pour qu'il serve de référence à chaque itération.

## 7. Références et dépôt GitHub

- Dépôt : [cnanaj-wq/migration-spotfire-qlik-sense](https://github.com/cnanaj-wq/migration-spotfire-qlik-sense)
- Page du projet et captures : [cnanaj-wq.github.io/migration-spotfire-qlik-sense](https://cnanaj-wq.github.io/migration-spotfire-qlik-sense/)
- Qlik Sense, expressions d'analyse d'ensembles : [Set analysis expressions](https://help.qlik.com/en-US/sense/Subsystems/Hub/Content/Sense_Hub/ChartFunctions/SetAnalysis/set-analysis-expressions.htm)
