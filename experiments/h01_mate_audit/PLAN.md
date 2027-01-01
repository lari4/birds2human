# A09 · Do the S02 tables allow a three-way test of H01?

Written on 2027-01-02 before any S02 file was downloaded or opened. This plan
stays as committed. Later changes go under "After the audit".

- **Status and date.** Data audit for [issue #3](https://github.com/lari4/birds2human/issues/3),
  2027-01-02. Nothing is ranked, fitted or compared. Viewed so far, all public
  and without sign-in:
  - the record metadata of S02 from the Dryad API, DataCite and Zenodo: title,
    abstract, usage notes, version, licence and the file list with byte sizes
    and MD5;
  - the Materials and Methods and the data availability statement of
    D'Amelio et al. (2017), *Scientific Reports*,
    [10.1038/s41598-017-05982-x](https://doi.org/10.1038/s41598-017-05982-x)
    (PMC5514125, CC BY).

  Outcomes known before this plan: the record abstract reports evidence of
  individual recognition of a soft call in both sexes, and the
  [H01 card](../../theories/current/h01.md) cites a group advantage for mates
  in the second of two trials with male listeners. The Results, figures,
  tables and supplement of the article have not been read for this plan. No
  member of any archive has been listed or opened.
- **Closest result.** D'Amelio et al. (2017) is the study itself. B01 in this
  repository used S01 (Gomez-Guzman et al.), a different laboratory and other
  birds. No earlier run opened S02.
- **Claim and rival.** No claim about birds. The question is whether the
  published tables identify, for each male listener, his latencies to stack
  calls of his mate, a familiar female and an unfamiliar female in trial A and
  in trial B. The rival is a table that only looks sufficient: group summaries
  without listener IDs, IDs that do not link the two trials, or latency rows
  from which a silent series cannot be told from a series that was never
  played.
- **Data.** S02, Dryad `doi:10.5061/dryad.4g8b7`, version 1, published
  2018-06-22, CC0 1.0. Four archives are read:

  | File | Bytes | MD5 (Dryad file list) |
  | --- | ---: | --- |
  | `m_f_latencies_data.tar` | 1,838,080 | `1c21e46f28cfe70bc71069c7b37eac6c` |
  | `m_f_n_calls_data.tar` | 104,448 | `edee32c524c7347a12d390316cf160d6` |
  | `types_of_answers_proportion_m_f.tar` | 40,960 | `5586a6e56cd3e4ffd8674ea900cfcb29` |
  | `stack_stack_baseline_data.tar` | 2,560 | `23aee3b834dbb1a0c9fde3d71651119e` |

  `wav_files_playback.tar` (21,430,784 bytes, the playback stimuli) is not
  downloaded.

  Access. Dryad holds file downloads from a new account. Zenodo serves the
  same record under the Dryad DOI (record 4952970, `access_right` open,
  licence id `cc-zero`), and its file list gives the same five names, byte
  sizes and MD5 values as the Dryad API. The four archives are downloaded from
  that Zenodo record without sign-in into an empty directory outside Git. If
  any step asks for a login, key, address or bot check, stop and report it.
  The script refuses an archive whose size or MD5 differs from the table
  above. The archives stay out of Git under every verdict. Only file and
  member names, byte sizes, checksums, column names and counts over design
  columns enter the repository.

  Untrusted file handling. Python runs with `-I` and the standard library
  only. Each archive is opened in memory as a plain tar and never extracted.
  A member that is a link or device, or whose path is absolute or climbs out
  of the archive, stops the run. Caps: 8 MiB per archive and per member, 200
  members, 500,000 rows and 200 columns per table. Members that are not
  delimited text (zip containers, R data, PDF, other binary) are listed by
  name, size, SHA-256 and kind, and are not interpreted. If a table this
  audit needs is in such a member, stop and write an addition to this plan
  before reading it.

  Reading order and column rule. One script,
  `experiments/h01_mate_audit/inventory.py`, in two passes with no edit
  between them:

  1. **`inventory`.** For each member: path, bytes, SHA-256 and kind. For each
     delimited text table: delimiter, number of data rows, flags, and for each
     column its name and the counts of numeric, text and missing cells. The
     first non-empty line is printed as the header only if no cell in it
     parses as a number, no cell is empty and no name repeats; otherwise no
     cell of it is printed. A text member that is not a table is printed only
     if its name contains `readme` or ends in `.md`. No data cell is printed.
  2. **`columns.json`, committed before pass 2.** From the inventory output,
     the record's usage notes and the Methods alone, every column of every
     table is sorted into one kind, and each table gets a scope (`whole`,
     `first30`, `last30`, `other`), a measure (`latency`, `n_answers`,
     `answer_types`, `baseline`, `other`) and the sex of its listeners:
     - *Outcome.* Latencies, numbers and proportions of answers, answer
       types, and anything the Methods analyse as a response.
     - *Observed covariate.* Anything measured during a trial that the
       experimenter did not set, for example call rates or acoustic features
       of the focal bird.
     - *Design.* Identifiers of bird, pair, audience, series and playback
       order; familiarity; playback call type; trial; sex of the listener;
       identifiers and fixed properties of the stimulus.
     - *Unclear.* A column that fits no kind clearly is an outcome.

     A table whose header is not identifiable gets no column kinds. It is
     recorded as not read and cannot serve any condition.
  3. **`audit`.** Refuses to run if an archive differs from `columns.json`, if
     a table or column is unclassified, or if a role names a column that is
     not a design column. Values are used only from design columns. For an
     outcome or observed covariate the script counts missing cells and zeros
     over the whole table and nothing else. Rows are never counted by
     familiarity. Coverage is counted over cells, a cell being one listener,
     trial, call type and familiarity with at least one row.

  Labels are matched by a fixed rule after trimming and lower-casing:
  familiarity `m`, `mate` or `partner`; `f`, `fam` or `familiar`; `uf`, `u`,
  `unf`, `unfam` or `unfamiliar`. Trial `a`, `trial a`, `1`, `t1` and `b`,
  `trial b`, `2`, `t2`. Call type `stack`, `stack call`, `stacks`, `st` or
  `stk`. Sex `m` or `male`, `f` or `female`. A label outside these sets is
  printed as unmapped and fails condition 3; it is not guessed.
- **Prediction clock.** None. For the record, from the Methods: each bird had
  one trial a day on two days. A male heard 15 series in a trial, five call
  types by three familiarity levels, each series 300 calls at intervals of
  2 ± 0.5 s. The latency analysed is that of an answering call, with an upper
  limit of 1.5 s.
- **Split.** None. The Methods report six pairs, so at most six male
  listeners. They are the units of any later test. The three stimulus birds
  of a male come from few individuals: mates are the six focal females, and
  the familiar and unfamiliar birds come from the same housing rooms, so one
  recording can serve several listeners. A later plan has to account for
  that; this audit records any stimulus or audience column it finds.
- **Analysis.** Counts over design columns, printed as JSON:
  1. File and member inventory with checksums.
  2. For each table: kind of every column, missing cells, distinct values of
     design columns (listed when there are 40 or fewer), roles, row unit.
  3. For stack calls and each sex: listeners, listeners in trial A, in trial
     B and in both, and listeners with all three familiarity categories in
     trial A, in trial B and in both.
  4. How silence is coded, and the verdict with the status of each condition.

  No seed. No effect is estimated.
- **Failure.** The go/no-go rule, fixed before any data. **Go** only if all
  six conditions hold:
  1. **Inputs.** The four archives have the byte sizes and MD5 values above.
  2. **One whole-series latency table for male listeners.** Exactly one table
     is classified as latency, whole series, with male listeners (alone or
     marked by a sex column), and its header is identifiable. Tables limited
     to the first or last 30 presentations do not count.
  3. **Key columns.** That table has design columns for listener, familiarity,
     playback call type and trial; every label in them maps by the fixed
     rule; stack calls are present.
  4. **Listeners link the trials.** At least one male ID occurs in both
     trials, and the table has no more than six male IDs. More than six would
     mean the column does not name birds.
  5. **Silence is identifiable.** Either the latency table has one row per
     series with an explicit missing value, or exactly one whole-series
     answer-count table for males has the same four key columns and contains
     every cell of the latency table, so that a cell absent from the latency
     table can be read as a series without an answer.
  6. **Coverage.** At least five males have all three familiarity categories
     for stack calls in trial A, the primary trial of the H01 card. With a
     chance of 1/3 that a mate ranks first, five males can show four of five
     (exact one-sided probability 11/243 = 0.045) and six can show five of
     six (13/729 = 0.018). With four males only four of four would do
     (1/81 = 0.012) and a single miss leaves nothing (9/81 = 0.111). Counts
     for trial B and for both trials are reported and do not enter the
     verdict.

  Anything else is **no-go**: stop at group summaries, record which condition
  failed, and do not plan a per-male ranking on S02 under this audit. Never
  allowed under any verdict: ranking or averaging latencies, reading an
  outcome to decide a condition, or changing a label set after seeing the
  values.

  What a go would and would not license. A go says that a per-male ranking of
  mate, familiar and unfamiliar stack calls can be planned, in its own frozen
  plan. The group result is published, so that test would be retrospective
  and non-independent, never a confirmation. With six males at most it could
  only detect a nearly unanimous mate advantage, and it could not separate a
  mate's voice from one striking recording unless listeners share stimuli.
- **Register.** Nothing is sealed: the outcomes are published. When the audit
  enters `LOG.md`, the male listeners whose design columns were read are
  registered as `development`, with a note that no latency was read as a
  value.
- **Reproduction.** With the four archives in an empty directory outside Git:

  ```sh
  python3 -I experiments/h01_mate_audit/inventory.py inventory PATH_TO_S02_ARCHIVES
  python3 -I experiments/h01_mate_audit/inventory.py audit PATH_TO_S02_ARCHIVES --columns experiments/h01_mate_audit/columns.json
  python3 -m unittest discover -s tests -p test_mate_audit.py -v
  ```

  The tests use invented archives only. They check that a clean design
  returns go; that four complete males, a missing listener column, unmapped
  labels, no stack calls, unlinked trials, more than six IDs, no count table,
  a count table that lacks a latency cell and two whole-series tables each
  return no-go on the named condition; that
  a changed archive, an unclassified column, a role on an outcome column and
  a link member stop the run; and that a sentinel planted in every outcome
  cell appears in the output of neither pass.

## After the audit

2027-01-01 UTC · Before pass 2. The frozen plan, script and tests are `b45e80d`, committed and on GitHub by 21:37:18 UTC. The four archives were downloaded at 21:37:45 UTC from Zenodo record 4952970 without sign-in. Byte sizes and MD5 equal the table above. SHA-256:

| File | SHA-256 |
| --- | --- |
| `m_f_latencies_data.tar` | `2a6f2d0e0266b7fec796c4af9e40625fd71da0fec0c3b24422e6234b6fb728a9` |
| `m_f_n_calls_data.tar` | `862aef0f2511b707faecbe64cf6625c1a38dba4422c27ebb106a372d18693ff5` |
| `types_of_answers_proportion_m_f.tar` | `7ffa3450c240323f012024b55054396eeee161b8ecb70e217e460e38046450c3` |
| `stack_stack_baseline_data.tar` | `b434876b2041d98f357aa5802da7bd36953f9399e6473194f162c2e423a90ee2` |

The inventory pass printed 14 members, all comma-delimited tables with identifiable headers, no documentation file and no other member kind. No data cell was printed or read. (Correction, 2027-01-02: the script did check every cell for a missing value and for numeric type, which is how the type counts in [inventory.json](inventory.json) were made. No single value was printed or stored.)

Columns sorted from these names, the record's usage notes and the Methods, in [columns.json](columns.json):

- **Design:** `id`, `indiv`, `trial`, `pb_type`, `pb_calltype`, `familiarity`, `couple`, `sex`, `pb_cluster`, `timestamp_pb_s`, `pb_order`, `familiarity_order`, `audience`. `pb_cluster` is taken as the identifier of the playback call and gets the stimulus role. `timestamp_pb_s` is the time of a playback call, which the playback program set.
- **Outcome:** `latency`, `answer_cluster`, `answer_calltype`, `answer_0.5s`, `answer_1.5s`, `timestamp_answer`, `timestamp_answer_s`, every answer count and proportion (`total`, `tet`, `stack`, `distance`, `kackle`, `whine`, `hat`, `undefined`, `intr`, `song`, `song_corr`, the `pct_` and `_0.5s` columns, `sum_sg_cond`, `prop_ans_bas`, `prop_ans_pb1`, `prop_ans_pb2`).
- **Unclear, so outcome by the rule:** `ex_unit`, `max`, `max_50`. Their names do not say what they hold.

Scope and measure come from the member names and the usage notes: `_tot` is the complete series, `first30` and `last30` the two supplementary analyses. `latency_males_tot.csv` is the one whole-series latency table for males. `ncalls_male_female.csv` is the one whole-series answer-count table and marks the listener's sex in a `sex` column.

Seen in the type counts, before any value: `trial` is text in the latency tables and numeric in `ncalls_male_female.csv`. The fixed label rule maps `1` and `2` to trials A and B. If the two tables do not name call types or birds alike, condition 5 fails; the rule is not changed.

2027-01-01 UTC · After pass 2. The frozen audit returned **no-go**. Condition 3 failed: every table except `ncalls_male_female.csv` and the baseline table writes the trial as `trial1` or `trial2`, and the fixed label set holds `A`, `B`, `1` and `2`. The decisive table `latency_males_tot.csv` therefore mapped no cell, and conditions 4 to 6 were not evaluated. The rule was not changed and the verdict stands. Output: [reference.json](reference.json).

Deviations and additions, all after the verdict:

- **[post_hoc.py](post_hoc.py)** reruns the frozen audit with `trial1` and `trial2` added to the trial labels and nothing else changed. It was committed (`c2bf9da`) before it ran. All six conditions pass: six male IDs, all in both trials, all with three familiarity categories for stack calls in trial 1, trial 2 and both. Silence is an absent latency cell with the series present in the count table (12 male series). Output: [post_hoc.json](post_hoc.json). That `trial1` is the paper's trial A is an assumption. The frozen rule lists a change of label sets after the values are seen among the things never allowed, so this rerun cannot alter the verdict. (Correction, 2027-01-02: an absent latency cell is not yet silence. `silence.py` below shows that only 7 of the 12 series have a zero count; 1 has a positive count and 4 have no count and no playback order.)
- **[silence.py](silence.py)** was written after that. It reads design columns of the two decisive tables and, from `total`, only whether a series count is missing, zero or above zero. Of the 12 male series without latency rows, 7 have a count of zero, 1 a positive count, and 4 neither a count nor a `pb_order`; none is a stack series. It also tallied those 12 series by call type, trial and familiarity (`familiar` 6, `mate` 4, `unfamiliar` 2). That split departs from the frozen plan, which says "Rows are never counted by familiarity", and it is an outcome already seen. Output: [silence.json](silence.json).
- **`pb_cluster` is not a stimulus key.** The column was given the stimulus role before pass 2. It has 15 values for males, one for each call type and familiarity pair. No column names the source female or the exemplar.
- **A fault in the plan.** The label sets were fixed from the paper's wording ("trial A", "trial B") without a rule for labels that carry a prefix. A plan for a key audit should map labels by a stated rule, for example "strip a leading `trial`", or list the labels as a condition of their own so that the other conditions are still evaluated.
- **Female listeners.** Their design columns were read by the same passes and are in the outputs. The plan registered male listeners only; the register lists all twelve birds.
- **What the no-go means for a test.** The rule above reads: "stop at group summaries, record which condition failed, and do not plan a per-male ranking on S02 under this audit". The post hoc reading does not lift it. A per-male ranking on S02 needs a new plan of its own, reviewed separately and approved by the maintainer.

The report is [README.md](README.md).
