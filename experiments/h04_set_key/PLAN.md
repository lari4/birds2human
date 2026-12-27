# A04 · Does S06 hold a recoverable sound-set key?

Written on 2026-12-25 before any file of the S06 record was downloaded or
opened. This plan stays as committed. Later changes go under "After the
audit".

- **Status and date.** Data audit, 2026-12-25. Nothing is scored, fitted or
  compared. Viewed so far, all public and without sign-in:
  - The Figshare API description of record 18007046: version, file names,
    sizes, MD5 values and licence fields.
  - The article's set-up section, Methods, figure captions and availability
    statements, from the full-text XML that Europe PMC serves.
  - The article's Supplementary Information PDF, for Supplementary Table 3
    on how the playback blocks were prepared.

  The article and its supplement publish the outcome by treatment: test
  statistics, pairwise contrasts and the percentage of trials with an
  approach or a wing flick per treatment. Those summaries have been seen and
  the direction of the published effect is known. No row of either table and
  no line of either R script has been opened.
- **Closest result.** [Suzuki and Matsumoto (2022)](https://doi.org/10.1038/s41467-022-33360-3)
  is the study itself. Its Methods describe 16 call sets, each made into
  four treatments (alert then recruitment or the reverse, from one speaker
  or two) and each treatment played to a different flock: 64 trials. S14 is
  background for [H04](../../theories/current/h04.md) and is not used. No
  earlier run in this repository opened S06.
- **Claim and rival.** No claim about birds. The question is whether every
  row of the public tables can be assigned to one of the 16 call sets from
  the public files alone, so that a later test can hold out whole sets. The
  rival is a key that only looks like one: row order, a trial or flock
  number, or a two-level factor such as the shrike specimen. A split built
  on such a guess would be a random split of 64 rows under another name.
- **Data.** S06, Figshare record 18007046, version 1, the only version
  listed. Four files, with the size and MD5 that Figshare supplies:

  | File | Bytes | MD5 from Figshare |
  | --- | ---: | --- |
  | `merge_binary.txt` | 2,058 | `0836e50688ef120cbfda07b3bfd1c839` |
  | `merge_proportion.txt` | 2,058 | `9166f5fe7f7f2b07ec9f86bd2ba8abe0` |
  | `merge_binary.R` | 1,382 | `8f68296f905ec2edf11d1751f92d4869` |
  | `merge_proportion.R` | 1,566 | `faa26e9876bf1dee7839ed7108b80885` |

  Reuse terms: the API returns a licence object whose `value`, `name` and
  `url` are all null, and the record description is three words. The article
  is CC BY 4.0. That licence covers the article and is not shown to extend
  to the Figshare files. The terms of the files are therefore unstated. No
  file from the record enters Git under any outcome of this audit. The
  repository gets names, sizes, checksums, column names and counts.

  Access: download the four files from the URLs the API lists, into an empty
  directory outside Git, with a generic client name. Compare size and MD5
  with the listing and record SHA-256. If any step asks for a login, a key,
  an address or a bot check, stop and report it. Python reads the files with
  `-I`. The two R scripts are read as text. They are never run, and neither
  is anything else from the record. The Source Data workbook attached to the
  article is not part of the record and is not opened.

  Reading order and columns. First the R scripts, as text. Then the header
  line of each table. Columns are sorted into three kinds from their names
  and from their role in the scripts, before any value is read:
  - *Outcome.* Anything a script uses as a response, alone or inside
    `cbind`, and any column named for approach, wing flicking or distance.
  - *Observed covariate.* Flock size.
  - *Design.* What remains: identifiers of trial, flock, block or call set,
    treatment, call order, speaker count, number of source individuals and
    shrike specimen.

  Values are read and counted for design columns only. For outcome columns
  and flock size the audit lists the name and the number of empty cells in
  the whole table. It never tabulates, averages or prints them by treatment,
  order, speaker count, set or row.
- **Prediction clock.** None. Nothing is predicted. For the record, from the
  Methods: one row should be one trial with one flock. Playback lasted 90 s
  and started when at least two Japanese tits were within 15 m of the shrike
  model. Trials in which another species approached first were repeated at
  another site, so the tables may hold only the 64 kept trials. The audit
  reports the row count and does not look for the dropped trials.
- **Split.** None is made here. For a later test the grouping key is the
  call set, 16 groups of four flocks, with sets that share a source bird
  held out together. Supplementary Table 3 lists 24 source birds over 16
  blocks. Odd blocks take both calls from one bird and even blocks from two
  birds, and no bird number appears in two blocks. By the authors' table, no
  two sets share a caller. That is their statement. Source recordings are
  not public and it cannot be checked from here. Flocks were tested at least
  400 m apart and most birds were not ringed, so independence of flocks also
  rests on the authors' statement. Callers and listeners come from the same
  population, so a listener may know a caller.
- **Analysis.** Counts over design columns only, for each table:
  1. Rows, columns and the number of distinct values in each design column.
  2. The candidate key: a column that names the call set or block.
  3. The table of set by treatment, and rows per treatment, per number of
     source individuals and per shrike specimen.
  4. Whether the two tables agree on the design of every row.

  No seed. No effect is estimated.
- **Failure.** The go/no-go rule, fixed before the data. **Go** only if all
  of these hold in both tables:
  1. A column of the table identifies the call set. It is recognized by its
     name or by its use in an R script as the term for call set, and not by
     row order, position or any outcome. A key rebuilt from several design
     columns counts only if the files or the article document the rule.
  2. The table has exactly 64 data rows, every row carries a non-empty key
     and the key has exactly 16 distinct values.
  3. The treatment has exactly four distinct values, and the files or the
     article say which call order and speaker count each one stands for.
  4. Every set has exactly four rows, one for each treatment. No set lacks a
     treatment and none has one twice.
  5. If a column gives the number of source individuals, it is constant
     within every set and splits the sets eight and eight, as the Methods
     say.
  6. Sets that share a source caller can be identified. The article's table
     shows none. This condition holds unless the files contradict that
     table, for example through condition 5.
  7. The two tables assign the same set and treatment to every row. If rows
     cannot be matched across the tables, each table must pass conditions 1
     to 6 alone and the two set-by-treatment tables must be identical.

  Anything else is **no-go**. Then stop, record which condition failed and
  do not plan a leave-one-set-out test on S06. Never allowed, whatever the
  verdict: a random split of the 64 rows, sets guessed from consecutive
  rows, and sets inferred from outcomes or flock size.

  A go says only that a blocked test can be planned. It needs its own plan.
  The outcomes are published, so such a test would be `held-out` and
  `non-independent` in the register, never a confirmation.

  Checks on the audit itself: invented tables in which a set lacks a
  treatment, a set has a treatment twice, or a row has no set must each
  return no-go. On the real tables, a candidate key with 64 distinct values
  or with two is rejected as a row number or a two-level factor. Pinned
  SHA-256 values stop the script on any other file.
- **Register.** Nothing is sealed. The outcomes of all 64 flocks are public,
  in the record row by row and in the article by treatment. When the run
  enters the log it registers the units it read as `development`, with a
  note that only design columns were read: the 16 call sets if the key is
  recovered, otherwise the table as one unit of 64 flocks.
- **Reproduction.** With the four files in one directory outside Git,

  ```sh
  python3 -I experiments/h04_set_key/inventory.py PATH_TO_S06_FILES
  python3 -m unittest discover -s tests -p test_set_key.py -v
  ```

  The first command prints the inventory, the column list, the
  set-by-treatment count and the verdict as JSON. The frozen revision of
  this plan is cited in the README report.

## After the audit

Append the dated report, deviations and code revision here or link the
README. Keep the plan above intact.

2026-12-25 · Verdict: go. The report and the deviations are in
[README.md](README.md). The code is in the commit that adds this line.

2026-12-27 · Corrections after review, in the
[README](README.md#corrections-after-review). The verdict is unchanged.
