---
name: statistical-power
description: Judge whether the independent units available to a Birds2Human study can detect a practically relevant effect, before the plan is frozen or a held-out set is spent.
license: MIT
---

# Statistical power for Birds2Human

Use this at step 2 of [autoresearch](../autoresearch/SKILL.md), after a coverage count and before any outcome is scored. It answers one question. Could this many independent units show the effect we care about? If they could not, the honest product is a feasibility check.

## 1. Count the units that can disagree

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

With n units the smallest two-sided sign-test p-value is 2 / 2^n. Five units cannot reach 0.05 and six reach it only when all agree. A single held-out group gives one transfer result, whatever the number of calls inside it. H07 trains on BP01 and tests on BP02, which is one such result.

## 4. Simulate the planned rule on development units

Reduce the development data to one number per unit, weighting units equally. Resample whole units, add a known effect and apply the decision rule from the plan. Use the standard library and a recorded seed.

```python
import random, statistics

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
- A handful of development units understates the spread between units. Treat the result as optimistic and say so.

Use development data only. Never estimate spread, coverage or event counts from ACAD or any other held-out unit. If a confirmation plan needs to know whether ACAD is large enough, that reviewed plan defines who counts what.

## 5. When units are few

If the minimum detectable effect exceeds the practical threshold, or fewer than six units carry both conditions, do not run a test. Six is the sign-test limit from section 3. Report a feasibility check with units, events per unit, the detectable effect and what additional coverage would be needed. The stage in LOG.md stays where it was. Low power or missing coverage is an inconclusive result and never an entry in theories/failed.

A large row count does not rescue a wide interval. B02 has 437 trials, and its listener bootstrap still runs from −26.5 to +28.0 percentage points.

## 6. Check the dominant unit

Report the share of events contributed by the largest unit. Recompute the primary estimate leaving out each unit in turn. Name any unit whose removal changes the sign or the decision. Keep equal weighting of units as the primary analysis and show an event-weighted estimate only as a sensitivity check.

## 7. Record it

Put the unit, practical threshold, decision rule, seed and replicate count in the plan. Put the unit table, the false-alarm share, the minimum detectable effect, the leave-one-out range and the exact command in the study report. Write the count of effective independent units under the matching PR heading.
