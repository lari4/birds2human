# B04 · Does the order-by-source pattern of S06 carry to a sound set the model has not seen?

Written on 2026-12-27 before any outcome value of the S06 tables was read.
This plan stays as committed. Later changes go under "After scoring".

- **Status and date.** Reanalysis of published trials under a frozen plan,
  2026-12-27. It is not blind and it confirms nothing: the outcomes are
  public, and the article reports them by treatment. Viewed so far:
  - Everything listed in the [A04 plan](../h04_set_key/PLAN.md) and
    [report](../h04_set_key/README.md): the record description, the article's
    Methods and supplement, the text of the two R scripts, and the design
    columns `date`, `caller_ID`, `trt`, `shrike` and `call_source` of both
    tables.
  - The direction of the published result: flocks approached the shrike
    model mostly when the alert call came first and both calls came from one
    speaker. The article's percentages per treatment were seen when A04 was
    planned. They were not looked up again for this plan and no number from
    them enters a rule below.
  - Not viewed: any value of `2m`, `wing` or `flock_size`, in either table.

  Given the published percentages, the mean gain defined below is nearly
  fixed in advance. What the table can add is how the gain is spread over
  the 16 sets, whether one set carries it, and whether it survives when sets
  tested on the same day stay out of the fit.
- **Closest result.** [Suzuki and Matsumoto (2022)](https://doi.org/10.1038/s41467-022-33360-3),
  source S06, is the study being reanalysed. 16 call sets, each played in
  four treatments (alert then recruitment, or the reverse; from one speaker,
  or split over two) to four different flocks: 64 trials. Reused from this
  repository: [A04](../h04_set_key/README.md) read the design columns of the
  same 64 rows and found the set key. [B03](../h03_alarm/) is the precedent
  for comparing a smoothed additive model with a smoothed combination model
  by Brier score.
- **Claim and rival.** This is a forecast. Claim: on a withheld set, a model
  that knows the treatment cell (order and number of speakers together)
  predicts approach better than a model that adds a separate shift for order
  and a separate shift for the number of speakers. Rivals:
  - *Sum of separate shifts.* Each factor moves the approach probability by
    a fixed amount. It cannot place the response in one cell.
  - *Two independent requirements.* A flock approaches when the order is
    right and, independently, when the source is single. This is additive on
    the logit scale and it can place the response in one cell.
  - *One salient set.* A single call set produces the whole pattern.

  A gain over the first rival does not separate a combined percept from the
  second. A response confined to one cell is almost exactly additive on the
  logit scale: an invented study in which every set responds in 1A-R only
  gives a gain of 0.052 over the sum of shifts and 0.002 over the logit
  model. So the logit contrast is reported as the strict one and is not the
  primary contrast.
- **Data.** S06, Figshare record 18007046, version 1, as pinned in A04:
  `merge_binary.txt` (SHA-256 `1025…6979`) and `merge_proportion.txt`
  (`bafc…35c2`), 64 rows each. Reuse terms are unstated, so no file and no
  row goes into Git. Public, no sign-in. Columns used: `caller_ID`, `trt`,
  `date`, `call_source`, `2m`, `wing`. The count table is used for one
  check: that each 0/1 outcome equals "count above zero". `flock_size` and
  `shrike` enter no model.
- **Prediction clock.** Anchor: the start of playback to a flock. Known by
  then: the treatment, which is the order of the two calls and the number of
  speakers, and the outcomes of flocks that heard other sets. Not used:
  flock size, which was counted during playback; the date; the specimen. An
  opportunity is one flock, one trial. A flock with outcome 0 is an
  opportunity without a response. The table has no missing cell (A04).
  Nothing is excluded. Trials that the authors repeated or dropped are not
  in the table and cannot be recovered.
- **Split.** Leave one set out, 16 times, by `caller_ID`. The four flocks of
  the withheld set are scored by models fitted on the other 15 sets. By the
  article's Supplementary Table 3 no bird supplies calls to two sets, so no
  sets are linked. Sets are not independent in three ways that the split
  does not remove: 7 of 13 dates carry trials of several sets, one of two
  shrike specimens serves each set, and no column names a flock or a site.
  For the first, a second fit also keeps out of training every set that
  shares a date with the withheld one. In the register each set is
  `held-out` and `non-independent`.
- **Analysis.**
  - *Outcomes.* Primary: `2m`, at least one bird within two metres. Secondary:
    `wing`, reported the same way and never used for the reading of H04.
  - *Models.* Six, all with 0.5 successes and 0.5 failures added to every
    training cell: one share for all flocks; by order; by number of
    speakers; `sum`, the least-squares sum of the order and speaker shifts
    in probability, kept inside the range the cell model can state; `logit`,
    additive effects on the logit scale; `cell`, one share per treatment.
  - *Primary contrast.* Brier score of `sum` minus Brier score of `cell` on
    each withheld set, averaged over the 16 sets with equal weight. Positive
    favours the claim.
  - *Strict contrast.* The same with `logit` in place of `sum`. Secondary.
  - *Practical threshold.* 0.01. In a balanced two-by-two design a gain of
    0.01 over the sum of shifts means that the effect of order is about 40
    percentage points larger with one speaker than with two.
  - *Stability.* The mean gain is recomputed with each set removed from the
    data altogether, as the card asks.
  - *Reading,* for each contrast. `consistent`: gain at least 0.01 and above
    zero without any single set. `against`: gain at or below zero.
    `unresolved`: anything between.
  - *No interval and no p-value.* [power.json](power.json) holds 1,000
    invented studies of this size per scenario, made by `run.py --power`
    before any outcome was read. A 95% bootstrap interval over sets excludes
    zero in 21 to 28% of studies when one cell responds at 0.8 and the others
    at 0.15, and in 49 to 67% at 0.9 against 0.1. That is too little to run
    a test over 16 sets. The reading is a description with known error
    rates in the same simulation:

    | Invented truth | `consistent` | `against` |
    | --- | ---: | ---: |
    | No effect, or two separate shifts | 1 to 3% | 80 to 84% |
    | One cell at 0.6, others 0.25 | 15 to 25% | 43 to 50% |
    | One cell at 0.8, others 0.15 | 65 to 75% | 3 to 7% |
    | One cell at 0.9, others 0.1 | 91 to 97% | under 1% |
    | Two independent requirements, 0.8 each | 11 to 20% | 29 to 48% |

    The strict contrast reads `consistent` in at most 50% of studies in any
    scenario and in 1 to 2% under two independent requirements.
  - *Seed* 20261227 for the control. *Multiplicity:* one primary outcome and
    one primary contrast. The strict contrast, `wing`, the split by
    `call_source`, the date-blocked fit and priors of 0.25 and 1.0 are
    declared here as secondary and are not searched further.
- **Failure.**
  - *Negative control.* Permute the four outcomes within each set 1,000
    times and repeat the primary contrast. The mean should sit near −0.003,
    the value under no effect in the simulation. A mean at or above 0.01
    voids the run: the split leaks.
  - *Stop* before any fit if a file differs from its pinned checksum, if the
    table is not 16 sets by four treatments, if an outcome is not 0 or 1, or
    if the two tables list different trials in one row. Rows where the 0/1
    outcome and the count disagree are counted and reported and do not stop
    the run.
  - *Against the claim.* Primary gain at or below zero: the published
    pattern does not transfer to unseen sets. In the simulation this
    happens in 3 to 7% of studies when the pattern is strong.
  - *Unresolved.* A gain between zero and 0.01, or a gain that turns
    non-positive without one set. In the second case no claim of stable
    transfer is made, as the [methodology](../../docs/METHODOLOGY.md) says.
  - *What a `consistent` reading supports.* That knowing the cell predicts
    approach to unseen sets of these 64 flocks better than a sum of shifts
    does. Only a `consistent` strict contrast would speak against two
    independent requirements. Neither says anything about meaning or
    syntax. The question stays `exploratory` whatever the reading, because
    the outcomes were public before the plan.
- **Reproduction.**

  ```sh
  python3 -I experiments/h04_transfer/run.py --power   # prints power.json, reads no data
  python3 -I experiments/h04_transfer/run.py PATH_TO_S06_FILES
  python3 -m unittest discover -s tests -p test_h04_transfer.py -v
  ```

  The second command prints `reference.json`. The authors' mixed models are
  not refitted: their scripts are downloaded code and are not run. Their
  result is checked only by comparing the number of flocks responding per
  treatment with the article, after scoring.

## How this plan changed before the data

Recorded because the rule moved while it was being written. No outcome had
been read at any point.

1. The first draft took the logit model as the only rival, with a threshold
   of 0.02, as a direct reading of the [card](../../theories/current/h04.md).
2. The simulation on invented probabilities showed that this contrast
   reads `consistent` in under half of studies even at 0.9 against 0.1, and
   the invented one-cell study above showed why.
3. The sum of shifts became the primary rival, the logit model the strict
   one, and the threshold was set at 0.01 from the two-by-two arithmetic
   above. An interval over sets was dropped for the reason given under
   Analysis.

## After scoring

Append a dated report with raw counts, attrition, effect sizes and intervals, control results, deviations, code revision and next test. Keep the original plan intact.

### 2026-12-27 · report

First scored with the script committed in `97cd018`. The committed
[reference.json](reference.json) comes from the later revision of `run.py`
beside it, which differs in the ways listed under Deviations. Full report:
[README.md](README.md).

- **Counts.** 64 flocks in 16 sets, none excluded, no stop rule fired. The
  two tables agree in 64 of 64 rows. Flocks approaching within 2 m: 13, 3, 2
  and 3 of 16 for `1A-R`, `2A-R`, `1R-A` and `2R-A`. Wing flicking: 15, 4, 1
  and 3.
- **Primary contrast.** Mean gain of `cell` over `sum` 0.0223, positive in
  12 sets and negative in 4. Without one set: 0.0137 to 0.0318. Reading:
  `consistent`. No interval, as planned.
- **Strict contrast.** Gain over `logit` 0.0133. Without one set: 0.0069 to
  0.0214. Reading: `consistent`.
- **Secondary.** `wing`: 0.0320 over `sum` and 0.0201 over `logit`, both
  `consistent`. Date-blocked fit, 10 to 15 training sets: 0.0255 and
  0.0141. Priors 0.25 and 1.0: 0.0221 and 0.0225. By call source: larger in
  `mix` than in `solo` sets, numbers withheld (see Deviations).
- **Control.** Mean gain with labels permuted within sets: −0.0035. Not
  void.
- **Prediction clock, clarified.** The models are fitted after the fact on
  every other set, including sets tested later. The start of playback limits
  what is known about the scored flock and not the training rows.
- **Deviations.** Two descriptive outputs were added after the first run
  and changed no other value. The frozen script let the control void the
  primary reading only. It now voids the strict reading too, as the plan's
  text says. The control is −0.0035, so no reading changed. The gain of each
  set, the gain without each set and the declared split by call source were
  removed from `reference.json` after review, because they give back outcomes
  of named sets. `run.py --per-set` prints them for a reader who has the
  tables. The share of shuffles at or above the
  observed gain, 5 of 1,000, was printed by the frozen script, is reported
  and enters no reading. The authors' totals were checked against a chart.
  A `consistent` strict contrast does not rule out two independent
  requirements above a floor of approaches. That limit was seen after the
  outcomes and is in the report. So is a second one: given the published
  totals, the stability rule could hardly fail.
- **Next test.** None that these 64 rows can carry.
