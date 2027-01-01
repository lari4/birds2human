# B05 · Does a male's shortest mean latency pick his mate?

Written on 2027-01-02 before any latency in S02 was read. It applies the rule
of the [H01 card](../../theories/current/h01.md) to the six male listeners of
D'Amelio et al. (2017). This file is frozen by the commit that adds it. Later
notes go under "After scoring".

- **Status and date.** Retrospective test of a rule fixed beforehand, on
  published data. Already known or seen:
  - The paper reports a group advantage for mates, for stack calls, among male
    listeners in the second of its two trials. Its first trial was the less
    successful one. This is known to everyone who planned this run.
  - [A09](../h01_mate_audit/) read the design columns of all S02 tables: six
    males, both trials, three familiarity categories for stack calls in every
    male and trial. It counted empty and zero cells in outcome columns. For
    the whole male latency table that is 11,659 rows, none empty or zero in
    `latency`, and 54 empty in `answer_calltype`.
  - A09 also saw which 12 male series of other call types had no latency row,
    by familiarity (`familiar` 6, `mate` 4, `unfamiliar` 2), and whether their
    answer count was missing, zero or positive. None is a stack series.
  - No latency has been read as a value, by a person or an agent of this
    project. The four archives have been on the local disk since 2027-01-01
    21:37 UTC.
- **Closest result.** [B01](../h01_familiarity/) applied the same rule to S01
  (other birds, familiar against unfamiliar voices). The rule "shortest mean
  latency" comes from the card and from B01, not from S02. S02 is
  [10.5061/dryad.4g8b7](https://doi.org/10.5061/dryad.4g8b7); paper
  [10.1038/s41598-017-05982-x](https://doi.org/10.1038/s41598-017-05982-x).
- **Claim and rival.** Claim: among his mate, a familiar female and an
  unfamiliar female, a male answers his mate's stack calls fastest. Rival 1:
  chance, each of the three is fastest with probability 1/3. Rival 2:
  familiarity is enough, so the mate beats the unfamiliar female and does no
  better than the familiar one. Rival 3: order, the series played first in the
  stack block is answered fastest whoever it is.
- **Data.** S02 version 1, CC0, read from the open Zenodo copy (record
  4952970). Two archives, pinned by bytes, MD5 and SHA-256 in
  [run.py](run.py), the same files A09 read:
  `m_f_latencies_data.tar` (table `latency_males_tot.csv`) and
  `m_f_n_calls_data.tar` (table `ncalls_male_female.csv`, male rows). The two
  30-call tables, the female tables, the answer-type tables and the audio are
  not read.
- **Prediction clock.** A series is one male, trial, call type and familiarity
  category: 300 playback calls. One row of the latency table is read as one
  answer with its latency. Eligible: every row of a stack series whose
  `latency` is a finite number. Rows without a number are dropped and counted.
  Unanswered playback calls are not in the tables, so the mean is a mean over
  answers, and a time to first reply capped at 1.5 s cannot be computed.
  Answer counts are reported apart. A male without an answer in one of his
  three stack series in a trial is excluded from that trial and named.
- **Split.** There is nothing to fit, so there is no development side. The
  unit is the male listener. The test units are the six males. A09 inspected
  their design columns, so they are not sealed; the register will list them
  as `held-out`, flagged `non-independent` because group outcomes were
  published. Whether two males heard the same familiar or unfamiliar female
  cannot be checked: no column names the source bird.
- **Analysis.**
  - *Rule.* For each male and trial, take the mean latency of his answers to
    the mate's, the familiar female's and the unfamiliar female's stack
    series. The shortest mean gets one point, split among ties.
  - *Primary.* Points won by mates in `trial1`, out of the males ranked. The
    paper names its trials A and B and the tables `trial1` and `trial2`; this
    plan takes `trial1` as trial A. Nothing in the record confirms that.
  - *Baseline.* Chance, 1/3. Equal chances hold if the three series differ
    only in the caller; order is checked below.
  - *Uncertainty.* Exact binomial tail over males,
    P(X ≥ floor(points)) for X ~ Bin(n, 1/3). No interval across six units.
    No row-level test: answers inside a series are not independent.
  - *Readings, fixed here.* With six males ranked: **consistent** if mates win
    5 or more points (tail 13/729 = 0.018); **at or below chance** if mates
    win 2 or fewer; **inconclusive** otherwise. With fewer than six males
    ranked: **not tested**, per-male table only.
  - *Power.* If a mate is truly fastest with probability 0.5, 0.7 or 0.9, the
    run reads "consistent" with probability 0.11, 0.42 or 0.89, and "at or
    below chance" with probability 0.34, 0.07 or 0.001. Under chance it reads
    "at or below chance" with probability 0.68. The run can recognize a nearly
    deterministic marker and little else.
  - *Secondary, reported without a decision.* Trial 2 by the same rule.
    Males whose mate is first in both trials, against a chance of 1/9 each,
    which keeps a male's two trials together. Paired signs and differences of
    mean latency, mate minus familiar and mate minus unfamiliar, in the
    deposited unit. How often the unfamiliar female is slowest.
  - *Controls, with the outcome expected if the claim holds.* Order: points
    by position of the series in the stack block (`familiarity_order`), and
    mate points split by whether the mate was played first; expected, mates
    win whether or not they were played first. Leave one male out; expected,
    the reading never depends on one male. With six males the "consistent"
    reading survives removal only at 6 of 6, and the report says so.
  - *Sensitivity, reported without a decision.* Median latency in place of the
    mean. Only males with at least 5 answers in each series. Only answers that
    are themselves stack calls (`answer_calltype` equal to `stack`), with at
    least 5 in each series. The same rule for the other four call types, as
    context.
  - *Silence.* Answers with a latency and the answer count of the count table
    (`total`), per male and series. Points for the most answers, as a second
    view of responding.
  - *Multiplicity.* One primary count. Nothing else carries a decision. No
    seed: nothing is random.
  - *Latency check, blind to category.* Minimum, maximum, rows above 1.5 and
    rows at or below zero over all used rows of the male table. Ranks do not
    depend on the unit. If values exceed 1.5, the report says that the rows
    are not limited to the window of the Methods; nothing is filtered.
- **Failure.** Against the claim: mates win 2 or fewer of 6 in `trial1`.
  Against a pair-bond marker in particular: mates beat the unfamiliar female
  and not the familiar one, or the rule holds in `trial2` only. Whatever the
  reading, H01 stays `exploratory`: the group result was public and six
  listeners with one set of recordings each cannot confirm anything. Power is
  low, so a miss is logged as inconclusive and nothing goes to
  `theories/failed`. Unresolved in every case: whether a male knows the bird
  or the three recorded calls, and whether one female's calls are answered
  fast by every listener.
- **Reproduction.** With the archives in an empty directory outside Git:

  ```sh
  python3 -I experiments/h01_mate_test/run.py PATH_TO_S02_ARCHIVES
  ```

  The output is compared with `reference.json` by
  `python3 scripts/reproduce.py --s02-dir PATH_TO_S02_ARCHIVES`. Tests on
  invented rows: `python3 -m unittest tests.test_mate_test`.

## After scoring
