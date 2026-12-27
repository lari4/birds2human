# A04 · Sound-set key in S06

Can every row of the public S06 tables be assigned to one of the 16 call
sets, so that a test of [H04](../../theories/current/h04.md) can hold out
whole sets? Under the rule frozen in [PLAN.md](PLAN.md), yes. The column
`caller_ID` names 16 sets. Each has four rows, one per treatment. By the
article's own table no bird supplies calls to two sets. The verdict is
**go**: a leave-one-set-out test can be planned.

This is a count over design columns of real trials. No outcome was read,
summarized or compared, and no model was fitted. It makes no claim about
birds.

Report dated 2026-12-25. Plan frozen in
[`30fe0c4`](https://github.com/lari4/birds2human/blob/30fe0c42ac5e221da7d56a481f3d71365be81f7e/experiments/h04_set_key/PLAN.md).
The commit is stamped 16:27:47 UTC and the first file of the record was
requested at 16:27:52 UTC. Both times come from one machine and the commit
was local, so the order is the committer's word and has no outside witness.

## Run it

Place the four files below in one directory outside Git. Nothing here
downloads them.

```sh
python3 -I experiments/h04_set_key/inventory.py PATH_TO_S06_FILES
python3 -I experiments/h04_set_key/inventory.py PATH_TO_S06_FILES | diff - experiments/h04_set_key/reference.json
python3 -m unittest discover -s tests -p test_set_key.py -v
```

The first command prints [reference.json](reference.json). The second is
silent when a fresh run matches it. `-I` keeps Python from importing
anything that sits beside the data. The script stops on any file whose
size, MD5 or SHA-256 differs from the pinned values. Git ignores the four
files by name.

## Source and terms

S06, Toshitaka Suzuki and Yui Matsumoto, "Data and codes: Experimental
evidence for core-Merge in the vocal communication system of a wild
passerine", [Figshare record 18007046](https://doi.org/10.6084/m9.figshare.18007046.v1),
version 1, published 2022-09-04. The API lists no other version. The record
and its files opened without sign-in. Each download matched the size and
MD5 that Figshare lists.

| File | Bytes | MD5 from Figshare | SHA-256 |
| --- | ---: | --- | --- |
| `merge_binary.txt` | 2,058 | `0836e50688ef120cbfda07b3bfd1c839` | `102565780d1d48ed9c7e2060f7c0c9bc118e05312c312b0009002cb953896979` |
| `merge_proportion.txt` | 2,058 | `9166f5fe7f7f2b07ec9f86bd2ba8abe0` | `bafc9d74b5e636e86b1eb4c3e8c56eb52ca6d5e53eae4850a9df7aeeb10235c2` |
| `merge_binary.R` | 1,382 | `8f68296f905ec2edf11d1751f92d4869` | `ca570e68a9c4e4bc7a91598fbfa0b7700f3d0bbaf504d9e29a11509af68fdebe` |
| `merge_proportion.R` | 1,566 | `faa26e9876bf1dee7839ed7108b80885` | `24447591963ad717dec76273b584c389a331148593a13ba240764b4b12c7799a` |

**Reuse terms: unstated.** The API returns `"license": {"value": null,
"name": null, "url": null}`. The record description reads "Data and R
code" and says nothing about reuse. The
[article](https://doi.org/10.1038/s41467-022-33360-3) is CC BY 4.0 and its
data statement points to this record. Nothing found says that the
article's licence extends to the Figshare files. Until the authors or
Figshare state terms, treat the files as readable and not as
redistributable. Git holds file names, sizes, checksums, column names and
counts. It holds no row and no copied line of the R scripts. This report
quotes the terms of their formulas on which the audit rests.

The article was read as the full-text XML of PMC9509327 from the Europe PMC
REST service: the set-up section, Methods, figure captions and availability
statements. Supplementary Table 3 was read from the Supplementary
Information PDF, `41467_2022_33360_MOESM1_ESM.pdf`, 281,126 bytes, SHA-256
`af469c64bdaaae803efa763b70af75c57183b38e567dfb0ade2055e3eab69e4b`.

## Columns

Both tables are tab-separated with one header line, 64 data rows and the
same eight columns. No cell is empty in either.

| Column | Kind | Distinct | Content | Basis |
| --- | --- | ---: | --- | --- |
| `date` | design | 13 | Trial date, 2020-10-27 to 2020-12-04 | Name and values |
| `caller_ID` | design, the key | 16 | Call set, labelled 1 to 16 | Random term `(1\|caller_ID)` in both scripts. The Methods name the call set as a random term. |
| `trt` | design | 4 | `1A-R`, `2A-R`, `1R-A`, `2R-A` | Abbreviations defined under the supplementary tables |
| `2m` | outcome | not read | Approach within 2 m of the shrike model | Response `X2m` in both scripts, and the Methods |
| `wing` | outcome | not read | Wing flicking | Response `wing` in both scripts, and the Methods |
| `flock_size` | observed covariate | not read | Tits within 15 m during playback | Fixed term in both scripts, and the Methods |
| `shrike` | design | 2 | Specimen, `A` or `B` | Random term `(1\|shrike)`, and the Methods |
| `call_source` | design | 2 | `solo` or `mix`: both calls from one bird, or from two | Fixed term in both scripts, and the Methods |

The digit and letter in `trt` give the number of speakers and the order of
alert (A) and recruitment (R) calls. `X2m` is how R's `read.table` renames
a column that starts with a digit.

There is no row, trial, flock or site identifier and no coordinate. A row
is a flock only by the Methods: 64 flocks, one trial each.

## What each table holds

The tables are not split by outcome. Each holds both outcomes, approach and
wing flicking. They differ in coding, judged from the scripts and the file
names, without reading a value:

- `merge_binary.txt`. `merge_binary.R` fits `X2m` and `wing` as bare
  binomial responses, so each should be 0 or 1 per flock: did at least one
  tit approach, did at least one flick its wings. This is the outcome H04
  names.
- `merge_proportion.txt`. `merge_proportion.R` fits
  `cbind(X2m, flock_size - X2m)` and the same for `wing`, so each should be
  the number of birds in the flock that did it.

Each script fits eight `glmer` models with treatment, flock size and call
source as fixed terms and call set and specimen as random terms, then
compares models and treatments. That matches the Methods. The scripts were
read as text and were not run.

The design columns of the two tables are identical row by row.

## Set by treatment

| Set | `call_source` | `shrike` | `1A-R` | `2A-R` | `1R-A` | `2R-A` | Dates |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: |
| 1 | solo | A | 1 | 1 | 1 | 1 | 2 |
| 2 | mix | B | 1 | 1 | 1 | 1 | 1 |
| 3 | solo | B | 1 | 1 | 1 | 1 | 2 |
| 4 | mix | A | 1 | 1 | 1 | 1 | 2 |
| 5 | solo | A | 1 | 1 | 1 | 1 | 1 |
| 6 | mix | B | 1 | 1 | 1 | 1 | 2 |
| 7 | solo | B | 1 | 1 | 1 | 1 | 1 |
| 8 | mix | A | 1 | 1 | 1 | 1 | 3 |
| 9 | solo | A | 1 | 1 | 1 | 1 | 1 |
| 10 | mix | B | 1 | 1 | 1 | 1 | 2 |
| 11 | solo | B | 1 | 1 | 1 | 1 | 1 |
| 12 | mix | A | 1 | 1 | 1 | 1 | 1 |
| 13 | solo | A | 1 | 1 | 1 | 1 | 1 |
| 14 | mix | B | 1 | 1 | 1 | 1 | 1 |
| 15 | solo | B | 1 | 1 | 1 | 1 | 2 |
| 16 | mix | A | 1 | 1 | 1 | 1 | 2 |

64 rows, 16 sets, 4 rows per set, 16 rows per treatment. No cell is
missing and none is repeated. `solo` and `mix` have 8 sets and 32 rows
each. So have specimens `A` and `B`, and each specimen serves four `solo`
and four `mix` sets. Both columns are constant within a set. The same
table holds for `merge_proportion.txt`.

## Shared callers

From the article, not from the tables. The Methods say the 16 call sets
were built from the same bird for eight sets, with 8 source individuals,
and from two birds for the other eight, with 16 source individuals.
Supplementary Table 3 lists the birds per block: blocks 1 to 16, alert
calls from birds 1 to 16 in turn, recruitment calls from the same bird in
odd blocks and from birds 17 to 24 in even blocks. That is 24 birds, each
in exactly one block. **No two sets share a source caller**, so no sets
need to be held out together.

In the tables `call_source` is `solo` for every odd `caller_ID` and `mix`
for every even one, the pattern of Supplementary Table 3. The record does
not say that `caller_ID` is the block number. The match on all 16 labels
supports it. The verdict leans on this reading in one direction: for labels
1 to 16 the script takes a mismatch as a contradiction with the article's
table and returns no-go under condition 6. Labels that are not 1 to 16
cannot be compared and would not fail it.

The project note that half the sets use both calls from one bird holds: 8
of 16.

## Go or no-go

| Condition in the plan | Found | Holds |
| --- | --- | --- |
| 1. A column identifies the call set, by name or by its role in a script | `caller_ID`, the grouping term in all 16 models | yes |
| 2. 64 rows, every row keyed, 16 distinct values | 64, 0 without a key, 16 | yes |
| 3. Four treatments with documented order and speaker count | Four labels, defined in the supplement | yes |
| 4. Every set has each treatment exactly once | 0 cells missing, 0 repeated | yes |
| 5. Source count constant within a set, eight and eight | Constant, 8 `solo` and 8 `mix` | yes |
| 6. Sets that share a caller can be identified | None share one, and the files agree with the article's table | yes |
| 7. The two tables assign the same set and treatment to every row | Identical row by row | yes |

**Go.** The key is read from a column. Nothing was guessed from row order,
position or outcomes.

A go says only that a blocked test can be planned. Whatever comes next,
these stay excluded: a random split of the 64 rows, sets guessed from
consecutive rows, and sets inferred from outcomes or flock size.

## Limits

- **The outcomes are published.** The article gives the effect by
  treatment and the record gives every row. A test on these flocks is
  `held-out` and `non-independent` in the
  [register](../../tools/recording-register.md), never a confirmation. The
  supplement's contrast tables and its bar chart of trials per treatment
  were seen before this audit, as the plan records.
- **Sixteen groups.** Leaving one set out scores four flocks at a time.
  Uncertainty has to be resampled over sets.
- **Days are shared.** 8 sets ran on one date, 7 on two and 1 on three. 7
  of the 13 dates carry trials of more than one set. Holding out a set does
  not hold out its days, weather or observers' state.
- **Specimen sits at set level.** Each set was tested with one specimen and
  each specimen serves eight sets. A held-out set never has a new specimen.
- **Sites are absent.** No column gives a site, so the 400 m spacing of the
  Methods and the independence of flocks rest on the authors' statement.
  Most birds were not ringed.
- **Callers may be known to listeners.** Calls were recorded in the same
  population. "Unfamiliar voices" in H04 means voices the model has not
  seen. Nothing shows that the flocks had not heard these birds.
- **Bird numbers are the authors' labels.** Source recordings are not
  public. That 24 labels are 24 birds cannot be checked from here.
- **Outcome coding is inferred.** No outcome value was read, so 0 or 1 in
  the binary table is a reading of the script and has not been confirmed.
- **One date differs.** The Methods give 26 October to 4 December 2020. The
  first date in the tables is 27 October. Repeated trials that were dropped
  may explain it. Not resolved.
- **The key's name.** `caller_ID` suggests one caller. In `mix` sets it
  stands for two birds.

## Deviations from the plan

- `date` is not in the plan's list of design columns. It falls under "what
  remains" and was counted as design: distinct dates, rows per date, dates
  per set and dates with several sets.
- The plan fixed no output for dates or for specimen by call source. Both
  were added as counts over design columns.
- The counts were first made in a one-off script and then by
  `inventory.py`. The numbers above come from `reference.json`. These do
  not: the record's version, publication date, description and licence
  fields, which come from the API response, and the comparison of the
  article's dates with the table.
- The supplementary-files service of Europe PMC returns one archive with
  every supplementary file. The archive therefore brought the article's
  Source Data workbook, which the plan excludes. It was not extracted or
  opened, and the archive was deleted. A direct file address on the Europe
  PMC website answered with a browser check and was not pursued.
- The plan was committed locally and not pushed before the download. See
  the note on times above.

## Corrections after review

Dated 2026-12-27. The verdict and every count are unchanged on the pinned
files.

- This report said that the verdict does not depend on the match between
  `caller_ID` and block number. It does, as described under "Shared callers".
- The log gave "no set shares a source bird" as a finding of this audit. It
  is the article's statement. The constant `linked_sets_per_article` is gone
  from the script and from `reference.json` for the same reason.
- Condition 7 was tested only on set-by-treatment counts, which agree even
  when two sets trade labels in one table. The script now matches trials on
  date, specimen and call source and returns no-go if a matched trial has
  another set or treatment. Rows without a match still fall back to the
  counts, as the plan allows. Two rows alike in all three columns cannot be
  told apart.
- A model or `read.table` call that the script cannot parse now stops the
  run. Both R scripts have eight `glmer` calls and all were read.
- The report said that Git holds no line of the R scripts. The invented
  script in the first version of the tests repeated the line that reads the
  table and matched two model calls apart from the variable they are
  assigned to. It has been rewritten. The first version remains in the
  history of the branch.

## Next step

Freeze a plan for the H04 test before reading any outcome column. That
includes reproducing the authors' result, which reads the outcomes and so
comes after the freeze. The test: predict
approach in `merge_binary.txt`, leave one `caller_ID` out at a time,
compare separate effects of order and speaker count with their interaction
and resample over the 16 sets. The plan has to say how shared days are
handled and what a `non-independent` result can and cannot support.
