---
titre: Convertir des expressions Spotfire en Qlik avec Mistral — ne croire que ce que Qlik calcule
date: 2026-12-13
domaine: GenAI
tags: [mistral, llm, qlik-sense, spotfire, set-analysis, evaluation]
statut: terminé
medium: oui
medium_priorite: 5
medium_sujet: LLM-Assisted BI Migration — Trust Execution, Not Generation
depot: https://github.com/cnanaj-wq/mistral-ai
valide: oui
---

## 1. Problématique

Un modèle de langage peut-il réécrire les expressions d'un tableau de bord Spotfire pour Qlik Sense ? La vraie question est ailleurs : comment le vérifier sans le croire sur parole ? Une expression générée peut ressembler à du Qlik parfaitement correct et ne rien calculer.

## 2. Contexte

Le mini-POC `mistral-ai` reprend les données fictives d'Orvane Distribution, issues de mon projet de migration Spotfire vers Qlik Sense : 3 tables CSV, 10 352 lignes. Cinq expressions sont à convertir, du chiffre d'affaires cumulé aux effets sur la marge. Leur difficulté commune : la limitation de données de Spotfire (exercice, mois clos) doit entrer dans l'expression Qlik, sous forme d'analyse d'ensembles.

## 3. Solution technique

Une expression convertie n'est acceptée que si, exécutée dans Qlik Sense, elle donne la valeur attendue. Quatre scripts, quatre rôles : `reference.py` recalcule la valeur attendue depuis les données, `convertir.py` interroge l'API Mistral (température 0, réponse en JSON), `controler.py` exécute la réponse dans Qlik Sense et tranche, `corriger.py` renvoie à Mistral ce que Qlik a constaté, deux fois au plus. Mistral ne reçoit jamais la valeur attendue.

## 4. Architecture ou implémentation

![Conversion par Mistral, exécution dans Qlik Sense et comparaison à la valeur attendue](../img/notes/conversion-verifiee-mistral.svg)

Schéma modifiable : [conversion-verifiee-mistral.drawio](../img/notes/conversion-verifiee-mistral.drawio).

L'appel à l'API n'utilise que la bibliothèque standard de Python. Après deux corrections sans succès, l'expression revient à l'expert BI, qui la réécrit à la main.

## 5. Résultats obtenus ou attendus

Essai du 26/11/2026, modèle `mistral-medium-latest`. Premier essai, une demande par expression : 1 expression conforme sur 5. Les quatre échecs ont la même cause, une règle de syntaxe de Qlik Sense. Mistral a écrit :

```text
Sum({<[Exercice]={2026}, [Mois]={<=10}>} [CA Réel])
```

Dans une analyse d'ensembles, une comparaison est une recherche et s'écrit entre guillemets : `[Mois]={"<=10"}`. Sans eux, Qlik ne renvoie aucune valeur.

Second essai, avec le retour de Qlik : 5 expressions conformes sur 5, en 11 demandes au total. Mais Mistral n'a pas trouvé la règle des guillemets : il l'a contournée en listant les mois un par un, de 1 à 10. Le nombre est juste, l'écriture est plus lourde que la version manuelle et devra être reprise à chaque clôture.

## 6. Limites et enseignements

Cinq expressions, un modèle, un essai : ce sont des constats, pas une évaluation générale des modèles de langage.

Enseignements : une conversion par IA se valide par exécution, jamais à la lecture. Le retour d'erreur de l'outil cible améliore le résultat, mais une réponse « conforme » n'est pas forcément maintenable : la relecture de l'expert reste nécessaire.

## 7. Références et dépôt GitHub

- Dépôt : [cnanaj-wq/mistral-ai](https://github.com/cnanaj-wq/mistral-ai)
- Projet de migration d'origine : [cnanaj-wq/migration-spotfire-qlik-sense](https://github.com/cnanaj-wq/migration-spotfire-qlik-sense)
- Qlik Sense, modificateurs d'ensembles et recherches : [Set modifiers](https://help.qlik.com/en-US/sense/Subsystems/Hub/Content/Sense_Hub/ChartFunctions/SetAnalysis/set-modifiers.htm)
- Mistral, mode JSON des réponses : [JSON mode](https://docs.mistral.ai/capabilities/structured_output/json_mode)
- Mistral, API de chat : [Chat completion](https://docs.mistral.ai/api/endpoint/chat)
