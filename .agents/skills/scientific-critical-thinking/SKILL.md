---
name: scientific-critical-thinking
description: Look for alternative explanations of a Birds2Human result and choose the negative controls that could expose them, before the result is interpreted or logged.
license: MIT
---

# Scientific critical thinking for Birds2Human

Use this at step 4 of [autoresearch](../autoresearch/SKILL.md), on your own result or on one already in LOG.md. The aim is to find the explanation that makes the result uninteresting and to test it on the same opportunities. Work on development data. No rival check or control justifies opening ACAD or the reserved S08 parks HBEF and KAWW.

## 1. Shrink the claim

Write the claim at the lowest level the data reach.

1. **Annotation.** The table shows this pattern.
2. **Forecast.** The pattern predicts a listener's behavior on units not used for fitting.
3. **Causal claim.** The signal produced the behavior.
4. **Proposed meaning.** The signal is about something.

Name the observation that carries each step. Drop any step that rests on an assumption. A next caller may never have been addressed. A species annotation rarely identifies an individual.

## 2. Try the rival for this kind of result

| Result | Rival to test first | Check |
| --- | --- | --- |
| A familiar voice gets faster replies (H01) | That recording is answered fast by everyone | Compare rankings across listeners hearing the same recording. Report silence separately. |
| More renditions improve recognition (H02) | Birds interrupt more as training goes on | Model presentation order, elapsed time and previous interruptions. Use the assigned reward class. |
| A call changes the response to movement (H03) | Motion is tied to location and may be easier to see against one background | Compare with separate effects of call and movement. Admit what only matched stimuli could settle. |
| Call order predicts approach (H04) | One salient sound set, or grouping by source | Hold out whole sets and linked sets. Remove each set in turn. |
| B starts when its band clears (H05) | The annotator hears B only once A or C stops | Use matched moments while A continues. Name blind reannotation as the follow-up. Limit the claim to detectability if misses could explain the contrast. |
| Starts gather after the noise ends (H06) | A lower song rate concentrates the remaining starts | Compute starts per available second. Subtract the same change in silent control blocks. |
| Mutual head turns predict the next caller (H07) | Perch geometry, or pose estimates that used later frames | Shift one trajectory in time. Verify that features use past frames only. |

Also ask the general questions. Who was excluded, and does missingness differ by condition? Was the listener already doing it before the signal? Could weather, time since sunrise or a disturbance move sender and listener together? How many windows, thresholds and outcomes were tried before this one?

## 3. Run a control that could fail

Write the expected outcome of each control before running it. Run it on the same opportunities as the main analysis, on development data. First check that the control could fail here. A control that the design or the eligibility rules force to one outcome tests nothing.

- **Time shift.** Displace one stream within its recording so each keeps its own structure and their alignment is destroyed. Choose shifts that are not multiples of any period in the design, such as the 10 s cycle in H06. The effect should vanish. If it persists, slow shared structure or leftover periodic alignment may explain it. Test which.
- **Label permutation at the right unit.** When each unit has one condition, shuffle labels across whole listeners, recordings, sites or sound sets, within the strata of the design. When every unit carries all conditions, as each sound set does in H04, permute the labels within each unit or flip the sign of each unit's difference, independently per unit. Move a label only at the level where it was assigned, such as a flock in H04 or a whole block in H06. Shuffling rows below that level treats repeated measurements as independent and overstates the evidence.
- **Leave one group out.** Refit without each listener, caller, site or sound set. One group that carries the result marks the limit of the claim.
- **Placebo window.** Score the same contrast in a window before the anchor. An effect that precedes its cause points to a common cause. Before scoring, check that the eligibility rules let the outcome occur in that window. H05 requires two seconds without B before the anchor, so a window inside them is always empty and tests nothing. Use a window the rules leave open or report that none exists.

Choose the grouping keys with [data-leakage-audit](../data-leakage-audit/SKILL.md). Check annotation and clock artifacts with [bioacoustics](../bioacoustics/SKILL.md).

## 4. Read the outcome strictly

- A failed control weakens the interpretation even when the average score improves. Report the control beside the headline number.
- A wide interval means unresolved. It does not mean "no effect" or "a trend". B02 is logged as direction unresolved.
- A baseline that does as well leaves the special account without support. In B03 an additive model matched the combination model.
- A better forecast licenses a forecast. A causal claim needs controlled exposure. A meaning needs more than either. LITERATURE.md shows how far the interpretation of call order is disputed.
- Count independent units with [statistical-power](../statistical-power/SKILL.md) before reading a p-value.

## 5. Record it

Return four things. Give the sentence the evidence supports, the strongest surviving rival, the single most damaging case with its file and row, and the cheapest observation that would separate the two. Put them in the study report and in the "Remaining explanation" column of the LOG.md run table. Log every control you tried, including those that changed nothing. A missed prediction from a declared test goes to theories/failed. An underpowered one stays in the log as inconclusive. Correct an earlier result by linking to it. Never delete it.

The topic follows the [whales2human skill of the same name](https://github.com/DenisSergeevitch/whales2human/tree/main/.agents/skills/scientific-critical-thinking), which is adapted from [K-Dense scientific-agent-skills](https://github.com/K-Dense-AI/scientific-agent-skills) (MIT). The text here was written for Birds2Human.
