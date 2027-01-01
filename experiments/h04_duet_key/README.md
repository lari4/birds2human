# A08 · Unit-key audit of S17

Does Dataset S1 of Ręk and Magrath (2023) hold a per-trial table from which a
later test of [H04](../../theories/current/h04.md) can hold out whole
independent units? Under the rule frozen in [PLAN.md](PLAN.md), **no**. The
verdict is **no-go**.

The single sheet `DatasetS1` holds 288 data rows — two rows per pair, one for
each sex — instead of the 144 rows the frozen rule requires. Four of the seven
frozen conditions fail:

- **Condition 2 (`row_count`).** 288 data rows instead of 144.
- **Condition 3 (`treatments`).** Six raw treatment labels have 48 rows each
  instead of 24 rows each.
- **Condition 5 (`unit_key`).** All 144 values of `pair` (`1` to `144`) repeat
  across the 288 rows (`repeated_unit_keys`).
- **Condition 7 (`methods_consistency`).** Fails because conditions 2, 3 and 5
  fail.

This is a count over design columns of real trials. No outcome value was kept,
displayed, counted by treatment or summarized, and no model was fitted. It makes
no claim about birds.

Report dated 2026-12-30.

## Order of events

- **2026-12-30 10:11 UTC — commit 1 ([`7319b13`](https://github.com/lari4/birds2human/blob/7319b1332fb6c2e941c97b9e8ad0298b422f0e92/experiments/h04_duet_key/PLAN.md)).**
  Frozen plan ([PLAN.md](PLAN.md)), audit script ([inventory.py](inventory.py))
  and tests ([test_duet_key.py](../../tests/test_duet_key.py)), committed and
  pushed before the download. Drafted by an agent (agy, Gemini) without network;
  two tests were added in review before the freeze.
- **2026-12-30 10:12 UTC — download.** `41598_2023_43508_MOESM1_ESM.xlsx` was
  downloaded from the link on the article page (`static-content.springer.com`)
  without sign-in: 16,919 bytes, SHA-256
  `5fa2b0d6edf00bcf722523b9346757669e4f7217c81b283ccb29013865cd07d0`.
- **2026-12-30, by 10:13 UTC — headers pass and commit 2 ([`dbc5f68`](https://github.com/lari4/birds2human/blob/dbc5f68ced899c7e868e1994b30e629e9ca0299e/experiments/h04_duet_key/columns.json)).**
  Pass 1 (`headers`) inspected sheet names, column types and the header row
  without printing any data cell. From those names and the Methods alone,
  [columns.json](columns.json) and the dated pre-pass-2 note in
  [PLAN.md](PLAN.md#after-the-audit) were committed and pushed. That note
  recorded before pass 2 that 288 data rows fail condition 2 and fix the frozen
  verdict as no-go by layout.
- **2026-12-30 — pass 2 and post hoc check.** Pass 2 (`audit`) ran unchanged to
  produce [reference.json](reference.json). After the verdict, a separate
  design-columns-only script ([post_hoc.py](post_hoc.py)) summarized the
  two-rows-per-pair layout in [post_hoc.json](post_hoc.json).

The commit and download timestamps come from the maintainer's machine.

## Run it

Place `41598_2023_43508_MOESM1_ESM.xlsx` in an empty directory outside Git.
Nothing here downloads it.

```sh
python3 -I experiments/h04_duet_key/inventory.py audit PATH_TO_S17_WORKBOOK --columns experiments/h04_duet_key/columns.json
python3 -I experiments/h04_duet_key/inventory.py audit PATH_TO_S17_WORKBOOK --columns experiments/h04_duet_key/columns.json | diff - experiments/h04_duet_key/reference.json
python3 -I experiments/h04_duet_key/post_hoc.py PATH_TO_S17_WORKBOOK --columns experiments/h04_duet_key/columns.json | diff - experiments/h04_duet_key/post_hoc.json
python3 -m unittest discover -s tests -p test_duet_key.py -v
```

The first command prints [reference.json](reference.json). `-I` keeps Python
from importing anything beside the data. Both scripts stop if the file byte size
or SHA-256 differs from [columns.json](columns.json). Keep the original file
name: both reports record it, so a renamed copy passes the checksum and still
shows a difference in the two `diff` commands and in
`python3 scripts/reproduce.py --s17-file PATH_TO_S17_WORKBOOK`, which compares
the audit with [reference.json](reference.json).

## Source, terms and what was read

S17: Paweł Ręk and Robert D. Magrath (2023), "The quality of avian vocal duets
can be assessed independently of the spatial separation of signallers",
*Scientific Reports*, [10.1038/s41598-023-43508-w](https://doi.org/10.1038/s41598-023-43508-w)
(PMC10543378).

| File | Bytes | SHA-256 |
| --- | ---: | --- |
| `41598_2023_43508_MOESM1_ESM.xlsx` | 16,919 | `5fa2b0d6edf00bcf722523b9346757669e4f7217c81b283ccb29013865cd07d0` |

**Reuse terms.** The article page states CC BY 4.0 for the article and for
material included in it unless indicated otherwise in a credit line. The
workbook has no separate licence line. The workbook is not in Git. Git holds
only the filename, byte size, SHA-256, sheet and column names, and counts over
design columns.

**What was read.** From the article (PMC10543378): Abstract, Materials and
Methods, data availability statement and supplementary file listing. From the
workbook: sheet names, header row, per-column cell types, values of the design
columns `treatment`, `pair` and `sex`, and empty-cell counts of the two outcome
columns. Three tools opened it: the frozen [inventory.py](inventory.py), the
later [post_hoc.py](post_hoc.py) through the frozen reader, and a spreadsheet
library in the reviewer's recount, asked only for the three design columns (see
[Checks after the verdict](#checks-after-the-verdict)).

**What was not read.** Results, Discussion, figures and tables of the article;
the supplementary PDF (`41598_2023_43508_MOESM2_ESM.pdf`, not downloaded); any
cell value of `duet/pair` or `song/individual`. For these two columns "not read"
means that no value was kept, printed or summarized. The frozen reader does
parse every cell of the sheet in memory, outcome cells included, to find its
type and whether it is empty, and then discards the value.

## Inventory and design counts

All numbers below come from [reference.json](reference.json).

The workbook has 1 sheet, `DatasetS1` (1 candidate trial sheet, 0 documentation
sheets). Its first non-empty row passes the header rule. It contains 289
non-empty rows (1 header row and 288 data rows) and 5 columns.

| Column | Kind | Role in `columns.json` | Empty | Distinct | Content |
| --- | --- | --- | ---: | ---: | --- |
| `treatment` | design | `treatment` | 0 | 6 | Six raw treatment labels, 48 rows each |
| `pair` | design | `unit_key` | 0 | 144 | Pair numbers `1` to `144`, each repeated |
| `sex` | design | none | 0 | 2 | `female` (144 rows) and `male` (144 rows) |
| `duet/pair` | outcome | — | 144 | not read | Pair duet response (unread) |
| `song/individual` | outcome | — | 0 | not read | Individual song initiation response (unread) |

## Treatment labels

`treatment_map` was `null` in [columns.json](columns.json) because no cell value
had been seen before pass 2. The six raw labels in `treatment` map without
ambiguity to the six treatments described in the Methods:

| Raw label in `DatasetS1` | Rows | Canonical treatment in `PLAN.md` | Description in Methods |
| --- | ---: | --- | --- |
| `Control` | 48 | `regular_normal` | Regular tempo at 1 note/s |
| `Slow tempo` | 48 | `regular_slow` | Regular tempo, each note delayed 59 ms |
| `Offset` | 48 | `regular_offset` | Regular notes offset by 59 ms |
| `Single caller irregular` | 48 | `single_irregular` | One caller irregular |
| `Both irregular` | 48 | `both_irregular` | Both irregular, with copying |
| `Fully irregular` | 48 | `fully_irregular` | Fully irregular, with overlap |

## What the file lacks

Dataset S1 carries no column for:

- split-treatment variant (the two 12-pair variants of `Offset`, `Single caller
  irregular` and `Both irregular`),
- source recording or source pair of the exemplar,
- starting sex or starting note type of the playback,
- trial date,
- site or territory.

Because `sex` appears alongside two rows per pair and 144 empty cells in
`duet/pair`, it names the responding individual's sex (`female` or `male`), not
which sex started the playback.

## Go or no-go

| Condition in the plan | Found | Holds |
| --- | --- | --- |
| 1. One trial sheet with identifiable header | 1 sheet (`DatasetS1`), valid header | yes |
| 2. 144 data rows | 288 data rows | no |
| 3. Six balanced treatments (24 rows each) | 6 raw labels of 48 rows each | no |
| 4. Split-treatment variants | No variant column (`not_identifiable`) | yes |
| 5. Unit key (144 unique non-running IDs) | 144 distinct IDs, all repeated (`repeated_unit_keys`) | no |
| 6. Source recordings | No source column (`not_checkable`) | yes |
| 7. Consistency with the Methods | Fails on conditions 2, 3 and 5; no date or stimulus-start columns | no |

**No-go.** The frozen rule stops here.

`source_sharing.independent_groups` is 288 in [reference.json](reference.json)
because the script counts every row as its own group when there is no source
column. It is not a count of independent units, which is at most the 144 pairs.

## Checks after the verdict

Added on 2026-12-30 after the frozen verdict was recorded. The script
[post_hoc.py](post_hoc.py) verifies the workbook against
[columns.json](columns.json) and reads design columns only through the frozen
`inventory._read_design_rows` reader, discarding outcome values without storing
or printing them. Its output is [post_hoc.json](post_hoc.json). This section is
descriptive only; the frozen verdict stays **no-go**.

Pair-level structure of the 288 rows:

- **Distinct `pair` values:** 144, with 0 empty `pair` cells.
- **Rows per pair:** every one of the 144 pairs has exactly 2 rows (`min = 2`,
  `max = 2`).
- **Sex per pair:** every one of the 144 pairs has one `female` row and one
  `male` row (`{female, male}` for all 144 pairs; 0 empty `sex` cells).
- **Treatment within pair:** `treatment` is constant within all 144 pairs (0
  pairs with inconsistent treatment).
- **Pair identifiers and row order:** `pair` holds exactly the integers `1` to
  `144`. They run in row order as two repeated `1..144` blocks, once for each
  sex (`repeated_1_to_N_blocks`: `1..144` in order within `male` and `1..144` in
  order within `female`; not adjacent pairs `1, 1, 2, 2, ...`).
- **Pairs per raw treatment and rows by sex:**

| Raw label in `DatasetS1` | Pairs | Female rows | Male rows |
| --- | ---: | ---: | ---: |
| `Both irregular` | 24 | 24 | 24 |
| `Control` | 24 | 24 | 24 |
| `Fully irregular` | 24 | 24 | 24 |
| `Offset` | 24 | 24 | 24 |
| `Single caller irregular` | 24 | 24 | 24 |
| `Slow tempo` | 24 | 24 | 24 |

What conditions 3 to 7 of [PLAN.md](PLAN.md) would show if the pair were the
unit (descriptive only, not a verdict):

- **Condition 3 (treatments).** Six raw labels of 24 pairs each, constant within
  pair, matching the six treatments of the Methods.
- **Condition 4 (split-treatment variants).** `not_identifiable` (no variant
  column; does not fail condition 4 under the plan).
- **Condition 5 (unit key).** Still fails (`running_number_only`). Even after
  collapsing the two sex rows per pair, `pair` is just the integers `1..144`
  running in row order (`repeated_1_to_N_blocks`). Under the frozen plan, a bare
  running number is indistinguishable from row order and cannot verify from the
  file that no pair repeated.
- **Condition 6 (source recordings).** `not_checkable` (no source column; unique
  exemplars rest on the Methods).
- **Condition 7 (Methods consistency).** Fails on condition 5
  (`running_number_only`). No `starting_sex`, `starting_note` or `date` column
  is present to check against the Methods.

Recount with a different reader, by the reviewer on 2026-12-30: a spreadsheet
library asked only for the three design columns gave the same 288 rows, 144
pairs, two rows and both sexes per pair, a constant treatment within each pair,
24 pairs per label and the two `1..144` blocks. The frozen pass and the post hoc
script were also rerun under a second Python version and gave byte-identical
output. Pass 2, the post hoc script and this report were written by an agent
(agy, Gemini) in a sandbox without network. Its tool log shows the workbook
read only through the two scripts.

## Deviations from the plan

None in the frozen run. `inventory.py`, `columns.json` and the existing text of
`PLAN.md` were not edited after their respective commits (`7319b13` and
`dbc5f68`).

The post hoc script ([post_hoc.py](post_hoc.py)) and its output
([post_hoc.json](post_hoc.json)) are an addition after the verdict, labelled as
post hoc and kept separate from the frozen audit.

A review of the pull request on 2026-12-30 led to corrections in this report and
to two more test cases, an unbalanced starting note and a blank source ID. The
scripts, `columns.json` and both JSON outputs did not change.

## Limits

- **Published outcomes.** The Abstract gives the direction of the published
  effect, the Methods give a `QIC_u` comparison for the sex-by-treatment
  interaction, and the outcomes sit in the public workbook.
- **Running pair numbers.** `pair` is `1..144` in row order within each sex
  block. That each number is a distinct pair tested once rests on the Methods,
  not on the table.
- **Unverified source independence.** No column names the source recording or
  source pair of the 144 exemplars, so unique exemplars rest on the Methods.
- **Unrecoverable variants and design covariates.** Variants within the three
  split treatments, playback starting sex, playback starting note, date, site
  and territory are absent from the workbook. Spatial or temporal clustering
  across pairs cannot be checked from this file.
- **Unread supplementary PDF.** `41598_2023_43508_MOESM2_ESM.pdf` was not
  downloaded or read.

## What this means for H04

- No held-out test on S17 is planned under this audit.
- Any test taking the pair as the unit would require a new reviewed plan and the
  maintainer's explicit decision to accept running pair numbers (`1..144`) and
  absent source IDs on the Methods prose alone.
- Because the outcomes are published, any such test on S17 would be `held-out`
  and `non-independent` in the [register](../../tools/recording-register.md),
  never a confirmation.
- S17 varies duet timing patterns across six treatments with only one delay
  length (59 ms) from one speaker. It has no graded delay or distance series, so
  it cannot separate a combined percept from two independent requirements above
  a floor and cannot settle the open [H04](../../theories/current/h04.md)
  question whatever the layout.
