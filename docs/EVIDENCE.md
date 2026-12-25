# When a result counts

This page carries over the criteria of the maintainer's research report of 2026-12-25. It does not define stages. The [experiment log](../LOG.md) defines them, [theories/failed](../theories/failed/README.md) and [discoveries](../discoveries/README.md) say what belongs there, and those files are the record. The criteria below say what a frozen plan should contain so that a stage can be assigned without argument afterwards.

No Birds2Human result had passed these criteria when this page was written. The log shows the current stage of each question.

## Before the sealed park is opened

1. Write down the size of effect that would matter in practice. The report's example is 5 percentage points. The plan fixes the actual value.
2. From the development blocks on MABI, scored under a committed development plan, estimate how many sites are needed to detect an effect of that size.
3. Record both in the frozen plan with the primary contrast, its direction and the rule for robustness to the audit of missed detections.

The report calls this a design threshold. It is chosen for planning and is no property of the birds.

A contrast scored on MABI is exploratory. ACAD is opened only after the plan is frozen and a reviewed confirmation plan defines access to the park, as [AGENTS.md](../AGENTS.md) requires.

## What confirmation in ACAD requires

For H05 the report asks for all three.

- The same sign as in development.
- A lower bound of the 95% interval of the primary contrast above zero.
- Robustness to the [audit of missed detections](FIELD_RESEARCH.md#audit-of-missed-detections-in-existing-recordings) described in the field note. The plan fixes beforehand what counts as robust, in terms of the contrast recomputed from the blind annotation.

The interval is built as the [methodology](METHODOLOGY.md) describes, with sites weighted equally and whole sites resampled before days.

## Reading the outcome

The contrast is signed as in the [methodology](METHODOLOGY.md), so the frozen direction is positive. The margin is the practically relevant size fixed in the plan, ±5 points in the report's example. An interval includes zero when its lower bound is at or below zero and its upper bound is at or above zero.

The table assumes that the development contrast on MABI was positive as well. If it was not, the first requirement fails whatever ACAD shows, and the second row gives no candidate for *replicated*.

Read the first row first. Every other outcome falls in exactly one of the remaining rows. Check robustness to the audit before reading an interval: only a robust result says anything about behavior.

| Outcome in the sealed park | What it supports | Relation to the log |
| --- | --- | --- |
| ACAD shares no pairs with MABI, or the contrast cannot be computed for the frozen pairs because one of its four groups has no eligible moments | Nothing about the effect. There is no interval to read. | The study becomes a feasibility check. The report names the empty groups. No replacement is chosen from results. |
| The interval lies entirely above zero and the result is robust to the audit | The frozen prediction about direction held in a second park. All three requirements hold. | A candidate for *replicated*. The log's definition still applies in full, including shared sources, remaining alternatives and review. MABI and ACAD come from one dataset (S08). |
| The interval lies entirely below zero and the result is robust to the audit | An effect in the direction that counts against the claim. | The frozen prediction was missed, and the measurement was adequate to exclude its direction. A candidate for the log's *failed*. The opposite direction is a new question and needs another park. |
| The interval excludes zero on either side, or includes zero and lies entirely within the margin, and the result is not robust to the audit | A statement about detecting the signal, none about behavior. The measurement was not adequate, so the prediction is neither supported nor missed. | Conclusions are restricted to detectability, as the [H05 card](../theories/current/h05.md) says. |
| The interval includes zero, lies entirely within the margin, and the result is robust to the audit | A substantive limit on the size of the effect. No direction is shown. | The lower bound is not above zero, so the frozen prediction was missed, and the measurement was adequate to bound the effect. A candidate for the log's *failed*. |
| The interval includes zero and extends beyond the margin on either side, whatever the audit shows | The question stays open. | The log's *inconclusive*. Lack of power stays visible and is no failure of the prediction. |

The second row concerns a prediction about direction. A positive effect can still be smaller than the practically relevant size. If the upper bound is below the margin, report the effect as positive and smaller than the size that matters.

A prediction about a minimum size is compared with the bound fixed beforehand. It held only if the lower bound of the interval is at or above that bound. It was missed if the upper bound is below it. Otherwise it stays open. The sign alone never confirms a prediction about size. When the frozen prediction was about size and the result is robust to the audit, this comparison decides the relation to the log. A result that is not robust stays restricted to detectability, whatever the comparison shows.

Wherever there is an interval, the audit's corrected contrast is reported next to the original.

## After a post-hoc fix

If the analysis had to be corrected after the result was seen, say so next to the result and preserve the frozen plan. The corrected analysis no longer counts as the frozen test. Keep another park for confirmation. HBEF and KAWW are reserved for this. Opening either needs its own frozen and reviewed plan.

A negative or inconclusive result is reported on the same footing as a positive one, with code, the number of observations after each exclusion and the effects by site.

## What a confirmed result still does not show

- Agreement between two annotators does not exclude a B song that the interference hid completely. Simultaneous recordings from separate points would be needed for a strong conclusion.
- A forecast, a causal claim and a proposed meaning stay distinct. A next caller may never have been addressed.
- Even a causal change in behavior does not establish a literal translation.

## Criteria for the other questions

| Question | What would and would not count |
| --- | --- |
| H01 | Success in both S02 trials would be a reproduction on another sample whose group results are known. Confirmation needs new pairs and several recordings of each voice. |
| H02 | An extension on trials already inspected is no independent confirmation. Report the change in percentage points with intervals over listeners, and hold out a whole voice. |
| H03 | A test at another site with new recordings is required. Seven shared conditions are not 177 independent tests. |
| H04 | The gain must survive removal of any single sound set. A success still fits grouping by source and a habitual order of actions. It cannot establish syntax. |
| H06 | A growing peak shows stronger attachment to the boundary. Anticipation needs unpredictable omissions or a changed period. |
| H07 | The reverse transfer between the same two groups is not independent. Report the number of groups next to any interval. An accurate forecast leaves addressee and intention open. |

## Descriptive benchmarks are not tests

Some numbers in the baseline runs are orientation only. The count of label allocations in B01 keeps the frequencies within each set of voices. It is a descriptive benchmark. Familiarity was not necessarily assigned that way, the calculation followed a reading of the publication, and neither formal significance nor accuracy on new birds follows from it. The listener interval in B02 covers repeated measurements of a listener but not the sampling of voices.

## How far a source was checked

The report labels every dataset by the depth of the check. The same distinction is useful in a study report.

| Label | Meaning |
| --- | --- |
| File | The whole named table was recomputed. |
| Sample | Part of the data was checked. |
| Article | Published numbers were used. |
| Catalogue | A description or a file list was checked. The contents were not recomputed. |

Full texts, data descriptions, open files and outside reviews differ in strength as evidence. The [source ledger](../SOURCES.md) records what each run actually read.

[Agenda](RESEARCH_AGENDA.md) · [Roadmap](ROADMAP.md) · [Methodology](METHODOLOGY.md) · [Field research](FIELD_RESEARCH.md) · [Experiment log](../LOG.md)
