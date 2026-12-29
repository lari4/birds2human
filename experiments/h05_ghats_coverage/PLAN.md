# A07 · Do the Western Ghats soundscapes (S15) hold enough sites to test H05?

Written on 2026-12-29 before any S15 file was opened. This plan stays as
committed. Later changes go under "After scoring".

- **Status and date.** Data audit (stage 1 frozen plan), 2026-12-29. It counts
  opportunities only. No B start at or after an anchor is scored, plotted or
  tabulated. Viewed so far: only the public Zenodo metadata, file listing and
  record description of Zenodo record 16881041 (fetched 2026-12-29). No row of
  `annotation.csv` or `species.csv`, and no part of `description.pdf`,
  `recording_location.txt` or any audio archive, has been opened. From the
  public description: the collection holds 1,115 annotated soundscape
  recordings (>79 hours total, individual files 4–5 minutes long, resampled to
  32 kHz FLAC) with 30,324 bounding-box annotations across 116 bird species,
  recorded across two separate projects in different hill ranges (Palani Hills,
  July 2018–July 2019; Anamalai Hills, March 2020–January 2021 excluding April
  2020). Recordings were segmented into 10-second clips and annotated with
  time-frequency bounding boxes in seconds and kilohertz using 2021 Clements
  eBird species codes. Faint, ambiguous or overlapping calls that could not be
  reliably identified were excluded. Parts of the collection were the hidden
  test set of BirdCLEF 2024.
- **Closest result.** [Powdermill](https://doi.org/10.1111/ibi.13192) links
  frequency similarity to reduced song overlap. [A01](../h05_chorus/) defines
  the matching rule on invented rows. [A02](../h05_mabi_coverage/) applied the
  same coverage audit to S08 DatasetMABI (24 sites, 476 recordings, 94,967
  boxes) and returned verdict **thin** (2 supporting sites, 19 out-of-band
  pairs). No earlier run in this repository used S15 recordings, sites or
  annotations.
- **Claim and rival.** No claim about birds. The question is whether either of
  the two Western Ghats projects in S15, taken alone and never pooled, holds
  enough independent sites with both band conditions under the A01/A02
  matching rule to justify writing a separate, reviewed plan for a behavioral
  test of [H05](../../theories/current/h05.md). Counting site-days or pooling
  two distinct hill-range communities could make sparse site coverage look
  adequate, so projects are audited separately and sites are the independent
  unit.
- **Data.** Candidate source S15: Ramesh, Kahl, Joshi, Srivathsa, Anand,
  Arvind, CP, Sawant, V and Klinck (2025), *A collection of fully-annotated
  soundscape recordings from the Western Ghats in India*,
  [Zenodo record 16881041](https://doi.org/10.5281/zenodo.16881041) (concept
  [10.5281/zenodo.16881040](https://doi.org/10.5281/zenodo.16881040)),
  CC BY 4.0, open access without sign-in.

  Stage 2 downloads only these two files into an empty directory outside Git:

  | File | Bytes | MD5 from Zenodo |
  | --- | ---: | --- |
  | `annotation.csv` | 1,900,854 | `182546495037a4d4fe4c88323a15c32b` |
  | `species.csv` | 5,499 | `36ee4fc9fea4c32dc11be987d7b6c030` |

  The record prose refers to `"annotations.csv"` and
  `"recording_location.csv"`, while the Zenodo file listing names
  `annotation.csv` and `recording_location.txt`. Stage 2 uses the listed file
  names. `coverage.py` checks the MD5 of both files against the table above,
  records the byte size and SHA-256 of both in its output, and refuses to run
  if any other file is present in the directory. `recording_location.txt`
  (UTM coordinates), `description.pdf`, `soundscape_data.zip` and
  `unlabeled_soundscape_data.zip` are never downloaded or opened.

  *Schema resolution (before seeing headers).* Column names are not stated in
  the record description. Both CSV files are read as UTF-8 (BOM tolerated)
  comma-separated tables; headers are normalized by stripping whitespace,
  lowercasing and collapsing non-alphanumeric runs to single spaces. Each
  required role must match exactly one column from the closed sets below, and
  all matched columns must be distinct; otherwise the audit stops with verdict
  **not auditable**:
  - `annotation.csv`:
    - `filename`: `filename`, `file`, `file name`, `recording`, `recording filename`, `audio file`, `begin file`
    - `start`: `start`, `start s`, `start time`, `start time s`, `begin time`, `begin time s`, `start sec`, `start seconds`
    - `end`: `end`, `end s`, `end time`, `end time s`, `end sec`, `end seconds`
    - `low`: `low`, `low freq`, `low freq khz`, `low freq hz`, `low khz`, `low hz`, `low frequency`, `low frequency khz`, `low frequency hz`, `min freq`, `min freq khz`, `min freq hz`
    - `high`: `high`, `high freq`, `high freq khz`, `high freq hz`, `high khz`, `high hz`, `high frequency`, `high frequency khz`, `high frequency hz`, `max freq`, `max freq khz`, `max freq hz`
    - `species`: `species`, `species code`, `species ebird code`, `ebird code`, `code`, `label`, `primary label`
  - `species.csv`:
    - `species`: `species`, `species code`, `species ebird code`, `ebird code`, `code`, `primary label` (must yield at least one species and no duplicate normalized codes; otherwise **not auditable**).

  *BirdCLEF 2024 hidden test set.* Parts of this collection served as the hidden
  test set for BirdCLEF 2024. That does not affect a coverage count: A07 reads
  the human-authored annotation boxes and species list only, runs no detector
  or pretrained model and scores no behavioral outcome. If a later study runs a
  pretrained audio model over S15 audio (for instance to check missed faint
  calls), it must first verify that the model was not trained on S15.

- **Prediction clock.** Unchanged from A01 and A02. The anchor is the end of a
  merged A bout that covers at least 50% of B's band, with 2 s before it and
  1.5 s after it inside the usable span of the recording and no B box
  overlapping the preceding 2 s. The third-species condition uses only the last
  200 ms before the anchor: zero other-species boxes give `none`; exactly one
  other-species box covering at least 50% of B's band gives `in_band`, at most
  10% gives `out_of_band`, and intermediate overlap or multiple other-species
  boxes are skipped. Matched controls use the same elapsed time inside another
  A bout of the same recording with at least 1.5 s of remaining A inside the
  usable span, matching C species, C band condition and B recency within 5 s
  (or both unknown), assigned greedily in chronological order by nearest
  control time without reusing an A bout. The code reads no B box that starts
  at or after an anchor.

  S15-specific definitions fixed before data:
  - *(a) Recording duration and usable span.* Audio is not downloaded, and
    files are described as 4–5 minutes long (240–300 s). To guarantee that a
    file ending at 240 s can never look like an A ending with 1.5 s of silence
    after it, the **usable span** of every recording is fixed conservatively at
    **`[0, 240]` s** (4 minutes). Therefore every eligible anchor must satisfy
    `2.0 <= end <= 238.5` s, and every matched control anchor must satisfy
    `t >= 2.0` s and `t + 1.5 <= min(control.end, 240.0)` s. A recording with
    any box starting at or after `300 s` (contradicting the 5-minute upper
    bound) is excluded; a box with `start < 300 < end` is clipped to `300 s`
    and counted in attrition. A bouts are merged across gaps `< 2 s` on the
    full `[0, 300]` s timeline *before* projecting onto `[0, 240]` s (dropping
    boxes with `start >= 240` and clipping boxes with `start < 240 < end` to
    `240`), so an A bout that continues past `240 s` cannot create a false
    ending near `238.5 s`. If a project's latest kept box end across all
    recordings is `< 230 s` (no box reaches the final 10-second clip of the
    4-minute span, contradicting the 4–5 minute description or indicating
    clip-relative timestamps), that project stops with verdict **not
    auditable**. A single recording shorter than 240 s cannot be detected
    without the audio. In such a file an A ending near the true end would be
    counted although its 1.5 s follow-up is not on the recording. `observed`
    reports the distribution of each recording's latest box end so a reader
    can judge how many files this could touch. It is a limit of this audit,
    not something the stop rule corrects.
  - *(b) Filename parsing: site, date and time.* The description states that
    filenames carry a sequential file ID, site ID, recording date and IST
    timestamp, and gives the example `"WGH_0106_001_20181201_072000.flac"`
    while describing it as `"sequential ID 0160"` and `"site S01"`. The prose
    contradicts its own example on two tokens (`0106` vs `0160`; `001` vs
    `S01`). We parse by the documented five-token grammar after stripping an
    optional exact `.flac` or `.wav` suffix (rejecting any path separator or
    other dot):
    `^WGH_(?P<seq>\d+)_(?P<site>[A-Z]*\d+[A-Z]?)_(?P<date>\d{8})_(?P<time>\d{6})$`.
    The `<date>` must be a valid calendar date (`YYYYMMDD`) and `<time>` a
    valid 24-hour IST clock time (`000000`–`235959`). Within each project, all
    `<site>` tokens must share one letter prefix/suffix pattern (for example
    all bare digits like `001`, or all `S`-prefixed like `S01`, never mixed),
    no two distinct raw `<site>` tokens may share the same numeric value (for
    example `01` and `001`), and no two distinct kept recordings may share the
    same `(site, date, time)`. If any kept recording fails filename parsing,
    date/time validation or these site checks, the audit stops with verdict
    **not auditable**. `recording_location.txt` is never opened.
  - *(c) Project assignment and no pooling.* The collection combines two
    projects in different hill ranges with different bird communities and
    non-overlapping schedules:
    - **`palani`** (Palani Hills): recording date from `2018-07-01` through
      `2019-07-31` inclusive.
    - **`anamalai`** (Anamalai Hills): recording date from `2020-03-01` through
      `2020-03-31` or `2020-05-01` through `2021-01-31` inclusive (excluding
      April 2020 as stated).
    If any kept recording has a date outside both windows, project assignment
    fails and the audit stops with verdict **not auditable**. Candidate
    species, B bands, opportunity counts, controls and the stop rule are
    computed strictly within one project at a time and are never pooled across
    projects. If one project has zero kept recordings in `annotation.csv`, it
    is reported as `absent` and the other project is audited alone; if neither
    project has any kept recording, the audit stops with verdict **not
    auditable**. The Palani description states 11 ARUs; if `palani` holds more
    than 11 site IDs, `exceeds_11_arus` is flagged in `observed` (since ARUs
    may have been rotated across sites or site labels may differ from ARU
    count).
  - *(d) Frequency unit, 10-second clips and missing boxes.* Frequencies are
    documented in kilohertz. The unit is decided from the header and the
    values together, before any box is built. Take the median raw `high` value
    over rows whose two frequency fields are finite numbers with
    `high > low >= 0`. A median of at most `24` reads as kilohertz, because
    24 kHz is the Nyquist limit of the original 48 kHz audio; a larger median
    reads as hertz.
    - Header names kHz or no unit, values read as kilohertz: multiply by
      `1000`. This is the documented case.
    - Header names Hz without kHz, values read as hertz: use the values as
      they are and report `frequency_unit: "hz"`. The description is then
      wrong about the unit, and the report says so.
    - Any other combination: the audit stops with verdict **not auditable**.

    Boxes with `high_hz > 16000` (above the 32 kHz Nyquist limit) are counted
    in `observed`.

    Annotation was performed in 10-second clips, and faint, ambiguous or
    overlapping calls were excluded. Every box that touches a 10-second
    boundary (`start % 10 == 0` or `end % 10 == 0`) is **kept** in the table
    (never dropped, because removing an observed sound would fabricate silence
    in B's 2 s history or C's 200 ms window). Adjacent A boxes split across a
    10-second boundary are joined by the `< 2 s` bout-merge rule whenever both
    clips contain an A box. A merged A bout whose end still falls on a
    10-second boundary (for instance when the continuation in the next clip was
    faint or excluded) stays in the unmodified A01/A02 matching rule for direct
    comparability with A02, and is explicitly audited by the clip-boundary
    control below. **A missing box is not silence.** Because S15 explicitly
    excluded faint, ambiguous and overlapping calls, absence of a B box during
    or after an A or C vocalization cannot distinguish silence from masking or
    annotator exclusion.
  - *(e) Labels, exclusions, A bouts, B band and box durations.* Species codes
    are stripped of outer whitespace and lowercased; counts of normalized codes
    are recorded in attrition. Only codes listed in `species.csv` can serve as
    A or B; any other non-empty code stays in the table as a third-species box
    and is listed in `observed`. Exclusions, in order: any row with a missing
    filename stops the audit as **not auditable**; any row with wrong field
    count, empty label, missing or non-numeric bounds, negative or non-finite
    bounds, `end <= start`, `high <= low`, or `start >= 300 s` excludes its
    entire recording (with per-cause row counts reported, zero included). Exact
    duplicate boxes within a recording are collapsed to one. A bouts join
    overlapping or `< 2 s` gaps within each recording (`convert.merge`); B and
    third-species boxes stay as annotated. B's band is the median low edge and
    median high edge, rounded to 1 Hz, of isolated B boxes (overlapped in time
    by no other box of any label) across all kept recordings of that project,
    requiring at least 30 isolated boxes.

    Because no merge rule is stated for S15, `observed` reports the full
    distribution of box durations (quantiles and shares `> 2 s`, `> 5 s`,
    `> 10 s`, plus top species `> 5 s`) and of same-species gaps (overlaps,
    gaps `< 2 s`, gaps `>= 2 s`, and quantiles of nonnegative gaps) within each
    project. A box longer than **`5 s`** (>25× the 200 ms context window) can
    hide internal silence across the 200 ms window. The 200 ms condition is
    declared **unreadable** (`unreadable_200ms: true`) if more than 25%
    (compared on exact counts, `4 * count > total`) of all kept boxes in the
    project OR more than 25% of the primary pair's third-species boxes in
    either band condition (`in_band` or `out_of_band`) have duration `> 5 s`.
    If `unreadable_200ms` is true, do not plan a behavioral test using these
    box timings; note-level re-annotation or audio-energy verification of the
    200 ms window is required.

- **Split and register.** Sites within each project are the independent unit;
  days within a site are repeated measures. Nothing in S15 is sealed before
  A07, because A07 inspects the annotations of every kept recording in
  `annotation.csv` to rank candidates, estimate B bands and count
  opportunities. Any later behavioral test on those S15 sites is therefore
  **exploratory** (and must be flagged `non-independent` if scored as
  `held-out`). The 4,800 unlabeled recordings in
  `unlabeled_soundscape_data.zip` are untouched by A07.

  In stage 2, once `S15` is added to `SOURCES.md` and `A07` enters `LOG.md`,
  stage 2 will add the following rows to the
  [recording register](../../tools/recording-register.md) (`source=S15`,
  `source_version=zenodo:16881041`):
  - If audited: one container declaration (`run` empty, `unit_type=group`,
    `role=development`) for each present project (`anamalai`, `palani`), plus
    one `site` row per kept site (`run=A07`, `unit_type=site`,
    `unit_id=<project>/<site>`, `within=group:<project>`, `role=development`,
    `units=1`, recording/day counts and a note that only opportunity counts
    were read and no B response was scored). Site IDs are prefixed by project
    because numeric site labels may repeat between hills.
  - If stopped as **not auditable** before sites can be read cleanly: one
    `dataset` row (`run=A07`, `unit_type=dataset`, `unit_id=annotation.csv`,
    `role=development`, `units=1`) recording the stop reason and that no B
    response was scored.

- **Analysis.** Applied independently within each present, auditable project.
  No behavioral effect is estimated and no seed is needed.
  1. Candidates are the ten bird species (from `species.csv`) found in the most
     kept recordings of that project. Break ties by box count, then code.
  2. Run the A01/A02 audit on all ordered pairs of candidates whose B has a
     valid band (`>= 30` isolated boxes). Publish the whole grid. If no pair
     has a B band, return verdict **thin** with `primary: null`.
  3. A *supporting site* has at least 5 potential pairs `in_band` and at least
     5 `out_of_band`. The primary pair has the most supporting sites. Break
     ties by sites with at least one pair in both conditions, then by the
     smaller of the two pair totals, then by codes. This choice uses counts
     only.
  4. For the primary pair, report eligible endings, potential pairs, unique
     sites, days and site-days per condition, sites/days/site-days with both
     band conditions, per-site counts, the independent `primary_funnel`
     cross-check, and the full audit rerun with the largest site (by `in_band +
     out_of_band` pairs, tie-breaking by site code) removed.

- **Failure.** Stop rule for each project's primary pair, identical to A02 and
  compared on exact counts (never rounded shares):
  - **Thin.** Fewer than 8 supporting sites, or fewer than 100 potential pairs
    in either band condition (or no candidate pair with a valid B band). Do not
    plan a behavioral test of H05 on this S15 project.
  - **Adequate.** At least 12 supporting sites and at least 400 potential pairs
    in each band condition, still true without the site holding the most pairs
    (`in_band + out_of_band`), and no site holding more than 25% of the pairs
    in either condition (`4 * max_site_pairs > total_pairs`). A separate,
    reviewed plan for a behavioral test of H05 on this project may be written
    (remaining exploratory because A07 read its boxes).
  - **Marginal.** Anything between. Justifies a power estimate from site blocks
    only, not a behavioral test.
  - **Not auditable.** Returned instead of thin/marginal/adequate if any
    pre-audit integrity check fails (schema mismatch, header and values
    disagreeing on the frequency unit, unparseable filename, ambiguous site ID, duplicate
    `(site, date, time)`, unassignable project date, zero kept recordings, or
    `project_max_end_s < 230 s`).

  Negative controls and sensitivity checks, run on each project's primary pair:
  1. **Leave one site out.** Drop each site in turn and report `[min, max]` of
     supporting sites, `in_band` pairs and `out_of_band` pairs.
  2. **Band above Nyquist (`band_above_nyquist`).** Shift B's band up by the
     16 kHz Nyquist limit of the 32 kHz recordings (`[low + 16000, high +
     16000]` Hz). Eligible endings and potential pairs must both be zero (a
     non-zero count signals boxes extending past 16 kHz).
  3. **Third-species shift (`third_species_shifted_120s`).** Shift every
     third-species box by `120 s` (half of the `240 s` usable span), wrapping
     at `240 s` and splitting boxes that cross the wrap; A and B boxes stay
     fixed. If `in_band` or `out_of_band` eligible endings change by more than
     25% (exact count comparison: `4 * |after - before| > before`), flag
     `coupled: true` and report that A endings and other boxes are coupled in
     time (by birds or by annotators) and that a later test must model it.
     Because `120 s` is a multiple of `10 s`, this shift preserves 10-second
     clip alignment and cannot separate second-scale coupling from shared
     activity over minutes.
  4. **Clip-boundary control (`clip_boundary_10s`).** Count merged A-bout ends
     inside recording margins (`2 <= end <= 238.5 s`) and eligible endings per
     condition that fall on an exact multiple of `10 s` (`end % 10 == 0`), and
     those within `0.1 s` of a multiple of `10 s` (`min(end % 10, 10 - end %
     10) <= 0.1 s`, 2% uniform expectation). Flag `artifact_exact_10s: true` if
     more than 10% (`10 * count > total`) of eligible endings in either band
     condition fall on an exact multiple of `10 s`, and `artifact_within_0_1s:
     true` if more than 10% fall within `0.1 s` of one. If either flag fires,
     any later plan must exclude clip-boundary endings or re-annotate
     continuous audio without 10-second splits.
  5. **Long-box readability (`long_boxes_over_5s`).** Report kept boxes `> 5 s`
     and primary-pair band-classified third-species boxes `> 5 s`, flagging
     `unreadable_200ms: true` above 25% on exact counts as fixed in (e).

  The audit cannot distinguish an unlabelled or excluded faint B call from
  silence. That rival stays open regardless of verdict.

- **Reproduction.** With `annotation.csv` and `species.csv` alone in one
  directory outside Git,

  ```sh
  python3 -I experiments/h05_ghats_coverage/coverage.py PATH_TO_S15_FILES
  python3 -m unittest discover -s tests -p test_ghats_coverage.py -v
  ```

  The first command prints the compact JSON report to be saved as
  `experiments/h05_ghats_coverage/reference.json` in stage 2. The frozen revision
  of this plan will be cited in the stage 2 report.

## After scoring

2026-12-29 · Verdicts: thin for anamalai and thin for palani. The report and results are in [README.md](README.md), run with the frozen code in `4d16bdd`.
