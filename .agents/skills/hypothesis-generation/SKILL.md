---
name: hypothesis-generation
description: Turn an idea about bird communication into a testable Birds2Human prediction with a listener, a prediction clock, a strongest rival and a stopping condition.
license: MIT
---

# Hypothesis generation for Birds2Human

Use this at step 2 of [autoresearch](../autoresearch/SKILL.md), or whenever someone proposes a new question. The output is a theory card or a `[Study]` issue draft. Nothing is scored here.

## 1. Name what could be observed

State the outcome as something existing data can record. Good examples are a reply latency, an approach within one metre, the first song start in a fixed window or the identity of the next caller. "Understands" and "means" are interpretations.

- **Listener.** Whose behavior is predicted? Is it an identified individual, a flock or any bird of a species?
- **What it heard.** Which signal, from which source, under which conditions?
- **Opportunity.** Which moments count as a chance to respond? Include those where nothing happened. Say how silence and missing annotations are told apart.

Say which of three things you propose. A forecast predicts behavior. A causal claim says the signal produced it. A proposed meaning says what the signal is about. Most questions here are forecasts. The other two need more than a better score.

## 2. Set the prediction clock

Name the anchor event, the information available by then and the horizon. Nothing after the anchor may enter the predictor. H07 reads head positions from 800 to 150 ms before a call. H05 classifies the third singer from the 200 ms before A stops and looks for B from 0.5 to 1.5 s later.

## 3. Write the strongest rival

Pick the dullest explanation that would produce the same pattern. Write what it predicts on the same opportunities.

| Rival | It predicts the same result when |
| --- | --- |
| Prior calling rate | The listener was already calling often, or a caller is answered fast by everyone. |
| Timing | Responses follow elapsed time, training order or time since sunrise. |
| Visibility | The object or bird is simply easier to see in one condition. |
| Audibility | The listener, or the annotator, can hear the signal only in one condition. |
| Shared environment | Weather, chorus density or a disturbance moves sender and listener together. |

Find the opportunities where claim and rival disagree. If none exist in the available data, the data cannot separate them. Change the contrast or stop.

## 4. Decide what would count against you

Write three outcomes before looking.

- **Against.** The direction and size that would make you drop the claim. H02 drops the variety claim if the gain disappears after accounting for presentation order.
- **Unresolved.** Usually an interval that includes both zero and the practical threshold.
- **Stop.** What ends the study before scoring. Typical causes are missing identifiers, sparse coverage and clocks that cannot be verified. The cards for H04, H05, H06 and H07 show examples. Not every card has one.

## 5. Choose the cheapest decisive data

Prefer an authorized table that already exists and a coverage count before any outcome is scored. Name the independent units and check their number with [statistical-power](../statistical-power/SKILL.md). List the individuals, recordings, sites and stimulus sets already inspected in LOG.md. A new split of those rows is exploratory. Check overlap with [data-leakage-audit](../data-leakage-audit/SKILL.md).

Do not propose playback, capture, handling or new field recording. If only new stimuli could settle the question, say so as a limitation, as H03 does. Keep ACAD, and the reserved S08 parks HBEF and KAWW, out of every development idea.

## 6. Write it down

- **Theory card.** Follow theories/current. Use a title that asks the question, one paragraph on the closest verified result from [paper-lookup](../paper-lookup/SKILL.md), a **Test.** paragraph with listener, opportunity, clock, contrast and unit, a **Challenge.** paragraph with the rival, a control and the stop condition, and the two footer links. Keep it to about nine lines.
- **Ledger.** A new card needs a row under "Open tracks" in LOG.md at stage `proposed`, with the most useful next step. The cover in assets/progress.json is drawn for the current seven tiles. Leave adding a tile to the maintainer.
- **Issue draft.** Answer the four headings of .github/ISSUE_TEMPLATE/question.md. Opening an issue is external publication and needs the user's authorization. Return the draft otherwise.
- **Plan.** When the study starts, carry the same answers into experiments/PLAN.md and mark any outcomes already seen.

The topic follows the [whales2human skill of the same name](https://github.com/DenisSergeevitch/whales2human/tree/main/.agents/skills/hypothesis-generation), which is adapted from [K-Dense scientific-agent-skills](https://github.com/K-Dense-AI/scientific-agent-skills) (MIT). The text here was written for Birds2Human.
