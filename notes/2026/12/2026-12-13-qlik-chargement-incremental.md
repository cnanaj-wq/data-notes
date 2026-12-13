---
titre: Qlik Sense — chargement incrémental insert, update et delete
date: 2026-12-13
domaine: Business Intelligence
tags: [qlik, etl, performance]
---

## Contexte

Une table de faits de plusieurs millions de lignes rechargée en entier chaque nuit allonge la fenêtre de rechargement et sollicite inutilement la base source. Le chargement incrémental ne lit à la source que ce qui a changé depuis le dernier rechargement, puis complète avec l'historique stocké en QVD.

## Ce que j'ai appris

Le motif repose sur trois éléments : une colonne de date de modification fiable côté source, une clé primaire unique, et un QVD qui conserve l'état précédent. On charge d'abord les lignes modifiées depuis la dernière exécution, on ajoute ensuite les lignes du QVD dont la clé n'a pas déjà été chargée grâce à `Where Not Exists`, puis on retire les lignes supprimées à la source avec une jointure interne sur la liste complète des clés. Le QVD est réécrit à la fin, et la date d'exécution est mémorisée pour la fois suivante.

## Exemple

```
LET vDernier = Peek('DerniereExecution', 0, 'Param');

Faits:
SQL SELECT id, montant, modifie_le FROM ventes WHERE modifie_le >= '$(vDernier)';

Concatenate (Faits)
LOAD id, montant, modifie_le FROM [lib://QVD/Faits.qvd] (qvd)
WHERE Not Exists(id);

Inner Join (Faits)
SQL SELECT id FROM ventes;

STORE Faits INTO [lib://QVD/Faits.qvd] (qvd);
```

## À retenir

- Le `Where Not Exists` sur un seul champ garde le chargement QVD optimisé.
- La jointure de suppression coûte une lecture des clés : à réserver aux sources où les suppressions existent.
- Mémoriser l'heure de début d'exécution, pas l'heure de fin, pour ne rien perdre entre les deux.
