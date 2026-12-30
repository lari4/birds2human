# A08 · Does S17 hold a recoverable unit key?

Written on 2026-12-30 before the S17 workbook was downloaded or opened.
This plan stays as committed. Later changes go under "After the audit".

- **Status and date.** Data audit, 2026-12-30. Nothing is scored, fitted or
  compared, and no outcome value is displayed, counted by treatment or
  summarized. Viewed so far, all public and without sign-in:
  - The article's Abstract, Materials and Methods, data availability
    statement and supplementary file listing from the PubMed Central XML of
    Ręk and Magrath (2023), *Scientific Reports*,
    [10.1038/s41598-023-43508-w](https://doi.org/10.1038/s41598-023-43508-w)
    (PMC10543378).
  - The Europe PMC supplementary file listing for byte sizes
    (`41598_2023_43508_MOESM1_ESM.xlsx`, 16,919 bytes, "Supplementary
    Information 1"; `41598_2023_43508_MOESM2_ESM.pdf`, 130,143 bytes,
    "Supplementary Table 1") and Crossref licence metadata for the article
    (`https://creativecommons.org/licenses/by/4.0`), as recorded in
    [docs/SOURCE_SEARCH_2026-12.md](../../docs/SOURCE_SEARCH_2026-12.md).

  Outcomes viewed before this plan: the Abstract states the direction of
  the published result — any deviation from perfect regularity of partners'
  notes reduced duet efficacy, and spatial-separation effects (slower tempo
  and offset of notes) reduced efficacy less than intrinsic-quality effects
  (irregularity). The Statistical Analysis paragraph of the Methods also
  states that the sex-by-treatment interaction on song initiations was
  nonsignificant and dropped (`QIC_u` 314.62 vs. 333.33). Results,
  Discussion, figures, tables, the supplementary PDF and the supplementary
  workbook have not been opened. No cell of the workbook has been read.
- **Closest result.** [Ręk and Magrath (2023)](https://doi.org/10.1038/s41598-023-43508-w)
  (S17) is the study itself. Its Methods describe acoustic playback of
  constructed Australian magpie-lark (*Grallina cyanoleuca*) duets from a
  single speaker to 144 mated pairs, with six timing treatments of 24 pairs
  each, three of which have two variants of 12 pairs each. Each pair
  received one playback built as a unique eight-note exemplar from
  recordings of 144 local pairs more than 2 km away. Earlier
  [H04](../../theories/current/h04.md) runs in this repository (A04 and
  B04) used S06 (Suzuki and Matsumoto 2022, Japanese tits); S14 and S18 are
  H04 background. No earlier run opened S17, and S17 shares no animals,
  recordings or sites with S06, S14 or S18.
- **Claim and rival.** No claim about birds. The question is whether
  Dataset S1 (`41598_2023_43508_MOESM1_ESM.xlsx`) holds a per-trial table
  from which a later H04 test could be planned with whole independent units
  held out. The rival is a key that only looks like one: row order, a
  running trial or row number, or groups inferred from outcomes. A split
  built on row order or a bare running number cannot verify that pairs did
  not repeat or that exemplars are unshared.
- **Data.** S17, electronic supplementary material Dataset S1 of Ręk and
  Magrath (2023), DOI `10.1038/s41598-023-43508-w`.

  | File | Bytes (Europe PMC listing) | Published checksum |
  | --- | ---: | --- |
  | `41598_2023_43508_MOESM1_ESM.xlsx` | 16,919 | none |

  Reuse terms: the article is published under CC BY 4.0
  (`https://creativecommons.org/licenses/by/4.0`). The licence of the
  supplementary file itself is taken from the article page and must be
  re-checked by the maintainer at download. The workbook stays out of Git
  under every verdict. Only file names, byte sizes, SHA-256 checksums,
  sheet names, column names and counts over design columns enter the
  repository.

  Access: download `41598_2023_43508_MOESM1_ESM.xlsx` without sign-in into
  an empty directory outside Git. Record its byte size and SHA-256. If any
  step asks for a login, key, address or bot check, stop and report it. The
  supplementary PDF (`41598_2023_43508_MOESM2_ESM.pdf`) is not downloaded
  or opened.

  Untrusted file handling: Python reads the workbook with `-I` using
  standard-library `zipfile` and `xml.etree.ElementTree` only. The script
  refuses anything that is not a plain `.xlsx` zip, refuses encrypted
  members, unsafe paths, macro containers, members or total uncompressed
  sizes above fixed caps (10 MiB per file or member, 25 MiB total
  uncompressed, 500 members, 50,000 rows, 1,000 columns), and refuses any
  XML containing a `DOCTYPE` or `ENTITY` declaration. It reads the archive
  in memory, never extracts to disk, never evaluates formulas and never
  follows external links.

  Reading order and frozen column rule. The audit runs in two passes of one
  script (`experiments/h04_duet_key/inventory.py`) with no script edits
  between passes:

  1. **Headers pass (`headers`).** For each sheet, print its name, non-empty
     row and active column counts, and per-column counts of numeric, text,
     boolean, error and empty cells across all non-empty rows. A cell counts
     as numeric if Excel stores it as a number or if its trimmed text parses
     as a finite number. Print the first non-empty row as the header only if
     every non-empty cell in it is text that does not parse as a finite
     number, every active column has a non-empty header cell, and no header
     name repeats; otherwise print no cell from that row and flag
     `"header not identifiable"`. A sheet with zero numeric cells (and at
     least one non-empty row) is documentation and may be printed in full up
     to a fixed cap (200 rows, 20,000 characters). No other cell text is
     printed. Print file byte size and SHA-256.
  2. **Column classification (`columns.json`, committed before pass 2).**
     From the `headers` output and the article alone, before reading any
     value of the trial sheet, write `experiments/h04_duet_key/columns.json`
     pinning the file byte size and SHA-256, naming `trial_sheet`, sorting
     every column of `trial_sheet` into one of three kinds, and naming the
     design-column roles:
     - *Outcome.* Any column that names songs, duets, solos, initiations,
       responses, counts or latencies of the tested birds, or anything the
       Methods use as a response.
     - *Observed covariate.* Anything measured during the trial that is not
       set by the experimenter (for example distance to the speaker, group
       size, weather, wind, temperature, or time of day if recorded as
       observed).
     - *Design.* Identifiers of trial, pair, territory or site, date and
       order, treatment, treatment variant, and properties of the stimulus
       (which sex or note type starts, source recording or source pair of
       the exemplar, playback duration or note count).
     - *Unclear.* Any column that fits no class clearly is treated as an
       outcome.
  3. **Audit pass (`audit`).** Refuse to run if file byte size or SHA-256
     differ from `columns.json`, if `trial_sheet` is missing, if any column
     of `trial_sheet` is left unclassified, if `columns.json` names a column
     the sheet lacks, or if any role names a non-design column. Load values
     only for design columns. For outcome and observed covariate columns,
     count empty cells (blank, whitespace-only, `"NA"` or `#N/A`) in the
     whole sheet and discard every value immediately. Never print, tabulate
     by treatment, count distinct values of or summarize an outcome or
     observed covariate column.

  Format of `columns.json` (see `columns.example.json` for an example with
  invented names):
  - `file`: `{"name": str, "bytes": int, "sha256": str}`.
  - `trial_sheet`: exact sheet name of the per-trial table.
  - `columns`: object mapping every header name of `trial_sheet` to
    `"design"`, `"observed covariate"` or `"outcome"`.
  - `roles`: object with keys `unit_key`, `treatment`, `variant`,
    `starting_sex`, `starting_note`, `date`, `site`, `territory` (each a
    design column name or `null`) and `source_ids` (list of zero or more
    design column names). `variant` may equal `treatment` when treatment and
    variant are combined in one nine-level column.
  - `treatment_map`: optional object (or `null` if raw cell labels were not
    visible in `headers`) mapping raw cell values of `roles.treatment` to
    the six canonical treatments: `regular_normal`, `regular_slow`,
    `regular_offset`, `single_irregular`, `both_irregular`,
    `fully_irregular`.
  - `variant_map`: optional object (or `null`) mapping each of the three
    split canonical treatments (`regular_offset`, `single_irregular`,
    `both_irregular`) to a two-entry `{raw_label: canonical_variant}` map.
- **Prediction clock.** None. Nothing is predicted here. For the record,
  from the Methods: playbacks ran in October and November 2019 between 0630
  and 1115 h on days without rain or strong wind, when both partners were
  together within 25 m of the speaker and had not sung or interacted with
  neighbours during the preceding minute. Responses (male song initiations,
  female song initiations and pair duets) were counted in the 1 min period
  starting from playback onset.
- **Split.** None is made here. From the Methods: 144 mated pairs, six
  treatments of 24 pairs, one playback per pair, a unique exemplar per pair
  built from recordings of 144 local pairs more than 2 km away, and three
  split treatments (`regular_offset`, `single_irregular`, `both_irregular`)
  with two variants of 12 pairs each. With one playback per pair, the pair,
  the trial and the exemplar are one unit, so holding out whole units means
  holding out pairs unless the file shows source recordings shared between
  playbacks or pairs tested more than once. Neighbouring territories and
  shared test days are possible links across pairs; the audit records any
  site, territory or date column so a later plan can account for them.
- **Analysis.** Counts over design columns only, printed as JSON:
  1. Workbook inventory (size, SHA-256, sheet names, candidate trial sheets,
     documentation sheets).
  2. Column list of `trial_sheet` with kind, empty count and (for design
     columns only) distinct count.
  3. Design counts: data rows, distinct values per design column, rows per
     treatment and per treatment-by-variant, starting sex and starting note
     counts per treatment, unit-key completeness, repeats and running-number
     check, source-recording sharing and connected-component held-out
     groups, and counts for any date, site, territory or other design
     column.
  4. Go/no-go verdict with the status of every numbered condition.

  No seed. No effect is estimated.
- **Failure.** The go/no-go rule, fixed before any data. **Go** (or
  **go with grouped holdout** under condition 6) only if all seven
  conditions hold:
  1. **One trial sheet with an identifiable header.** Exactly one sheet in
     the workbook is a candidate per-trial table (contains at least one
     numeric cell), it matches `trial_sheet` in `columns.json`, and its
     first non-empty row passes the headers rule.
  2. **144 data rows.** The trial sheet has exactly 144 non-empty data rows
     after the header. The Methods report 144 pairs, one playback each, and
     no excluded trials. Any other count fails this condition and returns
     **no-go**; if a documentation sheet or the article explains the
     difference (for example two rows per pair for male and female
     initiations, or a documented exclusion), record the explanation and
     write a separate plan before proceeding.
  3. **Six balanced treatments.** A treatment column, recognized by name,
     with no empty cells and six distinct values mapped by the file or the
     article to the six treatments of the Methods (`regular_normal`,
     `regular_slow`, `regular_offset`, `single_irregular`, `both_irregular`,
     `fully_irregular`), 24 rows each — or, if treatment and variant are
     combined in one column matching Figure 3(a–i), nine documented values
     collapsing to those six treatments (24 rows for each unsplit treatment
     and 12 rows for each of the two variants of the three split
     treatments). When `treatment_map` is `null` in `columns.json` because
     raw codes were unseen at commit 2, the script checks the exact 6×24
     (or 3×24 + 6×12) counts and prints the raw labels so the audit report
     verifies that the file or article maps them to the six treatments;
     opaque undocumented labels fail this condition.
  4. **Split-treatment variants.** If a variant column (or combined
     nine-level treatment column) is present, it must have no empty cells in
     the three split treatments, split each of those three treatments into
     exactly two variants of 12 and 12 (matching `variant_map` if given),
     and assign at most one variant value to each unsplit treatment; any
     other pattern fails this condition. If no variant column exists in the
     file, variants are recorded as `not_identifiable` and **this does not
     fail the rule**: the unit of independence is the pair and the six
     treatments remain intact, so a held-out-pairs test across the six
     treatments can still be planned without stratifying or contrasting by
     variant.
  5. **Unit key.** A design column naming a pair, territory or trial
     identifier with 144 non-empty, distinct values (no pair appears twice)
     that are not merely a running row number (consecutive integers
     `k, k+1, ..., k+n-1` or descending `k, k-1, ..., k-n+1` in row order,
     with or without a constant prefix or suffix). **Frozen decision:** if
     no unit-key column exists, or if the only identifier is a running row
     number in row order, this condition **fails** (`no-go`). Although the
     Methods state that each pair was tested once, a running row number is
     indistinguishable from row order and cannot verify from the file that
     no pair was repeated. Proceeding on the Methods prose alone requires a
     separate decision and plan, not a go from this audit.
  6. **Source recordings.** If one or more design columns name the source
     recording or source pair of the exemplar, every row must have a
     non-empty value. Rows sharing any source value within a source column
     are merged by transitive closure into connected-component held-out
     groups that must be held out together. If no source is shared, every
     pair is its own held-out group (144 groups) and the condition passes
     as `unique_sources`. If any source is shared, the audit does not
     return a silent `go`: it outputs every multi-row held-out group, the
     shared source values and the reduced count of independent groups, flags
     the discrepancy with the Methods' unique-exemplar statement, and
     returns `go_with_grouped_holdout` only if at least 12 independent
     groups remain and every treatment spans at least two distinct held-out
     groups (otherwise `no-go`). If no source column exists, the authors'
     statement stands and is recorded as `not_checkable`; this condition
     passes with source independence noted as unverified.
  7. **Consistency with the Methods.** Nothing in the design columns
     contradicts the Methods: conditions 2 to 5 hold; if a starting-sex
     column exists, it has no empty cells and splits 12 and 12 within each
     of the six treatments; if a starting-note column exists, it has no
     empty cells and splits 12 and 12 within each of the six treatments; if
     a date column exists, every parseable date falls in October or November
     2019 (shared dates and sites are recorded as clustering links, not
     contradictions). Source sharing is governed by condition 6.

  Anything else is **no-go**. Then stop, record which condition failed and
  do not plan a held-out test on S17 under this audit. Never allowed under
  any verdict: a split by row order, groups inferred from outcomes or
  observed covariates, and reading an outcome to decide a condition.

  What a go would and would not license. A go (or `go_with_grouped_holdout`)
  says only that a held-out-pairs (or held-out-groups) test can be planned,
  in its own frozen plan before reading any outcome. The outcomes are
  published by treatment in the article and the Abstract direction is known,
  so any test on S17 is `held-out` and `non-independent` in the register,
  never a confirmation.

  Limits for open H04. The [research agenda](../../docs/RESEARCH_AGENDA.md)
  notes that separating a combined percept from two independent requirements
  above a floor needs a graded factor, such as several speaker distances or
  several inter-call delays. S17 uses a single speaker, another species
  (Australian magpie-lark rather than Japanese tit), duet timing patterns
  rather than ABC–D call sequences, and only one delay length (59 ms), not
  a series of delays. With six treatments, a later plan on S17 could test
  out-of-sample transfer across held-out pairs (or source-linked groups) —
  for example whether distinguishing spatial-offset treatments from
  irregularity treatments improves prediction of pair duets or song
  initiations beyond a baseline — and could check sensitivity to holding out
  individual pairs, days or sites. It could not test a graded delay or
  distance curve, two-speaker spatial separation, syntax, or independent
  confirmation.

  Checks on the audit itself (`tests/test_duet_key.py`): invented workbooks
  built in memory verify that a clean 144-row design returns `go`; that a
  missing treatment level, unbalanced treatments, a repeated pair, a
  running-number-only key, 143 rows, a numeric first row (header not
  identifiable) and two candidate trial sheets each return `no-go` with the
  declared condition status; that a shared source ID produces held-out
  groups and `go_with_grouped_holdout` (or `no-go` when collapsing a
  treatment) rather than a silent `go`; that a `DOCTYPE` declaration, a
  size or SHA-256 mismatch, and an unclassified or unknown column each stop
  the run with an error; and that a distinctive sentinel planted in every
  outcome and observed covariate cell appears nowhere in the output of
  either pass.
- **Register.** Nothing is sealed. The outcomes are published by treatment
  in the article and reside in the supplementary workbook. When the audit
  enters `LOG.md`, it registers the units whose design columns were read as
  `development`, with a note that only design columns were read: the 144
  pairs (or the source-linked groups) if recovered, otherwise the table as
  one unit of 144 pairs.
- **Reproduction.** With `41598_2023_43508_MOESM1_ESM.xlsx` in an empty
  directory outside Git,

  ```sh
  python3 -I experiments/h04_duet_key/inventory.py headers PATH_TO_S17_WORKBOOK
  python3 -I experiments/h04_duet_key/inventory.py audit PATH_TO_S17_WORKBOOK --columns experiments/h04_duet_key/columns.json
  python3 -m unittest discover -s tests -p test_duet_key.py -v
  ```

  The first command prints the sheet inventory and header check as JSON.
  The second prints the file checksum, inventory, column list, design
  counts and verdict as JSON. The frozen revision of this plan will be
  cited in the eventual README report.

## After the audit

2026-12-30 · Before pass 2. The frozen plan and script are `7319b13`, committed and pushed at 10:11 UTC. The workbook was downloaded at 10:12 UTC from the link on the article page, without sign-in: 16,919 bytes, SHA-256 `5fa2b0d6edf00bcf722523b9346757669e4f7217c81b283ccb29013865cd07d0`. The article page states CC BY 4.0 for the article and for material included in it "unless indicated otherwise in a credit line"; the supplementary file carries no separate licence line.

The headers pass printed one sheet, `DatasetS1`, with 289 non-empty rows and five columns: `treatment` (text), `pair` (numeric), `sex` (text), `duet/pair` (numeric, 144 of 288 data cells empty) and `song/individual` (numeric). No documentation sheet. No value of any data row was printed or read.

Columns sorted from these names and the Methods, in [columns.json](columns.json):

- `treatment`, `pair`: design, with the roles treatment and unit key.
- `sex`: design, with no role. The sheet has two rows per pair and the Methods analyse song initiations of paired males and females, so the column most likely names the responding bird. It is not given the role of the sex that starts the playback, because a 12 and 12 check on it would test something else.
- `duet/pair`, `song/individual`: outcome.

There is no column for a variant, a source recording, a starting sex or note, a date, a site or a territory. `treatment_map` is null because no treatment label has been seen.

What follows from the layout alone: 288 data rows is not 144, so condition 2 of the frozen rule fails and the verdict of pass 2 will be no-go whatever the design columns hold. The plan named this case in advance ("two rows per pair for male and female initiations") and says to record it and write a separate plan before going further. Pass 2 is still run, for the design counts. The rule is not changed.

2026-12-30 · Verdict: **no-go** under the frozen rule (conditions 2, 3, 5 and 7 failed on 288 data rows, two per pair; post hoc pair-level check also shows `pair` is a running number `1..144` in row order, failing condition 5). See [README.md](README.md).
