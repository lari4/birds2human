# B04 · Does the order-by-source pattern of S06 carry to an unseen sound set?

For [H04](../../theories/current/h04.md). Each of the 16 call sets of S06
was withheld in turn, and its four flocks were scored by models fitted on
the other sets. Under the reading frozen in [PLAN.md](PLAN.md), the answer
is **consistent**: a model that knows the treatment cell predicts approach
on unseen sets better than a sum of separate shifts for order and for the
number of speakers. The gain stays positive without any one set, but given
the published totals that check could hardly have failed.

This is a reanalysis of published trials. It is not blind, it has no
interval and no p-value, and it confirms nothing. The flocks, the sets and
the outcome totals are those of
[Suzuki and Matsumoto (2022)](https://doi.org/10.1038/s41467-022-33360-3).

Report dated 2026-12-27. Plan frozen in
[`97cd018`](https://github.com/lari4/birds2human/blob/97cd01859604e8157629afffcbbc52a2b2671f84/experiments/h04_transfer/PLAN.md).
GitHub's activity log for the branch records that commit at 15:50:11 UTC.
The first run on the real tables wrote its output at 15:50:21 UTC by the
clock of the machine that ran it.

## Run it

Place `merge_binary.txt` and `merge_proportion.txt` of
[Figshare record 18007046](https://doi.org/10.6084/m9.figshare.18007046.v1),
version 1, in one directory outside Git. Nothing here downloads them.

```sh
python3 -I experiments/h04_transfer/run.py PATH_TO_S06_FILES | diff - experiments/h04_transfer/reference.json
python3 -I experiments/h04_transfer/run.py PATH_TO_S06_FILES --per-set
python3 -I experiments/h04_transfer/run.py --power | diff - experiments/h04_transfer/power.json
python3 scripts/reproduce.py --s06-dir PATH_TO_S06_FILES
python3 -m unittest discover -s tests -p test_h04_transfer.py -v
```

The first and third are silent when a fresh run matches. The script stops on
a file whose SHA-256 differs from the pinned one.

Reuse terms of the record are unstated
([A04](../h04_set_key/README.md#source-and-terms)), so Git holds no file, no
row and no outcome of a named set. Two outputs would give such outcomes away
and are printed only by `--per-set`, whose output stays out of Git: the gain
of each set, and the split by number of source birds. The register says which
sets are `solo` or `mix`, so a cell of that split in which every flock or no
flock responds is an outcome of eight named sets.

[reference.json](reference.json) holds totals, means, sign counts and ranges
over all 16 sets. They fix how many sets show each pattern of outcomes and
not which sets: 28,828,800 assignments of patterns to sets fit the totals,
scores and gains for `2m`, and 14,414,400 for `wing`. No outcome of a named
set is the same in all of them. The seeded control and the date-blocked
scores depend on the assignment too and are left out of that count. The
control narrows it. The date-blocked scores could narrow it only for a reader
who knows which sets share dates, and Git does not list that.

## What was compared

Six models, each fitted on the 15 training sets with 0.5 successes and 0.5
failures added to every cell. Predictors are the order of the two calls
and the number of speakers. Flock size, date and specimen enter no model.

| Model | What it knows | Brier, `2m` | Brier, `wing` |
| --- | --- | ---: | ---: |
| `null` | Nothing | 0.2273 | 0.2333 |
| `speakers` | One speaker or two | 0.2116 | 0.2186 |
| `order` | Alert first or recruitment first | 0.2007 | 0.1811 |
| `sum` | A shift for order plus a shift for speakers, in probability | 0.1826 | 0.1616 |
| `logit` | The same two effects, additive on the logit scale | 0.1735 | 0.1496 |
| `cell` | The treatment, one share per cell | 0.1603 | 0.1295 |

Mean over the 16 withheld sets, four flocks each. Lower is better.

## Result

Flocks responding, of 16 per treatment:

| Outcome | `1A-R` | `2A-R` | `1R-A` | `2R-A` |
| --- | ---: | ---: | ---: | ---: |
| `2m`, at least one bird within 2 m (primary) | 13 | 3 | 2 | 3 |
| `wing`, at least one bird flicking (secondary) | 15 | 4 | 1 | 3 |

These match the bar heights of the article's Supplementary Fig. 1, read
from the chart: about 81, 19, 12.5 and 19% for approach and 94, 25, 6 and
19% for wing flicking. The article prints no counts. Its mixed models were
not refitted.

Gain of `cell` over each rival, in Brier score:

| | `2m`, over `sum` (primary) | `2m`, over `logit` (strict) | `wing`, over `sum` | `wing`, over `logit` |
| --- | ---: | ---: | ---: | ---: |
| Mean gain over 16 sets | 0.0223 | 0.0133 | 0.0320 | 0.0201 |
| Sets with a positive, negative gain | 12, 4 | 12, 4 | 12, 4 | 12, 4 |
| Mean gain without one set, lowest to highest | 0.0137 to 0.0318 | 0.0069 to 0.0214 | 0.0235 to 0.0443 | 0.0119 to 0.0291 |
| Sets on a shared date kept out of the fit | 0.0255 | 0.0141 | 0.0310 | 0.0185 |
| Prior 0.25, prior 1.0 | 0.0221, 0.0225 | 0.0120, 0.0153 | 0.0317, 0.0324 | 0.0181, 0.0231 |
| Reading under the plan | consistent | consistent | consistent | consistent |

The threshold was 0.01. The primary gain is 0.0223 and stays above zero
whichever set is removed. The largest drop leaves 0.0137.

**Control.** With the four outcomes permuted within each set, the mean
primary gain over 1,000 shuffles is −0.0035 for `2m` and −0.0040 for
`wing`. The plan expected about −0.003 and set 0.01 as the level that
voids the run. 5 of 1,000 shuffles reached the observed gain, for each
outcome. That share speaks against "the treatment does not matter", which
nobody proposes. It does not test either rival.

**Dates.** 15 of 16 sets share a date with another set. With those sets
also kept out, each fit has 10 to 15 training sets. The `2m` gains do not
shrink. The `wing` gains fall slightly, from 0.0320 to 0.0310 over `sum` and
from 0.0201 to 0.0185 over `logit`.

**Tables.** The 0/1 table and the count table agree in all 64 rows on
both outcomes. No stop rule fired and no row was excluded.

## Where the gain comes from

Nine sets have the gain 0.0537, the value of a set whose only approach
came in `1A-R`. Four sets are predicted better by the sum of shifts, two at
−0.0295 and two at −0.1289. In three sets the `1A-R` flock did not approach.

The plan declares a split by the number of source birds, eight sets each. The
gain is larger in the `mix` sets, whose calls come from two birds, than in
the `solo` sets, whose calls come from one. The numbers are withheld for the
reason given under [Run it](#run-it). This is a description of 64 flocks with
no interval. The authors' model finds no effect of the number of source birds
on approach (their Supplementary Fig. 1).

## What it supports

1. **Annotation.** In these tables approach is concentrated in `1A-R`.
   That is the published result.
2. **Forecast.** Fitted on 15 sets, the treatment cell predicts approach
   for the flocks of the sixteenth better than order and speaker count
   taken as two separate shifts, and better than their logit-additive
   combination. This is what the run adds. Both gains stay positive without
   any one set, which is weak evidence here (see
   [below](#how-much-a-reading-is-worth)).
3. **Cause and meaning.** Not addressed. The experiment is the authors'.
   A better forecast says nothing about syntax or a combined meaning.

**Strongest surviving rival.** Two independent requirements above a floor.
Suppose some flocks approach the shrike whatever is played, and the
others approach only if the order is right and, independently, the source
is single. That account has a floor and a product of two factors. In a
two-by-two table it fits any four shares in which three cells are about
equal, as here: 3, 2 and 3 of 16. The strict contrast speaks only against
the logit-additive form, which has no floor. This point was worked out
after the outcomes were read and limits the plan's sentence that a
`consistent` strict contrast "would speak against two independent
requirements". Grouping sounds by source and a habitual order of actions
remain as the [card](../../theories/current/h04.md) says.

**Most damaging case.** Two sets each lose 0.129 to the sum of shifts. Together with the split above, they leave open that the
pattern is weaker when one bird supplies both calls.

**Cheapest observation that would separate them.** A factor with more than
two levels, such as several distances between the speakers or several
delays between the calls. No table known to this repository has one. It
needs new stimuli, which this workflow does not propose.

## How much a reading is worth

[power.json](power.json) holds 1,000 invented studies of this size per
scenario, made before any outcome was read.

| Invented truth, shares for `1A-R` and the three others | Primary `consistent` | Strict `consistent` |
| --- | ---: | ---: |
| No effect, 0.3 everywhere | 2 to 3% | 2 to 3% |
| Two separate shifts, 0.7, 0.4, 0.4, 0.1 | 1 to 2% | 2% |
| Two independent requirements with no floor, 0.64, 0.16, 0.16, 0.04 | 11 to 20% | 1 to 2% |
| One cell at 0.6, others 0.25 | 15 to 25% | 13 to 18% |
| One cell at 0.8, others 0.15 | 65 to 75% | 41 to 44% |
| One cell at 0.9, others 0.1 | 91 to 97% | 42 to 50% |

Ranges cover three assumed spreads between sets. A 95% bootstrap interval
over sets would exclude zero in 21 to 28% of studies at 0.8 against 0.15,
so none was computed. The observed shares, 0.81 against 0.19, 0.125 and
0.19, sit near the fifth row.

Given the published totals the readings were nearly fixed before the run.
When 13, 3, 2 and 3 approaches are assigned to the 16 sets at random, 1,500
times, the primary gain is 0.0187 to 0.0248 and its lowest value without one
set is 0.0096 to 0.0203, so the primary contrast reads `consistent` every
time. The strict one does in 1,458 of 1,500. A directed search for the worst
assignment left the primary gain at 0.0067 without one set and the strict
gain at 0.0003. It was a search, not a proof. The check that removes one set
is therefore weak evidence against the rival in which one salient set
produces the whole pattern. The control could have shown a split that leaks
and did not. These assignments were made in review, after the outcomes were
read, and are not part of `run.py`.

## Limits

- **Not independent.** The outcomes were public. Every set is `held-out`
  and `non-independent` in the [register](../../tools/recording-register.md).
  A04 had read the design columns of the same rows.
- **Sixteen sets, 64 flocks.** One flock per cell of a set. A set's gain
  takes one of a few values.
- **Shared conditions.** Sets share dates, one of two shrike specimens
  serves each set, and no column names a flock or a site. The date-blocked
  fit addresses the first only.
- **Scoring is not described as blind.** The article reports agreement
  between its two observers and does not mention blinding.
- **Flock size is left out.** The authors find more approach in larger
  flocks. It was counted during playback, so it cannot be a predictor here,
  and it may differ between treatments.
- **Repeated trials.** The authors repeated a treatment at another site
  when a bird of another species approached first. Those trials are not in
  the table.
- **Scale.** "Separate effects" has no single meaning. The primary rival
  is additive in probability and the strict one on the logit scale. The
  plan records that the choice was made before the data and why.
- **Retrospective fit.** A withheld set is scored by a model fitted on every
  other set, including sets tested later. The start of playback limits what
  is known about the scored flock and not the training rows, so the scores
  are not forecasts that could have been made on the day.
- **Unfamiliar voices.** The model has not seen the withheld set. Nothing
  shows that the flocks had not heard those birds.

## Deviations from the plan

- Two outputs were added after the first run: flocks responding per
  treatment by call source, and the number of training sets left in the
  date-blocked fit. Every value of `reference.json` that the first run also
  printed is unchanged.
- The first run printed the gain of every set and the gain without each set,
  as the plan's stability rule and the [card](../../theories/current/h04.md)
  ask, and the mean gain by call source, which the plan declares. Review
  showed that the first two give back every outcome by set and treatment, and
  that the split by call source can fix outcomes of named sets.
  All of them, with the counts by call source, were taken out of
  `reference.json` and of this report and are printed only by `--per-set`.
  The range, the sign counts and the readings are unchanged.
- The script frozen with the plan also printed the share of shuffles at or
  above the observed gain. The plan names only the mean of the control. The
  share is reported above and enters no reading.
- The authors' totals were compared with a chart, since the article prints
  no counts.
- The plan says that a control at or above 0.01 voids the run. The frozen
  script voided the primary reading only. It now voids both. The control
  is −0.0035, so no reading changed.
- The floor argument under "Strongest surviving rival" is post hoc.
- The branch was cut from `h04/set-key`, which held A04 and was not yet
  merged.

## Next step

None on S06 that these 64 rows can carry. H04 moves to `exploratory`. The
open question is the one a two-by-two design cannot answer: a combined
percept against independent requirements above a floor. S14 varies the
call type and not the source. A source with a graded factor would have to
be found before another plan is worth freezing.
