---
titre: Converting Spotfire expressions to Qlik with Mistral — trust only what Qlik computes
langue: en
---

## 1. Problem

Can a language model rewrite the expressions of a Spotfire dashboard for Qlik Sense? The real question lies elsewhere: how do you check it without taking it at its word? A generated expression can look like perfectly valid Qlik and compute nothing.

## 2. Context

The `mistral-ai` mini-POC reuses the fictional Orvane Distribution data from my Spotfire to Qlik Sense migration project: 3 CSV tables, 10,352 rows. Five expressions need converting, from cumulative revenue to margin effects. Their common difficulty: Spotfire's data limiting (fiscal year, closed months) has to move into the Qlik expression, as set analysis.

## 3. Technical solution

A converted expression is accepted only if, when run in Qlik Sense, it returns the expected value. Four scripts, four roles: `reference.py` recomputes the expected value from the data, `convertir.py` calls the Mistral API (temperature 0, JSON response), `controler.py` runs the answer in Qlik Sense and decides, `corriger.py` sends Qlik's feedback back to Mistral, twice at most. Mistral never receives the expected value.

## 4. Architecture or implementation

![Conversion by Mistral, execution in Qlik Sense and comparison with the expected value](../../../img/notes/conversion-verifiee-mistral.en.svg)

Editable diagram: [conversion-verifiee-mistral.en.drawio](../../../img/notes/conversion-verifiee-mistral.en.drawio).

The API call only uses the Python standard library. After two unsuccessful corrections, the expression goes back to the BI expert, who rewrites it by hand.

## 5. Results achieved or expected

Run of 26/11/2026, model `mistral-medium-latest`. First run, one request per expression: 1 compliant expression out of 5. The four failures share the same cause, a Qlik Sense syntax rule. Mistral wrote:

```text
Sum({<[Exercice]={2026}, [Mois]={<=10}>} [CA Réel])
```

In set analysis, a comparison is a search and must be written in quotes: `[Mois]={"<=10"}`. Without them, Qlik returns no value.

Second run, with Qlik's feedback: 5 compliant expressions out of 5, in 11 requests overall. But Mistral did not find the quoting rule: it worked around it by listing the months one by one, from 1 to 10. The number is right, but the expression is heavier than the manual version and will need rework at every month-end close.

## 6. Limits and lessons learned

Five expressions, one model, one run: these are observations, not a general evaluation of language models.

Lessons learned: an AI conversion is validated by execution, never by reading it. Error feedback from the target tool improves the result, but a "compliant" answer is not necessarily maintainable: the expert's review is still needed.

## 7. References and GitHub repository

- Repository: [cnanaj-wq/mistral-ai](https://github.com/cnanaj-wq/mistral-ai)
- Original migration project: [cnanaj-wq/migration-spotfire-qlik-sense](https://github.com/cnanaj-wq/migration-spotfire-qlik-sense)
- Qlik Sense, set modifiers and searches: [Set modifiers](https://help.qlik.com/en-US/sense/Subsystems/Hub/Content/Sense_Hub/ChartFunctions/SetAnalysis/set-modifiers.htm)
- Mistral, JSON response mode: [JSON mode](https://docs.mistral.ai/capabilities/structured_output/json_mode)
- Mistral, chat API: [Chat completion](https://docs.mistral.ai/api/endpoint/chat)
