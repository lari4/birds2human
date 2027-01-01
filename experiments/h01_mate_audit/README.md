# A09 · Do the S02 tables allow a three-way test of H01?

[H01](../../theories/current/h01.md) asks whether a male zebra finch's fastest
reply singles out his mate among a mate, a familiar female and an unfamiliar
female. This audit checks whether the tables D'Amelio et al. (2017) deposited
keep what that test needs. It answers
[issue #3](https://github.com/lari4/birds2human/issues/3).

**Verdict under the rule frozen in [PLAN.md](PLAN.md): no-go.** Condition 3
failed. The tables name the trials `trial1` and `trial2`, and the fixed label
set holds only `A`, `B`, `1` and `2`. No cell of the decisive latency table
could be mapped, so conditions 4 to 6 were not evaluated.

**Post hoc, with those two labels read as trials A and B and nothing else
changed: all six conditions pass.** The six males are linked across both
trials, and each has all three familiarity categories for stack calls in both.
This reading was made after the verdict and does not replace it.

So the tables hold what the issue asks for. A test plan has to settle the trial
labels and the points under [Limits](#limits) before it reads an outcome.

No latency, answer type or answer count was read as a value, ranked or
summarized, and no model was fitted. The audit makes no claim about birds.

Report dated 2027-01-02.

## Order of events

| Time (UTC) | Event |
| --- | --- |
| 2027-01-01, by 21:37:18 | [`b45e80d`](https://github.com/lari4/birds2human/blob/b45e80d8d26034a7bba424e65ef162a9bae83e14/experiments/h01_mate_audit/PLAN.md) on GitHub: plan, script and tests, before any S02 file was downloaded. |
| 21:37:45 | Four archives downloaded from Zenodo record 4952970, without sign-in. Bytes and MD5 equal the pins in the plan. |
| by 21:38:44 | Pass 1 (`inventory`) printed member names, headers and type counts. [`1fceb6c`](https://github.com/lari4/birds2human/blob/1fceb6c0e8b82a5880d75a514be649061f5d9538/experiments/h01_mate_audit/columns.json) on GitHub: [columns.json](columns.json), written from those names, the record's usage notes and the Methods. |
| after that | Pass 2 (`audit`) gave the verdict in [reference.json](reference.json). |
| after the verdict | [post_hoc.py](post_hoc.py) (`c2bf9da`, committed before it ran) and [silence.py](silence.py), with outputs [post_hoc.json](post_hoc.json) and [silence.json](silence.json). |

The times come from one machine and from the GitHub branch API. Nobody outside
the project witnessed the order.

## Files

Record: Dryad [`10.5061/dryad.4g8b7`](https://doi.org/10.5061/dryad.4g8b7),
version 1, published 2018-06-22, CC0. Dryad holds downloads from new accounts,
so the files came from the open copy Zenodo serves under the same DOI
([record 4952970](https://zenodo.org/records/4952970), licence `cc-zero`). The
Dryad API lists the same five names, byte sizes and MD5 values.

| Archive | Bytes | Tables | Read |
| --- | ---: | ---: | --- |
| `m_f_latencies_data.tar` | 1,838,080 | 6 | yes |
| `m_f_n_calls_data.tar` | 104,448 | 5 | yes |
| `types_of_answers_proportion_m_f.tar` | 40,960 | 2 | yes |
| `stack_stack_baseline_data.tar` | 2,560 | 1 | yes |
| `wav_files_playback.tar` | 21,430,784 | | not downloaded |

SHA-256 values are in [columns.json](columns.json) and `SOURCES.md`. The four
archives hold 14 comma-delimited tables and no documentation file.
[inventory.json](inventory.json) lists every member with its header.

## What each table keeps

A series is one listener, trial, call type and familiarity category: 300
playback calls. No table has a series column. The four columns together
identify the series, and `pb_order` gives its position in the trial.

| Table | Scope | Rows | Series | One row is |
| --- | --- | ---: | ---: | --- |
| `latency_males_tot.csv` | whole series, males | 11,659 | 168 | one answer |
| `latency_females_tot.csv` | whole series, females | 14,547 | 190 | one answer |
| `latency_males_first30calls.csv` | first 30 calls, males | 1,217 | 131 | one answer |
| `latency_females_first30calls.csv` | first 30 calls, females | 1,598 | 147 | one answer |
| `m_answers_last30.csv` | last 30 calls, males | 1,219 | 129 | one answer |
| `f_answers_last30.csv` | last 30 calls, females | 1,707 | 150 | one answer |
| `ncalls_male_female.csv` | whole series, both sexes | 396 | 396 | one series |
| `ncalls_male_first30.csv` | first 30 calls, males | 180 | 180 | one series |
| `ncalls_male_last30.csv` | last 30 calls, males | 176 | 176 | one series |
| `ncalls_female_first30.csv` | first 30 calls, females | 216 | 216 | one series |
| `ncalls_female_last30.csv` | last 30 calls, females | 207 | 207 | one series |
| `males_prop_ans_type.csv` | answer types, males | 176 | 176 | one series |
| `females_prop_ans_type.csv` | answer types, females | 207 | 207 | one series |
| `mate_stacks_baseline_pb1.csv` | baseline, both sexes | 12 | | one bird |

"One answer" is read from the shape: several rows per series and one latency in
each. The record does not define the row.

Every table except the baseline one has these design columns:

| Needed | Column | Values |
| --- | --- | --- |
| Listener | `id` (`indiv` in the answer-type tables) | `male1`, `male2`, `male5`, `male8`, `male9`, `male11` and the six `female` counterparts |
| Trial | `trial` | `trial1`, `trial2`; `1`, `2` in `ncalls_male_female.csv` |
| Female category | `familiarity` | `mate`, `familiar`, `unfamiliar` |
| Call type | `pb_type` (`pb_calltype`) | `distance`, `hat`, `kackle`, `stack`, `tet`, and `song` for female listeners |
| Position | `pb_order`, `familiarity_order` | `1` to `15` for males, `1` to `3` within a block |
| Audience pair | `audience` | seven labels |

`couple` (`c1` … `c11`, or `1` … `11`) names the pair, except in the two
first-30 latency tables and the answer-type tables. The answer-type tables
also lack `pb_order`, `familiarity_order` and `audience`. The baseline table
writes birds as `m1` and `f1`.

In the frozen audit the outcome columns (`latency`, `answer_cluster`,
`answer_calltype`, the answer flags and timestamps, and every count and
proportion) were checked for empty and zero cells only. After the verdict,
`silence.py` also read `total` for the 180 male series as missing, zero or
above zero. `ex_unit`, `max` and `max_50` have unclear names and were
treated as outcomes.

## Counts

Frozen run: no cell of `latency_males_tot.csv`, or of any other table that
writes `trial1` and `trial2`, mapped, so their coverage counts in
[reference.json](reference.json) are 0. `ncalls_male_female.csv` writes `1` and
`2` and mapped all 396 series, with six males complete for stack calls in both
trials. That is a count of series present, which the frozen rule does not use
for conditions 4 to 6.

Post hoc, from `latency_males_tot.csv`:

| | Trial 1 | Trial 2 | Both |
| --- | ---: | ---: | ---: |
| Male listeners | 6 | 6 | 6 |
| Males with mate, familiar and unfamiliar for stack calls | 6 | 6 | 6 |

The two 30-call scopes are thinner and stay apart from the whole-series table:

| Table | Trial 1 | Trial 2 | Both |
| --- | ---: | ---: | ---: |
| `latency_males_first30calls.csv` | 2 | 5 | 2 |
| `m_answers_last30.csv` | 2 | 6 | 2 |

The same agent that wrote the audit recounted the male IDs, the series and the
three counts of the first table with separate code on another Python build.
They agree. The recount code is not committed, and no second person or agent
did it.

## Silence

A silent series is one with no latency row and a zero `total` in
`ncalls_male_female.csv`. The latency tables hold answers only, and the count
table holds one row for every series, answered or not. A missing latency row
alone is not silence: of the 12 male series without one, 7 are silent by this
rule and 5 are unresolved.

From [silence.json](silence.json), post hoc:

- The count table has 180 male series: 15 for each male in each trial, as the
  Methods describe.
- 168 of them have latency rows. All 168 have a positive answer count.
- 12 have no latency row: 7 with a count of zero, 1 with a positive count, and
  4 with no count and no `pb_order`. The record does not say whether those 4
  were played.
- None of the 12 is a stack series (`hat` 5, `kackle` 5, `tet` 2). For stack
  calls every male has latency rows in all six series.

Within a series the tables do not list the playback calls that got no answer.
Only the two last-30 tables carry the time of the playback call. Whether a row
exists only for answers inside the 1.5 s limit of the Methods is not stated. The one series with a positive count
and no latency row fits that reading and does not prove it.

## Limits

- **Six listeners.** The test can have at most six independent units. With
  chance at 1/3, five of six mates ranked first has probability 13/729 = 0.018
  and four of six 73/729 = 0.10. Anything short of five of six is weak.
- **Trial labels.** Nothing in the record says that `trial1` is the paper's
  trial A. The Methods give one trial a day on days 5 and 6.
- **No stimulus key.** `pb_cluster` has 15 values for males and each is one
  call type and familiarity pair, so it is a code for the series type. No
  column names the female whose calls were played or which of her three
  recorded calls it was. The mate follows from `couple`. The familiar and the
  unfamiliar female do not. The card's check "compare rankings across listeners
  hearing the same recording" cannot be made from these tables.
- **Audience.** Each male had one audience pair in a trial and a different one
  in the other, as the Methods say. Trial and audience cannot be separated
  within a male.
- **The published result is known.** The paper reports a group advantage for
  mates in the second trial. A test here is a retrospective check, as the card
  says.
- **Seen so far.** Which 12 non-stack series had no latency row, by call type,
  trial and familiarity (`familiar` 6, `mate` 4, `unfamiliar` 2). The frozen
  plan said rows are never counted by familiarity, so this split is a
  deviation. Also seen: that every male has latency rows for every whole-series
  stack block in both trials; the stack coverage by trial in the first-30 and
  last-30 tables above (2 and 5, 2 and 6 males); and the empty and zero cell
  counts per outcome column in [reference.json](reference.json). A later plan
  should list all of this as seen.
- **Version.** The Zenodo copy matches the Dryad file list by name, size and
  MD5. The Dryad files themselves were not downloaded.
- `wav_files_playback.tar` was not requested. Stimulus file names might name
  the source birds; nobody has looked.

## Checks

- 23 tests on invented archives and on the committed results
  ([test_mate_audit.py](../../tests/test_mate_audit.py)). Before the freeze
  they caught 19 of 19 deliberate faults in the script.
- `python3 scripts/reproduce.py --s02-dir PATH` reruns the frozen audit and
  compares it with [reference.json](reference.json). It does the same for the
  two post hoc scripts.
- The post hoc scripts were written after the verdict. `reproduce.py --s02-dir`
  reruns both and compares them with [post_hoc.json](post_hoc.json) and
  [silence.json](silence.json), and a test pins the counts this report quotes.
  The recount with separate code covered the male IDs, the series and the three
  stack counts of the whole-series table, not the silence states.

## Reproduce

Put the four archives in an empty directory outside Git, under their original
names.

```sh
python3 -I experiments/h01_mate_audit/inventory.py inventory PATH
python3 -I experiments/h01_mate_audit/inventory.py audit PATH --columns experiments/h01_mate_audit/columns.json
python3 -I experiments/h01_mate_audit/post_hoc.py PATH --columns experiments/h01_mate_audit/columns.json
python3 -I experiments/h01_mate_audit/silence.py PATH
```

Data: D'Amelio, Klumb, Adreani, Gahr and ter Maat (2017), *Scientific Reports*,
[10.1038/s41598-017-05982-x](https://doi.org/10.1038/s41598-017-05982-x). See
[SOURCES.md](../../SOURCES.md).
