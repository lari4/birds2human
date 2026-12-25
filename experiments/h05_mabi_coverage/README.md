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
python3 -I experiments/h05_mabi_coverage/convert.py PATH/DatasetMABI_Annotations.zip PATH/recording_metadata.csv --a OVEN
```

The first command takes about 40 s and prints [reference.json](reference.json).
The second compares a fresh run with that file. The last writes the
normalized CSV that [the A01 audit](../h05_chorus/) reads. `-I` keeps Python
from importing anything that sits beside the data.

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
appear in the listing as DatasetMABI in park MABI with the same site and
date. Anything else stops the import. Tests cover each guard.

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
No row was dropped for its view, no box was clipped, no recording was
empty. 476 recordings and 94,967 boxes remain.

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

- Both band conditions occur at 23 sites and 85 site-days by endings, and
  at 8 sites and 11 site-days by pairs.
- Supporting sites, with at least five pairs in each band condition: 2,
  MABI1101 and MABI1108. By endings alone 14 sites have five in each.
- One site holds 6 of the 19 out-of-band pairs. Per-site counts are in
  `reference.json`.
- Without MABI1104, the site with the most pairs: 975 in-band and 19
  out-of-band pairs, 2 supporting sites.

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
   endings is a small base. A later test has to model this.

## Stop rule

**Thin.** Both conditions of the rule fail: 2 supporting sites against 8, and
19 out-of-band pairs against 100. As the plan states, do not plan a
behavioral test of H05 on S08 with this design, and move the first field
study to [H06](../../theories/current/h06.md).

The thresholds were fixed before the data and remain judgment calls. The
verdict holds for the A01 rule, these band limits and MABI. It says nothing
about ACAD and nothing about whether birds wait for a free band.

## Deviations from the plan

- Added after the first run: the `primary_funnel` and `observed` blocks.
  Both describe boxes before an anchor.
- The code also excludes a recording for a row with a wrong field count or
  an empty label. Neither occurred.
- A listed recording without a table would count as attrition. A table
  without a listing stops the run. Neither occurred.
- Structure checks ran in one-off scripts first. The numbers above come from
  `reference.json`. Three facts in the table come only from those scripts:
  the year, the first two annotation rounds and the shared dates.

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

Cheapest next step for H05: write a design note, with no new data, on
whether the out-of-band condition can be defined from energy in the MABI
audio instead of box edges, or whether controls can be matched without a
longer A bout in the same file, so that the 201 out-of-band endings become
usable. Either needs a new frozen plan and stays on MABI.
