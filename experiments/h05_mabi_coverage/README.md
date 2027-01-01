# A02 · MABI coverage for H05

Does MABI alone hold enough independent sites with both band conditions to
justify a behavioral test of [H05](../../theories/current/h05.md)? Under the
rule frozen in [PLAN.md](PLAN.md), no. The best species pair has 2 of 24
sites with five potential pairs in both band conditions and 19 out-of-band
pairs in total. The stop rule reads **thin**.

This is a count of opportunities in real annotations. No B start after an
anchor was scored, plotted or tabulated. It makes no claim about birds.

Report dated 2026-12-25. Plan frozen in
[`fb336f8`](https://github.com/lari4/birds2human/blob/fb336f855dcac67548cdda191bfeecdbfcec00ea/experiments/h05_mabi_coverage/PLAN.md),
committed and pushed before any annotation table was downloaded.

## Run it

Place the three files below in one directory outside Git. Nothing here
downloads them.

```sh
python3 -I experiments/h05_mabi_coverage/coverage.py PATH_TO_S08_FILES
python3 scripts/reproduce.py --s08-dir PATH_TO_S08_FILES
python3 -m unittest discover -s tests -p test_mabi_coverage.py -v
python3 -I experiments/h05_mabi_coverage/convert.py PATH_TO_S08_FILES/DatasetMABI_Annotations.zip PATH_TO_S08_FILES/recording_metadata.csv --a OVEN > PATH_OUTSIDE_GIT/mabi_oven.csv
```

The first command takes about 40 s and prints [reference.json](reference.json).
The second compares a fresh run with that file. The last writes every
normalized MABI box, the CSV that [the A01 audit](../h05_chorus/) reads. That
is row-level data. Send it to a file outside Git, as shown, or under `data/`,
which Git ignores. Git also ignores the three input files by name. `-I` keeps
Python from importing anything that sits beside the data.

## Source and seal

S08, Panwar, Cummings, Martinson, Lutz, ter Hofstede, Weed, Ayres and Symes,
[Zenodo record 20038954](https://zenodo.org/records/20038954), version 2 of
concept 18041380, CC BY 4.0, open without sign-in. Each file matched the MD5
that Zenodo lists.

| File | Bytes | SHA-256 |
| --- | ---: | --- |
| `DatasetMABI_Annotations.zip` | 2,490,173 | `0ee28c734691f3db8fac01e7affcd6f316822d03e6afb62a5477ff7e2391dcc7` |
| `recording_metadata.csv` | 242,869 | `805b890cf43956e0cbbc83e02c8c51c718b4fc314c49157d8bc8ee3f89a46c37` |
| `species_metadata.csv` | 6,687 | `0c2f5e5d2943da387bea343d15c300f822851b771e8a221a5619089da13de999` |
| `ReadMe.txt` | 6,588 | `51aeb0c3a22cf983cde72bacaaf0eed335de6206d2e5840b0315f32d885783b4` |
| `data_dictionary.csv` | 4,397 | `8245276f44b3d13ea87d689285e65877876062ac6b46e6f76e79b5120572e3bf` |

`DatasetMABI_Annotations.zip` is the only archive that was opened. Not
downloaded: every `DatasetACAD_*` file, both `DatasetSIMR_*` files, which mix
all four parks, `site_metadata.csv`, which holds coordinates, and all audio.
The authors' code repository was not read.

The two metadata tables cover every park. The reader keeps rows whose
`Dataset_ID` is DatasetMABI and the species rows with a positive
`N_DatasetMABI`. It skips the rest without printing, counting or storing
them and never reads the count columns of the other datasets. The archive
name is not the guard. Each member must sit in `DatasetMABI/` and name a
`MABI` site, each row must name its own recording, and each recording must
appear in the listing as DatasetMABI in park MABI with the same item number,
site and date. Anything else stops the import. Tests cover each guard.

Only code, the plan, synthetic fixtures and counts are in Git. The counts
carry the public site labels and no coordinates.

## What was observable

| Check | Found |
| --- | --- |
| Recordings | 477 listed, 477 tables, one per site and day. All from 2022. |
| Sites and days | 24 sites, 24 dates, 15 to 21 recordings per site. Most sites share the same dates. |
| Annotation rounds | All three recorded for every recording. |
| Rows | 95,205, all in a spectrogram view. No exact duplicate boxes. |
| Time | Seconds from file start. The latest box ends at 600.000 s. Audio length was not measured. |
| Frequency | Hz. The dictionary says edges include padding and are not true limits. |
| Labels | 82, all in the species list. 77 are birds. 3 needed trimming. |
| Label counts | 81 match `N_DatasetMABI`. BCCH has 2,539 boxes against 2,535 listed. |
| Other labels | 886 kept boxes are unknown or mammal sounds. They can act as the third box. |
| `Background` | 1,195 rows carry an untimed note. Not used. |
| Joined calls | 12,280 same-label gaps under 2 s and 2,176 same-label overlaps remain, so the 2 s rule was optional in practice. |
| Long boxes | 2,923 kept boxes exceed 30 s. 2,665 of them are REVI. Such a box does not show sound in any given 200 ms. |

The record description states 104 sites while its per-park counts sum to
100, and gives 25 sites for the park MABI and 24 for DatasetMABI. This
import finds 24 site labels in DatasetMABI. The difference was not
resolved, because that needs the tables of other parks.

Attrition: 477 recordings and 95,205 rows. One recording with 238 rows is
excluded because one box has a high edge that is not above its low edge.
`reference.json` counts each cause apart under `attrition`:
`excluding_rows_high_not_above_low` is 1 and the other six
`excluding_rows_*` counts are 0. No row was dropped for its view, no box was
clipped, no recording was empty and none lacked a third-round annotator.
Each of those is reported as 0. 476 recordings and 94,967 boxes remain.

## Species and bands

The ten bird species in the most kept recordings, with B bands from boxes
that no other box overlaps in time:

| Species | Recordings | Boxes | Isolated boxes | Band, Hz |
| --- | ---: | ---: | ---: | --- |
| OVEN | 449 | 18,051 | 2,660 | 1822–8288 |
| REVI | 381 | 3,542 | 141 | 1501–5772 |
| AMCR | 258 | 3,544 | 384 | 0–2540 |
| EAWP | 256 | 8,005 | 1,397 | 2133–5888 |
| BTNW | 256 | 6,133 | 938 | 2878–7486 |
| BTBW | 232 | 5,061 | 612 | 2498–7622 |
| BLJA | 165 | 1,777 | 279 | 505–5195 |
| BLBW | 162 | 2,640 | 308 | 4964–10133 |
| BCCH | 159 | 2,539 | 350 | 2193–5333 |
| SCTA | 158 | 2,969 | 434 | 1235–4964 |

All 90 ordered pairs were audited. The grid is in `reference.json`.

- No pair reaches 100 potential pairs in both band conditions. The best
  smaller total is 21, for OVEN and BLBW with 21 in band and 221 out.
- No pair has more than 2 supporting sites. Six pairs have any, all with
  OVEN as A.
- The frozen rule selects **A = OVEN, B = SCTA**, band 1235–4964 Hz.

## Counts for OVEN and SCTA

| | `in_band` | `out_of_band` | `none` |
| --- | ---: | ---: | ---: |
| Eligible endings | 6,135 | 201 | 3,716 |
| Sites, days, site-days with endings | 24, 24, 433 | 23, 19, 85 | 24, 23, 341 |
| Potential pairs | 1,163 | 19 | 819 |
| Sites, days, site-days with pairs | 24, 23, 243 | 8, 8, 11 | 23, 22, 171 |

- Both band conditions occur at 23 sites, on 19 days and at 85 site-days by
  endings, and at 8 sites, on 8 days and at 11 site-days by pairs. A day
  counts when both occur on that date, at one site or at two.
- Supporting sites, with at least five pairs in each band condition: 2,
  MABI1101 and MABI1108. By endings alone 14 sites have five in each.
- One site holds 6 of the 19 out-of-band pairs. Per-site counts are in
  `reference.json`.
- Without MABI1104, the site with the most pairs, 2 supporting sites remain.

The same audit, pair and band on the recordings of the other 23 sites:

| Without MABI1104 | `in_band` | `out_of_band` | `none` |
| --- | ---: | ---: | ---: |
| Eligible endings | 5,586 | 198 | 3,695 |
| Sites, days, site-days with endings | 23, 24, 412 | 22, 19, 83 | 23, 23, 328 |
| Potential pairs | 975 | 19 | 818 |
| Sites, days, site-days with pairs | 23, 23, 224 | 8, 8, 11 | 22, 22, 170 |

Both band conditions then occur at 22 sites, on 19 days and at 83 site-days
by endings, and at 8 sites, on 8 days and at 11 site-days by pairs. MABI1104
holds none of the 19 out-of-band pairs.

Where the endings go: 13,803 merged OVEN bouts, 13,783 cover half of the
band, 13,644 leave room inside the recording, 13,058 have no SCTA box in the
last 2 s. Of those, 2,670 have several other boxes in the last 200 ms and
336 have one box with partial overlap. The rest are the eligible endings
above. This funnel is computed apart from the audit and agrees with it.

## Attempts to break the count

1. **Leave one site out.** Supporting sites stay at 1 or 2. Out-of-band
   pairs range from 13 to 19. The verdict does not depend on one site.
2. **Band above the Nyquist limit.** 0 eligible endings and 0 pairs, as
   required.
3. **Third-species boxes shifted by 300 s.** In-band endings fall from 6,135
   to 5,849, a change of 4.7%. Out-of-band endings fall from 201 to 126, a
   change of 37%, past the 25% line set in the plan. OVEN endings meet a lone
   out-of-band box more often than the shifted table gives. One shift cannot
   tell coupling within seconds from shared activity over minutes, and 201
   endings is a small base. A later test has to model this. The plan fixed a
   firmer reading for this case. It is quoted under the deviations.

## Stop rule

**Thin.** Both conditions of the rule fail: 2 supporting sites against 8, and
19 out-of-band pairs against 100. The plan fixes the consequence: "Do not
plan a behavioral test of H05 on S08. Record the reason and move the first
field study to H06." The reason is recorded here and in the
[log](../../LOG.md). The first field study moves to
[H06](../../theories/current/h06.md).

The thresholds were fixed before the data and remain judgment calls. The
counts were made with the A01 rule, these band limits and MABI. The
consequence above is not limited to that design. The counts say nothing
about ACAD and nothing about whether birds wait for a free band.

## Deviations from the plan

- Added after the first run: the `primary_funnel` and `observed` blocks.
  `primary_funnel` follows each OVEN bout and uses only boxes that start
  before the bout ends. `observed` has no anchor. It summarizes every kept
  box of every label, wherever it sits in a recording, and its label counts
  cover every spectrogram row read, the excluded recording included. Neither
  block relates a B box to an A ending.
- The code also excludes a recording for a row with a wrong field count, an
  empty label, or a negative or non-finite bound. None occurred. The three
  counts are 0 in `reference.json`.
- A listed recording without a table would count as attrition under
  `missing_tables`, which is 0. A table without a listing stops the run.
  Neither occurred.
- Structure checks ran in one-off scripts first. The counts above come from
  `reference.json`. These facts do not: the year, the first two annotation
  rounds, the shared dates, the file sizes, the MD5 match and the checksums
  of `ReadMe.txt` and `data_dictionary.csv`. They come from those scripts and
  from the download step. The checksums of the three inputs are pinned in
  `coverage.py`.
- 2026-12-25, after review. **Shift control.** The plan fixed the reading
  before the data: if eligible endings change by more than 25%, "report that
  A endings and other boxes are coupled in fine time, by birds or by
  annotators, and that a later test must model it." Out-of-band endings
  changed by 37%, so that reading is triggered, and `reference.json` records
  `"coupled": true`. This report words it more cautiously than the plan. The
  control is one shift of 300 s on 201 endings. It breaks alignment within
  seconds and alignment over minutes alike, so it cannot tell the two apart.
  The caution was added after the result was seen. The requirement that a
  later test must model the coupling stands as frozen.
- 2026-12-25, after review. **Step 4.** The plan asks for unique sites, days
  and site-days per condition "and the same with the largest site removed".
  The first report gave only totals and supporting sites for the reduced
  set. The script now runs the same audit on the recordings of the other 23
  sites and stores the result in `without_largest_site`.
- **A suggestion, not a next step.** The first report closed with a "cheapest
  next step for H05": a design note, with no new data, on whether the
  out-of-band condition can be defined from energy in the MABI audio instead
  of box edges, or whether controls can be matched without a longer A bout
  in the same file, followed by a new frozen plan on MABI. The frozen rule
  excludes planning a behavioral test of H05 on S08, and MABI is part of
  S08. Taking the idea up would relax the stop rule after the result was
  seen. It needs a new reviewed plan and the maintainer's approval.

## Corrections after review

All dated 2026-12-25. No count in the first `reference.json` changed. The
pair, the band and the verdict are the same.

- **Stop rule.** The first report said "As the plan states, do not plan a
  behavioral test of H05 on S08 with this design". The words "with this
  design" are not in the plan. The rule is now quoted as frozen. The log and
  the H05 card carried the same narrowing and were corrected with it.
- **Next step.** The redesign on MABI is no longer presented as the next
  step. It is listed above as a suggestion.
- **`observed`.** The first report said of `primary_funnel` and `observed`
  that "Both describe boxes before an anchor." That was wrong for
  `observed`. The description above replaces it.
- **Step 4.** `without_largest_site` gained `eligible_units`, `paired_units`
  and `both_bands`.
- **Days with both bands.** The A01 audit began to count days in
  `both_bands` after this report. The two `both_bands` blocks here gained
  `days` for endings and for pairs when the script was rerun on it, and the
  sentences on both band conditions now give them.
- **Exclusion cause.** The first output held only `malformed_recordings`, so
  the stated cause could not be checked from it. `attrition` gained one
  `excluding_rows_*` count for each of the seven causes, and explicit zeros
  for `other_view`, `clipped`, `empty_recordings` and `no_third_round`. A row
  can carry more than one cause. The counts confirm the cause given in the
  first report.
- **Shift control.** The deviation entry above was missing.
- **One-off facts.** The first report named three facts that are not in
  `reference.json`. The list above adds the file sizes, the MD5 match and the
  two checksums.
- **Tests.** "Tests cover each guard" did not hold for the listed date and
  item number. Tests now alter each alone. Added with them: one case per
  exclusion cause, stop-rule cases that only the 400-pair minimum decides,
  and a run of the whole script on invented boxes that checks the order of
  the pair selection, the choice of the largest site and both controls.
- **Converter command.** It now shows where the row-level output goes, and
  Git ignores the two metadata tables by name.
- **The 25% lines.** Added after the review, the same day. The script
  compared ratios already rounded to three places: `largest_site_share`
  for the stop rule and `eligible_change` for the shift control. A value
  between 25% and 25.05% would have counted as not above 25%. Both
  comparisons now use the counts. Neither case occurred here. The largest
  site holds 31.6% of the out-of-band pairs and 16.2% of the in-band
  pairs, the shift changed endings by 4.7% and 37.3%, and the verdict was
  decided before the share is read. `reference.json` is unchanged.

## Limits and next step

- **Strongest rival for any later test.** Annotators boxed what they could
  recognize. A missing B box is not silence, and a loud A or third species
  can hide a faint B. No count here addresses that.
- Out-of-band opportunities are scarce partly by construction. Bands taken
  from padded boxes are 2.5 to 6.5 kHz wide, and the out-of-band condition
  allows 10% overlap.
- A long box counts as present in the last 200 ms whatever happened inside
  it. How many in-band endings rest on such boxes was not measured.
- Sites share dates, so days are not independent across sites.
- MABI boxes have now been inspected. Any later test on MABI is exploratory.

Next step under the frozen rule: none for H05 on S08. The first field study
moves to H06. The paragraph marked "Start here" in the [log](../../LOG.md)
says where to begin.
