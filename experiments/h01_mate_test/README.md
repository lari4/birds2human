# B05 · Does a male's shortest mean latency pick his mate?

The rule of the [H01 card](../../theories/current/h01.md), applied to the six
male zebra finches of D'Amelio et al. (2017), source S02. For each male, the
female whose stack calls he answers with the shortest mean latency gets one
point.

**Reading under the rule frozen in [PLAN.md](PLAN.md): inconclusive.** In
`trial1` mates won 4 of 6 points. Chance gives 4 or more with probability
73/729 = 0.10. The plan asked for 5.

The same four males put their mate first in `trial2`. The other two did so in
neither trial. H01 stays `exploratory`.

This is a retrospective count on published data from six listeners. It does
not show that a male recognizes his mate, and it does not show that he does
not.

Report dated 2027-01-02.

## Order of events

| Time (UTC) | Event |
| --- | --- |
| 2027-01-01 21:37 | A09 downloaded the archives ([audit](../h01_mate_audit/)). It read the design columns and counted empty and zero cells in outcome columns. After its verdict it read the male `total` as missing, zero or above zero, and split the 12 series without latency rows by familiarity. No latency was read as a value. |
| after 21:37 | A09 returned a frozen **no-go** on the trial labels. Its plan said not to plan a per-male ranking on S02 under that audit. The maintainer saw that result and approved this separate plan. |
| by 21:56:21 | [`02fd13e`](https://github.com/lari4/birds2human/blob/02fd13e2d1611d9383b4c460eef4d27132a1050e/experiments/h01_mate_test/PLAN.md) on GitHub: plan, script and tests. |
| 21:56:28 | First run on the archives. Output stored unchanged as [reference.json](reference.json). |

The times come from one machine and the GitHub branch API. The files were on
the local disk before the plan was written; nobody outside the project
witnessed that no latency was read in between.

Known before the plan: the paper's group advantage for mates in its second
trial, and what A09 saw. The plan lists both under
"Status and date" in [PLAN.md](PLAN.md).

## Primary count

`trial1`, stack playback, mean latency over answers, in the deposited unit.
The largest value in the table is exactly 1.5, the limit the Methods give in
seconds.

| Male | Mate | Familiar | Unfamiliar | Fastest | Answers (m, f, u) |
| --- | ---: | ---: | ---: | --- | --- |
| male1 | 0.8605 | 0.9061 | 0.7695 | unfamiliar | 21, 10, 2 |
| male2 | 0.6969 | 0.8052 | 0.7640 | mate | 199, 12, 93 |
| male5 | 0.4403 | 0.3401 | 0.2933 | unfamiliar | 63, 37, 104 |
| male8 | 0.4703 | 0.4888 | 0.5783 | mate | 229, 51, 24 |
| male9 | 0.7247 | 0.8018 | 1.0132 | mate | 28, 12, 22 |
| male11 | 0.4678 | 0.6941 | 0.6799 | mate | 163, 11, 81 |

Points: mate 4, familiar 0, unfamiliar 2. Six males ranked, none excluded, no
ties. Exact tail against 1/3: 0.100.

## Secondary, no decision attached

`trial2`:

| Male | Mate | Familiar | Unfamiliar | Fastest | Answers (m, f, u) |
| --- | ---: | ---: | ---: | --- | --- |
| male1 | 0.7655 | 0.7338 | 0.8222 | familiar | 31, 103, 75 |
| male2 | 0.4743 | 0.6240 | 0.5859 | mate | 127, 121, 96 |
| male5 | 0.5004 | 0.5436 | 0.4386 | unfamiliar | 40, 136, 82 |
| male8 | 0.5115 | 0.6489 | 0.6745 | mate | 216, 85, 199 |
| male9 | 0.7252 | 0.7419 | 0.8972 | mate | 41, 79, 17 |
| male11 | 0.4168 | 0.6483 | 0.5331 | mate | 81, 37, 44 |

Points: mate 4, familiar 1, unfamiliar 1. Tail 0.100.

- **Both trials.** Four males have the mate first in both. If each trial were
  an independent draw at 1/3, four or more of six would do so with probability
  0.0019. The draws are not independent if a male heard the same recordings
  twice, which the record does not settle. The number says that these four
  males (`male2`, `male8`, `male9`, `male11`) kept their mate first across two
  days and two audience pairs. It does not say why. The other two did not keep
  an order: `male1` reversed his completely and `male5` swapped mate and
  familiar female.
- **Mate against the familiar female.** Faster in 5 of 6 males in each trial.
  (The sign tail for 5 of 6 is 7/64 = 0.11. It was added by hand after
  scoring; the plan does not ask for it and the script does not print it.)
  Median difference −0.061 in `trial1` and −0.090 in
  `trial2`; range −0.226 to +0.100 and −0.232 to +0.032.
- **Mate against the unfamiliar female.** Faster in 4 of 6 and 5 of 6. Median
  difference −0.088 and −0.114.
- **Familiarity alone.** The familiar female was faster than the unfamiliar
  one in 2 and 3 of 6 males and was fastest of the three 0 and 1 times. The
  unfamiliar female was slowest in 2 and 3. The pattern is not "only strangers
  lose".

## Controls

- **Order in the block.** Expected if the claim holds: mates win whether or
  not they were played first. `trial1`: the mate was played first for one male
  and lost; played later for five and won four. `trial2`: played first for
  three and won all three; later for three and won one. Pooled, 3 of 4 when
  first and 5 of 8 when later.

  Points by position in the block, whoever was played there (positions 1, 2,
  3): `trial1` 1, 2, 3; `trial2` 4, 0, 2. In `trial1` the first-played series
  won once, which counts against the order rival. In `trial2` it won 4 of 6,
  the same score as the mate: three of the four mate wins there came with the
  mate played first, and `male1`'s familiar female was played first and won.
  Order is not excluded for `trial2`.

  Three of the four males who put the mate first in both trials did so while
  her position changed (3→1, 2→1, 2→1). For `male11` she was third both times.
  In all three changes she moved to first place, so these cases do not separate
  the mate from the first position in `trial2`.
- **Leave one male out.** Mates win 3 or 4 of the remaining five, depending on
  who is removed. No removal reaches a test, and no removal erases the
  majority.
- **Largest male.** One male supplies 26% of the stack answers in `trial1`
  and 31% in `trial2`. Males are weighted equally, so this does not move the
  count.

## Sensitivity

| Variant | `trial1` mate points | `trial2` mate points |
| --- | --- | --- |
| Median latency | 3 of 6 | 3 of 6 |
| At least 5 answers per series | 4 of 5 (`male1` out) | 4 of 6 |
| Stack answers only, at least 5 | 2 of 3 | 4 of 6 |

The median moves `male9` from mate to familiar in both trials. His mean
advantage for the mate is 0.077 and 0.017.

Other call types, mate points of males ranked, `trial1` then `trial2`:
distance 2 of 6 and 3 of 6, hat 2 of 4 and 2 of 4, kackle 1 of 4 and 1 of 3,
tet 0 of 4 and 3 of 6. Nothing there.

## Silence

The tables do not list unanswered playback calls. Each series had 300.

- Latency rows are fewer than `total` of the count table in every series (for
  example 199 against 326). The largest latency is exactly 1.5. A latency table
  limited to the 1.5 s window of the Methods would fit that; the record does
  not say so, and it does not say what `total` counts.
- `total` is not a count of answered playback calls. It exceeds the 300 calls
  of a series in three stack series (326, 382, 351), and it is not a whole
  number in 7 of the 36. The sums below cannot be read as response rates.
- `trial1`: `total` sums to 1,031 for mates, 178 for familiar and 414 for
  unfamiliar females. The mate had the highest `total` in 5 of 6 males.
- `trial2`: 780, 826 and 727. Highest `total`: mate 3 males, familiar 3. The
  mate's lead in `trial1` is gone.
- **Correction, 2027-01-02.** The script cut each `total` to a whole number
  before summing. The sums of the deposited values are 1,032.14, 179.58 and
  414.94 in `trial1` and 780.68, 826.00 and 727.60 in `trial2`. The largest
  difference is 1.6. No latency, point or reading depends on it.
  [reference.json](reference.json) keeps the first output.
- `male1`'s series for the unfamiliar female in `trial1` has a `total` of 3 and
  two latency rows. His `trial1` ranking rests on those two latencies.

## What this supports

- **Supported.** In this table, four of six males answered their mate's stack
  calls with the shortest mean latency, in both trials. Five of six were faster
  to the mate than to the familiar female.
- **Strongest rival left.** The male knows the recordings, or one female's
  recorded calls draw fast answers from anyone. No column names the source
  female or the exemplar, so listeners cannot be compared on one recording.
  Chance also remains: 4 of 6 is the frozen "inconclusive".
- **Order, in `trial2`.** The first-played series won as often as the mate
  there (4 of 6). `trial1` counts against order; `trial2` cannot tell the two
  apart.
- **How much he calls.** In 9 of the 12 rankings the fastest female is also
  the one with the highest `total` and the most latency rows: 5 of 6 in
  `trial1`, 4 of 6 in `trial2`. All four mate wins in `trial1` are of this
  kind. A male who calls more during a series may answer sooner on average
  without timing his calls to the mate. These tables cannot separate faster
  timing from more calling. The overlap is counted from
  [reference.json](reference.json); the mechanism is a conjecture.
- **Most damaging case.** `male5`, `latency_males_tot.csv`, `trial1` stack
  series: his mate is the slowest of the three, 0.4403 against 0.3401 and
  0.2933, on 63, 37 and 104 answers. He does not put her first in `trial2`
  either.
- **Cheapest next observation.** The member names of
  `wav_files_playback.tar`, which nobody had listed when this was written
  ([A10](../h01_stimulus_names/) has since listed them). If they name the source
  females, the same tables can show whether a female's calls are answered fast
  by males who are not her mate.

The paper reports its group advantage for mates in the second trial. This
count finds the same four males in both. The two analyses differ (a mixed
model over all answers against a rank per male), and `trial1` as the paper's
trial A is an assumption.

## Checks

- 22 tests on invented rows, plus one on the committed output
  ([test_mate_test.py](../../tests/test_mate_test.py)). Before the freeze they
  caught 22 of 22 deliberate faults in the script.
- A second run gives a byte-identical output.
  `python3 scripts/reproduce.py --s02-dir PATH` compares it with
  [reference.json](reference.json).
- The same agent that ran the test recomputed every mean, answer count and
  winner of both tables above, and the median winners, with separate code on
  another Python build. They agree. That code is not committed, and no second
  person or agent did it.
- The run did not deviate from the plan. Added to this report after scoring:
  the sign tail, the overlap between fastest and highest `total`, and the
  correction to the `total` sums. The first version of this report left out
  the planned points by position; a review on 2027-01-02 restored them.

## Reproduce

```sh
python3 -I experiments/h01_mate_test/run.py PATH_TO_S02_ARCHIVES
```

Data: D'Amelio, Klumb, Adreani, Gahr and ter Maat (2017), *Scientific Reports*,
[10.1038/s41598-017-05982-x](https://doi.org/10.1038/s41598-017-05982-x), data
[10.5061/dryad.4g8b7](https://doi.org/10.5061/dryad.4g8b7), CC0. See
[SOURCES.md](../../SOURCES.md).
