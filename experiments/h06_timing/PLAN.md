# A03 · Can the playback phase of each song in S09 be trusted?

Written on 2026-12-25 before `dataset.csv` was downloaded or opened. This
plan stays as committed. Later changes go under "After scoring".

- **Status and date.** Data audit, 2026-12-25. It decides whether the clock
  can be trusted. The timing hypothesis of H06 is not scored: nothing is
  computed, printed or stored by cycle number within a block, and early
  cycles are never compared with late ones. Viewed so far, all public text:
  the Dryad record metadata and file listing, the dataset README as carried
  in the DataCite record, and the methods and results of the open-access
  article. The article already reports, per species and treatment, how
  likely a song was to start during a playback song. That pooled contrast is
  therefore known. No row of `dataset.csv` has been seen.
- **Closest result.** [Staniewicz et al.](https://doi.org/10.1093/beheco/araf154)
  analysed the same rows by treatment and by the order of the sixteen
  150-second phases. They did not place songs within the ten-second cycle.
  No run in this repository has used S09.
- **Claim and rival.** No claim about birds. The claim is about the table:
  the time of a song start, taken modulo ten seconds, says whether the
  playback was on. The rival is that `BeginTime` is not measured from the
  start of the playback, or drifts against it, so the phase is wrong by an
  amount that differs between males or grows during the forty minutes. The
  two are separated by `Begin`. The README defines it as "whether the song
  began during the playback song (1) or silence (0)", and the article says
  the annotators noted it while marking songs in Raven. It was not computed
  from `BeginTime`.
- **Data.** S09, Staniewicz, Muszyńska, Sokołowska & Budka,
  [Dryad record](https://datadryad.org/dataset/doi:10.5061/dryad.rn8pk0pqs),
  version 4 of 2025-12-03, CC0. One file is read: `dataset.csv`, 1,005,402
  bytes, SHA-256
  `9a8d0fc80ee1cae87b0ef42de412a14ad412031441bb80a187135ad8ae0fd273` as
  listed by the Dryad API. The script refuses any other bytes. Dryad serves
  the file to a signed-in browser only, so the maintainer downloads it by
  hand. No audio exists in the record.
  - Protocol, from the article: one playback file of 40 minutes holds four
    identical ten-minute sessions. A session holds four treatments of 150 s
    in an order drawn per bird: three intruder songs and a silent control.
    A treatment alternates a 5-s song with a 5-s gap. The speaker changes
    between treatments. Sixty males, twelve per species, 9,361 songs.
    Recordings from three devices were aligned by hand into one file per
    male, and songs were marked only while the male was within range of the
    playback.
  - Columns, from the README: `Species`, `Observers`, `Filename`,
    `Playback`, `Date`, `Time`, `GPS`, `BeginTime` and `EndTime` (seconds
    "from the start of the experiment"), `Begin`, `Overlap` (the song
    overlapped the playback song by more than 50%), `treatmentOrder`,
    `treatmentType` (`I`, `C`, `R`, `K` for control, `pre` for songs before
    the experiment) and `gpsCoordinates`.
  - The script reads `Species`, `Filename`, `Playback`, `BeginTime`,
    `EndTime`, `Begin`, `Overlap`, `treatmentOrder` and `treatmentType`. It
    does not read `Observers`, `GPS`, `gpsCoordinates`, `Date` or `Time`,
    and none of their values is printed or committed.
  - Coverage. The README lists no column for the time a male spent within
    range. A stretch without songs can be a silent bird or an absent one.
    The audit confirms the column list from the file header and reports it.
- **Prediction clock.** Nothing is predicted. The anchor is the song start,
  `BeginTime`. A male is one `Filename`. Rows marked `pre` are counted,
  described and dropped. A row is excluded, and counted by cause, when a
  time is missing or not a number, `EndTime` is before `BeginTime`, `Begin`
  or `Overlap` is not 0 or 1, or the treatment code is not one of the five.
  A male with no row is invisible, and so is a treatment in which a male
  did not sing.
- **Split.** None. Every male is read, because a later test needs the clock
  of each male it uses. The sixty males enter the recording register as
  `development` for this run. A later test of H06 on S09 has to state that
  this audit saw song starts pooled over cycles and saw nothing by cycle
  number. Whether that leaves it prospective is for the review of that
  plan. Two chaffinches and two willow warblers heard the same playback
  combination, so `Playback` is counted per species.
- **Analysis.** No effect on behavior is estimated.
  1. **Counts.** Rows, males and songs per species and treatment, `pre`
     rows and their time range, exclusions by cause, distinct `Playback`
     labels per species, and the values taken by `treatmentOrder`.
  2. **Blocks.** Under the protocol a row with order `k` of 1 to 16 starts
     in `[T0 + 150(k-1), T0 + 150k)`, where `T0` is the start of the
     playback on the male's clock. Each row bounds `T0`. Report for each
     male whether the bounds leave an interval, whether it holds 0, and the
     share of rows at least 1 s from a nominal edge whose order matches
     `floor(BeginTime / 150) + 1`. If the values run 1 to 4, the order is
     taken within a session and compared with the block number modulo 4.
     Also check that a male's treatment at order `k` equals the one at
     `k + 4`.
  3. **Phase.** For an offset `d`, the reconstructed state of a row is "on"
     when `(BeginTime - d) mod 10 < 5`. Agreement is the share of rows where
     that state equals `Begin`. The best offset of a set of rows is the run
     of values of `d`, on a grid of 0.01 s around the ten-second circle,
     that reach the maximum agreement. More than one run makes the set
     ambiguous. Primary rows are those of treatments `I` and `R`, whose
     songs are continuous. `C` has pauses between notes and is reported
     apart. `d = 0` is the protocol read literally: the experiment clock
     starts with the first playback song.
  4. **Tables.** Best offset and agreement per male, per species and per
     treatment. Agreement is split into rows within 0.5 s of an on or off
     boundary and rows farther away, under the offset in use.
  5. **Drift.** For each male, the best offset from orders 1 to 8 and from
     orders 9 to 16.
  6. **Control blocks.** Count the values of `Begin` in `K`. No cycle is
     imposed on `K`.
  7. **Second indicator.** With the offset in use, compute the share of
     each song that falls in "on" seconds and compare it with `Overlap`,
     apart for songs whose share is at least 0.1 away from one half. This
     is descriptive and does not enter the verdict.

  One verdict, from the primary rows, fixed before the data. A male passes
  under an offset when at least 20 of its primary rows lie farther than
  0.5 s from a boundary and at least 95% of those agree. The thresholds are
  judgment calls. A quarter of a second is a quarter of the one-second
  window that the H06 card places after the end of interference.
  - *Verified.* The pooled best offset is one run that comes within 0.25 s
    of 0. Pooled agreement away from boundaries is at least 98% at `d = 0`.
    At least 90% of the males pass at `d = 0`. The order matches the block
    number in at least 99% of the rows of step 2. No drift.
  - *Verified with a stated offset.* The same holds after `BeginTime` is
    shifted by one offset for all males: the midpoint of the pooled best
    run. In addition at least 90% of the males have a best run within
    0.25 s of it.
  - *Verified with an offset per male.* A weaker form of the same verdict,
    reported as such, because the offset then comes from the indicator
    itself. At least 90% of the males have one best run no wider than
    0.25 s and pass under its midpoint. Pooled agreement away from
    boundaries is at least 98% under those offsets. No drift. A later test
    must carry the width of each run as uncertainty in phase.
  - *Not verifiable.* Anything else.

  Drift is present when the pooled best runs of the two halves lie more
  than 0.25 s apart, or when that is true of more than 10% of the males.
  Distances are taken around the circle, between the nearest ends of two
  runs. No seed is needed except for the shuffle below, which uses
  20261225. There is one verdict, so no multiplicity rule.
- **Failure.** The audit fails to support the clock when the verdict is
  "not verifiable". The H06 card then applies: "If phase cannot be
  verified, stop." Two controls can also void a passing verdict.
  1. **Shuffled indicator.** Permute `Begin` among the primary rows of each
     male and treatment, 200 times. Refit the pooled best offset each time.
     The real maximum agreement must exceed all 200.
  2. **Wrong period.** Repeat step 3 with a cycle of 10.1 s. The pooled
     maximum agreement must stay below 60%. Otherwise agreement does not
     depend on the clock, and the verdict is "not verifiable".

  What stays open whatever the verdict: `Begin` and `BeginTime` were
  entered by the same annotators from the same aligned file, so agreement
  shows that the table is consistent with the protocol. It cannot show that
  the playback reached the bird at that moment. The time a male spent out
  of range is not in the table.
- **Reproduction.** `python3 -I experiments/h06_timing/timing.py PATH_TO_S09_FILE`
  prints the report that is committed as `experiments/h06_timing/reference.json`.
  `python3 -m unittest discover -s tests -p test_h06_timing.py -v` runs the
  estimator on invented rows with a known offset, a known drift and a
  shuffled indicator.

## Amendment before the data · 2026-12-25

Written after the estimator was run on invented rows and before
`dataset.csv` was downloaded or opened. The plan above is unchanged, as
committed in `b3d11e7`. Where the two differ, this section applies.

1. **Best offset.** Two rows near a boundary can split the offsets that
   reach the maximum into runs a few hundredths of a second apart. The plan
   called that ambiguous, which would fail a clock that is plainly known.
   The best offset of a set of rows is now the shortest arc of the circle
   that holds every offset reaching the maximum. A set is ambiguous when
   that arc is wider than 0.5 s. "Run" in the verdict reads as this arc.
2. **Drift and a mixture of clocks.** When males have different offsets,
   the pooled best offset of a half is the peak of a mixture and moves by
   chance. The comparison of pooled halves therefore applies to the first
   two verdicts only. The third verdict requires the comparison per male.
   A pooled half that is ambiguous counts as drift. A male with an
   ambiguous half is not judged, and the number judged is reported. The
   10% is taken of all males.
3. **Whole cycles.** `Begin` places the clock within a ten-second cycle
   and cannot see a shift by whole cycles. For the block check the stated
   offset is written between -5 and +5 s. If the playback starts tens of
   seconds into the clock, the order column fails that check and the
   stated-offset verdict with it.
4. **Validity of `Begin` and `Overlap`.** A row is excluded for a value
   other than 0 or 1 only in treatments `I`, `C` and `R`. In `K` the values
   are tallied as found. `pre` rows are dropped before any validity check.
   An order that is not a whole number excludes the row.
5. **Halves.** If the order runs 1 to 4, the halves are the first and the
   last twenty minutes of the clock.
6. **Labels.** The report names males by species and a running number. The
   recording label is not printed.

## After scoring

Append a dated report with raw counts, attrition, effect sizes and intervals, control results, deviations, code revision and next test. Keep the original plan intact.
