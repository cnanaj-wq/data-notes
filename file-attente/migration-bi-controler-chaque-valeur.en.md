---
titre: Spotfire to Qlik Sense migration — check every value, not just every formula
langue: en
---

## 1. Problem

A BI migration is not successful because every formula was converted. An expression can be syntactically valid in the target tool and still return a wrong number. In a management control dashboard, that silent error is the worst outcome: leadership keeps steering with an indicator that looks right.

## 2. Context

In the `migration-spotfire-qlik-sense` repository, I migrated the same dashboard twice, from Spotfire to Qlik Sense Cloud. The company is fictional (Orvane Distribution) and the data is generated: 14,892 rows across nine CSV tables. The dashboard covers five areas: executive summary, revenue and margin, branch performance, budget variances, working capital and cash.

- **LAB 01, manual migration**: model adaptation, expression rewriting, sheet rebuild, row-level security by region.
- **LAB 02, automated migration**: extraction of Spotfire components, rule-based expression conversion, object generation through the Qlik Sense APIs.

## 3. Technical solution

The rule I applied: no conversion is accepted on appearance alone. Every value produced in Qlik Sense is compared with a value recomputed in SQL from the same data, with a tolerance of 0.005 per value. Any gap blocks the migration until it is fixed, then the check runs again.

## 4. Architecture or implementation

LAB 02 chains five steps, each handled by a script in the `lab02/` folder:

```text
extraire.py → convertir.py → generer.py → controler.py → fix → new check
```

Conversion rules live in a `regles.json` file, separate from the code. Adding a case means adding a rule, not changing the program. The check result is written to `lab02/sorties/controle.md`, which keeps a readable record of every run.

## 5. Results achieved or expected

Results published in the repository:

- LAB 01: 5 sheets migrated, 11 out of 11 indicators identical in both tools.
- LAB 02: 103 out of 103 formulas converted, 39 out of 41 objects generated.
- First SQL check: 518 out of 611 values compliant.
- After the fix: 611 out of 611 values compliant.

The first check revealed a single conversion error that distorted nine indicators. Every formula had been "converted": only the value check exposed the problem.

## 6. Limits and lessons learned

The project uses fictional data: these are two technical demonstrators, and business validation is still required before any production use. Two objects out of 41 were not generated automatically.

The main lesson: automating a migration is not enough, its verification must be automated too. From now on, I would set up the SQL check at the very start of a project, before the first conversion, so that it serves as the reference for every iteration.

## 7. References and GitHub repository

- Repository: [cnanaj-wq/migration-spotfire-qlik-sense](https://github.com/cnanaj-wq/migration-spotfire-qlik-sense)
- Project page and screenshots: [cnanaj-wq.github.io/migration-spotfire-qlik-sense](https://cnanaj-wq.github.io/migration-spotfire-qlik-sense/)
- Qlik Sense, set analysis expressions: [Set analysis expressions](https://help.qlik.com/en-US/sense/Subsystems/Hub/Content/Sense_Hub/ChartFunctions/SetAnalysis/set-analysis-expressions.htm)
