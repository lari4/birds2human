# A02 · Does MABI hold enough sites to test H05?

Written on 2026-12-25 before any S08 annotation table was opened. This plan
stays as committed. Later changes go under "After scoring".

- **Status and date.** Data audit, 2026-12-25. It counts opportunities only.
  No B start after an anchor is scored, plotted or tabulated. Nothing from
  S08 has been viewed except the Zenodo file listing, the record description,
  `ReadMe.txt` and `data_dictionary.csv`. From those: DatasetMABI has 477
  ten-minute recordings from 24 sites in 2022, about 20 clear mornings per
  site between 15 May and 7 July, each starting 40 minutes after local
  sunrise. Annotators boxed every vocalization they could recognize and
  could join calls of one species when pauses were shorter than 2 s. Faint
  sounds may be unlabelled. Frequency edges include padding and vary by
  annotator. Times are seconds from file start and frequencies are Hz.
- **Closest result.** [Powdermill](https://doi.org/10.1111/ibi.13192) links
  frequency similarity to reduced song overlap. [A01](../h05_chorus/) defines
  the matching rule on invented rows. No earlier run in this repository used
  S08 recordings, sites or annotations.
- **Claim and rival.** No claim about birds. The question is whether MABI
  alone has enough independent sites with both band conditions to justify
  freezing a behavioral test. A count of site-days could look sufficient
  while resting on a few sites, so sites are counted separately.
- **Data.** S08, Panwar et al., [Zenodo record 20038954](https://zenodo.org/records/20038954),
  version 2 of concept 18041380, CC BY 4.0, open access without sign-in.
  Download `DatasetMABI_Annotations.zip`, `recording_metadata.csv` and
  `species_metadata.csv` and compare each with the MD5 that Zenodo lists.
  Record SHA-256 in the report. No audio, no `DatasetACAD_*`, no
  `DatasetSIMR_*` (it mixes all four parks) and no `site_metadata.csv`
  (coordinates). The two shared tables are filtered while streaming.
  `recording_metadata.csv` keeps rows with `Dataset_ID` DatasetMABI and
  `ParkID` MABI. `species_metadata.csv` keeps the code, bird flag, names and
  `N_DatasetMABI` for rows with a positive `N_DatasetMABI`. Other rows and
  the other count columns are discarded without being counted, printed or
  stored. The importer accepts only archive members and rows that name a MABI
  site and stops on anything else.
- **Prediction clock.** Unchanged from A01. The anchor is the end of a merged
  A bout that covers at least 50% of B's band, with 2 s before it and 1.5 s
  after it inside the file and no B box overlapping the preceding 2 s. The
  other-species condition uses only the last 200 ms before the anchor.
  Controls are the same elapsed time inside another A bout of the same file.
  The code reads no B box that starts at or after an anchor. Definitions:
  - *Recording.* One annotation file. Duration is set to 600 s from the
    dataset description because audio is not downloaded. A box that starts
    before 600 s and ends later is clipped to 600 s. A recording with a box
    starting at or after 600 s is excluded.
  - *Fully annotated.* Listed for DatasetMABI in `recording_metadata.csv`,
    exactly one annotation file in the archive, `Begin File` matching that
    recording, and a third-round annotator recorded. Completeness is the
    authors' statement and is not verified here.
  - *Site and day.* `SiteID` and the `YYYYMMDD` date, read from the file name
    and checked against `recording_metadata.csv`. The same date at two sites
    is one day.
  - *Labels.* Trim and uppercase `Species`. Only codes flagged as birds in
    `species_metadata.csv` can be A or B. All other boxes, including unknown
    and mammal codes, stay in the table under their label and can act as the
    third box. The untimed `Background` column is counted and not used.
  - *Exclusions, in order.* Rows whose view is not a spectrogram view are
    dropped. A row with missing or non-numeric bounds, end not after start,
    or high not above low excludes its whole recording, because an unplaced
    sound can make silence look observed. Exact duplicate boxes are reduced
    to one. Recordings with no box stay in the attrition table and cannot
    contribute. Counts are reported before and after each step.
  - *A bouts.* Within a recording sort A boxes by start. Join a box to the
    running bout when it starts less than 2 s after the bout's latest end,
    overlaps included. The bout runs from the earliest start to the latest
    end. Its band is the lowest low edge to the highest high edge of its
    boxes. B and third-species boxes stay as annotated.
  - *B band.* The median low edge and median high edge, rounded to 1 Hz, of
    isolated B boxes across all kept MABI recordings. A box is isolated when
    no other box of any label overlaps it in time. A species with fewer than
    30 isolated boxes cannot be B. Only frequency edges are used.
- **Split.** MABI is development material. ACAD stays sealed. HBEF and KAWW
  stay reserved. Sites are the independent unit. Days within a site are
  repeated measures. This audit looks at MABI boxes, so any later test on
  MABI is exploratory. A confirmation needs its own reviewed plan.
- **Analysis.** No effect is estimated.
  1. Candidates are the ten bird species found in the most kept recordings.
     Break ties by box count, then code.
  2. Run the A01 audit, as corrected for site counts, on all ordered pairs
     of candidates whose B has a band. Publish the whole grid.
  3. A *supporting site* has at least 5 potential pairs `in_band` and at
     least 5 `out_of_band`. The primary pair has the most supporting sites.
     Break ties by sites with at least one pair in both conditions, then by
     the smaller of the two pair totals, then by codes. This choice uses
     counts and coverage only.
  4. For the primary pair report eligible endings, potential pairs, unique
     sites, days and site-days per condition, sites with both band
     conditions, per-site counts, and the same with the largest site removed.
  No seed is needed. One pair is primary. The grid is descriptive.
- **Failure.** Stop rule for the primary pair, fixed before the data:
  - *Thin.* Fewer than 8 supporting sites, or fewer than 100 potential pairs
    in either band condition. Do not plan a behavioral test of H05 on S08.
    Record the reason and move the first field study to H06.
  - *Adequate.* At least 12 supporting sites and at least 400 potential
    pairs in each band condition, still true without the site that holds
    the most pairs, and no site holding more than 25% of the pairs in
    either condition. With a start rate near 10%, 400 pairs per condition
    give a half-width near 6 percentage points for the difference of
    differences before site clustering, close to the 5-point threshold in
    the project notes.
  - *Marginal.* Anything between. Justifies a power estimate from site
    blocks, not a behavioral test.

  Attempts to break the count:
  1. Leave each site out in turn and recompute supporting sites and totals.
  2. Move B's band above the 16 kHz Nyquist limit. Eligible endings and
     pairs must both be zero.
  3. Shift every third-species box by 300 s within its recording, wrapping
     at 600 s and splitting boxes that cross the wrap. A and B boxes stay.
     If `in_band` or `out_of_band` eligible endings change by more than 25%,
     report that A endings and other boxes are coupled in fine time, by
     birds or by annotators, and that a later test must model it.

  The audit cannot tell an unlabelled B from a silent one. That stays open
  whatever the verdict.
- **Reproduction.** With the three files in one directory outside Git,

  ```sh
  python3 -I experiments/h05_mabi_coverage/coverage.py PATH_TO_S08_FILES
  python3 -m unittest discover -s tests -p test_mabi_coverage.py -v
  ```

  The first command prints the compact report stored as `reference.json`.
  The frozen revision of this plan is cited in the README report.

## After scoring

Append the dated report, deviations and code revision here or link the
README. Keep the plan above intact.

2026-12-25 · The report, the deviations and the corrections after review are
in [README.md](README.md). The first run used the code in `674c337`.
