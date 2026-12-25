---
name: statistical-power
description: Judge whether the independent units available to a Birds2Human study can detect a practically relevant effect, before the plan is frozen or a held-out set is spent.
license: MIT
---

# Statistical power for Birds2Human

Use this at step 2 of [autoresearch](../autoresearch/SKILL.md), after a coverage count and before any outcome is scored. Nothing in this skill scores an outcome before the plan is frozen. It answers one question. Could this many independent units show the effect we care about? If they could not, the honest product is a feasibility check.

## 1. Count the units that can disagree

Count development units only. Never load or count ACAD, which is sealed, or the S08 parks HBEF and KAWW, which are reserved. If a confirmation plan needs to know whether ACAD is large enough, that reviewed plan defines who counts what. For this sizing, take no outcome or spread from any other held-out unit, and count its coverage only as a check the card or the plan names.

Rows, calls, boxes and windows are measurements inside a unit. Evidence comes from units that were sampled separately.

| Question | Independent unit | Not a unit |
| --- | --- | --- |
| H01 | Male listener | Panel, call or reply |
| H02 | Listener for uncertainty, caller for held-out prediction | Trial |
| H03 | Tested bird, if each trial used a different one. There is one training species and one test species. | Condition cell |
| H04 | Sound set, merged when sets share callers | Flock alone, since four flocks hear each set |
| H05 | Site, then day within site | Ending, pair or box |
| H06 | Male, reported by species | Cycle or song start |
| H07 | Group of birds, such as BP01 or BP02 | Call or video frame |

H05 shows why this matters. One site recorded on ten days and ten sites recorded once both give ten site-days. Only the second says anything about sites. Count sites, days, site-days and eligible events per site separately. Then count the sites that supply both conditions of the contrast. That last number is the sample size.

## 2. Fix the effect that would matter

Write the practical threshold in the Analysis line of experiments/PLAN.md before looking at any outcome. Use outcome units such as percentage points of start probability or a reduction in Brier score. Justify it from a published effect or from what would change the next step. An estimate from the development rows you are about to test is not a justification.

## 3. Check the hard limits first

With n units the smallest two-sided sign-test p-value is 2 / 2^n. Five units cannot reach 0.05 and six reach it only when all agree. A single held-out group gives one transfer result, whatever the number of calls inside it. H07 trains on BP01 and tests on BP02, which is one such result. Section 5 says how to report it.

## 4. Simulate the planned rule without scoring outcomes

`power()` takes `unit_effects`, one number per unit with units weighted equally. Before the plan is frozen, do not score development outcomes to fill it. Use one of two sources that need no scoring.

- **Values already exposed.** Per-unit effects that the closest study published, or that a run already in LOG.md stores in its output, with the contrast defined for every unit. Open the output and check that they exist before planning on them. B02 stores only a pooled effect and a bootstrap interval, so sizing an H02 follow-up uses the assumed spread. Mark exposed values as seen in the plan.
- **An assumed spread.** A low, a middle and a high standard deviation between units, in outcome units, written into the plan as assumptions with their reasons. Pass `assumed_units(sd)` and report the detectable effect for each.

The H05 coverage step counts endings, pairs, sites and days. It must not compute B-start effects, for this skill or for any other purpose. With neither source, skip the simulation. Report coverage and the hard limits of section 3 and write "detectable effect not estimated". Outcomes scored on development units under a frozen plan count as exposed values and may size a later held-out test.

Use the standard library and a recorded seed.

```python
import random, statistics

def assumed_units(sd, seed=1, n=1000):
    """Stand-in unit effects for an assumed spread between units."""
    rng = random.Random(seed)
    return [rng.gauss(0, sd) for _ in range(n)]

def power(unit_effects, shift, n_units, seed=1, reps=2000, boot=500):
    """Share of simulated studies whose 95% interval lies above zero."""
    rng = random.Random(seed)
    center = statistics.fmean(unit_effects)
    centered = [x - center for x in unit_effects]
    hits = 0
    for _ in range(reps):
        study = [rng.choice(centered) + shift for _ in range(n_units)]
        means = sorted(statistics.fmean(rng.choices(study, k=n_units)) for _ in range(boot))
        hits += means[int(0.025 * boot)] > 0
    return hits / reps
```

- Run `shift=0` first. The share should stay near 0.025. A clearly higher share means the rule gives false alarms with that few units.
- Raise `shift` in steps. The minimum detectable effect is the smallest shift detected in at least 80% of replicates. Compare it with the practical threshold.
- Replace the inner rule with the plan's own rule if it differs. A simulation of another analysis certifies nothing.
- A handful of exposed units understates the spread between units, and an assumed spread is only an assumption. Name the source, treat the result as optimistic and say so.

## 5. When units are few

This stop covers one kind of analysis, a paired significance test across units. There each unit carries both conditions and the interval or p-value is computed over units. Do not run that test when fewer than six units carry both conditions. Six is the sign-test limit from section 3. Do not run it either when a minimum detectable effect was estimated and exceeds the practical threshold. Report a feasibility check instead, with units, events per unit, the detectable effect or "not estimated", and the additional coverage that would be needed.

The stop removes the test and leaves the card's description. Per-unit estimates a card prescribes, such as each male's share in H06 or each withheld set's Brier reduction in H04, may still be reported without an interval or p-value across units, unless the card's own stop condition applies.

A design that is not a paired test across units is outside this stop. H07 is a single held-out transfer, trained on BP01 and measured on BP02. H03 is a between-bird comparison in which no bird carries both conditions, trained on Japanese tits and scored on coal tits. Run such a design as its card says. Report the estimate with the number of independent held-out groups, which is one group in H07 and one species in H03 as the cards stand. Give no population-level interval or p-value. An interval over the calls or birds inside the held-out group describes that group only.

Low power or missing coverage stays visible in LOG.md as an inconclusive result and is never an entry in theories/failed. Set the stage by the definitions in LOG.md.

A large row count does not rescue a wide interval. B02 has 437 trials, and its listener bootstrap still runs from −26.5 to +28.0 percentage points.

## 6. Check the dominant unit

Before scoring, report the share of events contributed by the largest unit. That is a count. After scoring under the frozen plan, recompute the primary estimate leaving out each unit in turn. Name any unit whose removal changes the sign or the decision. Where removing a unit leaves nothing to train on or to score, as in H07 with one held-out group, write "leave-one-out not available". Do not put calls or birds in place of the unit. Keep equal weighting of units as the primary analysis and show an event-weighted estimate only as a sensitivity check.

## 7. Record it

Put the unit, practical threshold, decision rule, source of `unit_effects`, seed and replicate count in the plan. Put the unit table, the false-alarm share, the minimum detectable effect or "not estimated", and the exact command in the study report. Add the leave-one-out range, or "not available", once outcomes are scored. Write the count of effective independent units under the matching PR heading.

The topic follows the [whales2human skill of the same name](https://github.com/DenisSergeevitch/whales2human/tree/main/.agents/skills/statistical-power), which is adapted from [K-Dense scientific-agent-skills](https://github.com/K-Dense-AI/scientific-agent-skills) (MIT). The text here was written for Birds2Human.
