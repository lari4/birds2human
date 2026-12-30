# A07 · Western Ghats coverage for H05

Does either Western Ghats project in S15, taken alone and never pooled, hold
enough independent sites with both band conditions to justify planning a
behavioral test of [H05](../../theories/current/h05.md)? Under the rule frozen
in [PLAN.md](PLAN.md), **no** for both projects:

- **Anamalai (`anamalai`): thin.** Across 44 sites (`002`–`045`), 59 days and
  755 kept recordings, 0 of 90 candidate species pairs have even one site with
  a potential pair in both band conditions (and 0 pairs have positive potential
  pairs in both conditions). Eligible endings do occur in both conditions for 7
  pairs; none of them keeps a matched control in both. The alphabetical tie-break selects `crbsun2` and
  `grewar3`, with **0** supporting sites, **0** `in_band` pairs and **3**
  `out_of_band` pairs.
- **Palani (`palani`): thin.** All 283 kept recordings carry a single site
  token (`001`) across 7 days. Across 90 candidate pairs, only `gyhcaf1` and
  `lblwar1` have potential pairs in both band conditions on any site, with **0**
  supporting sites, **1** `in_band` pair and **2** `out_of_band` pairs. Eligible
  endings occur in both conditions for 16 pairs, all on site `001`.

Both verdicts trigger the frozen stop rule: **"Do not plan a behavioral test of
H05 on this S15 project."**

This is a count of opportunities in existing annotations. No B start at or
after an anchor was scored, plotted or tabulated. It makes no claim about bird
behavior.

Report dated 2026-12-29. Plan and script frozen in commit
[`4d16bdd`](https://github.com/lari4/birds2human/blob/4d16bdd/experiments/h05_ghats_coverage/PLAN.md)
on branch `h05/ghats-coverage`, pushed to GitHub at `2026-12-29T17:56Z`. The
plan was drafted by agy (Gemini) without data; before the freeze the
maintainer's reviewer changed the frequency-unit rule and added the limit on
recordings shorter than 240 s. No row had been read by anyone at that point.
`annotation.csv` was downloaded at `2026-12-29T17:57:00Z` after the push, and
`species.csv` at `2026-12-29T18:53:50Z`, both from Zenodo record 16881041
without sign-in. Both download times come from the maintainer's machine and the
push time is GitHub's; no one outside witnessed the order. No other file of the
record was downloaded.

## Run it

Place only `annotation.csv` and `species.csv` in an empty directory outside
Git. Nothing here downloads them. `coverage.py` checks both MD5 digests and
refuses to run if any other file sits in the directory.

```sh
python3 -I experiments/h05_ghats_coverage/coverage.py PATH_TO_S15_FILES
python3 scripts/reproduce.py --s15-dir PATH_TO_S15_FILES
python3 -m unittest discover -s tests -p test_ghats_coverage.py -v
python3 -I experiments/h05_ghats_coverage/post_hoc.py PATH_TO_S15_FILES
```

The first command prints [reference.json](reference.json) (confirmed
byte-identical on a second run). The second compares a fresh run with that
file. `-I` keeps Python from importing anything beside the data.

## Source and inputs

S15: Ramesh, Kahl, Joshi, Srivathsa, Anand, Arvind, CP, Sawant, V and Klinck
(2025), *A collection of fully-annotated soundscape recordings from the Western
Ghats in India*,
[Zenodo record 16881041](https://doi.org/10.5281/zenodo.16881041) (concept
`10.5281/zenodo.16881040`, version index 0, published 2025-08-15), CC BY 4.0,
open without sign-in.

| File | Bytes | MD5 | SHA-256 |
| --- | ---: | --- | --- |
| `annotation.csv` | 1,900,854 | `182546495037a4d4fe4c88323a15c32b` | `32b69e28270bad267ac35af6f11e2cb41c464677e5277b7f8790b5d517e1845b` |
| `species.csv` | 5,499 | `36ee4fc9fea4c32dc11be987d7b6c030` | `88384c9a4bda39a10e1d73ac526c865e684946c00e9c47c1cde0a459fd4ea5db` |

Not downloaded or opened: `recording_location.txt` (UTM coordinates),
`description.pdf`, `soundscape_data.zip` and `unlabeled_soundscape_data.zip`
(4,800 unlabeled recordings). Only code, the plan, synthetic fixtures and
aggregate counts are in Git.

## Description versus table

Headers read:
- `annotation.csv`: `Filename`, `Start Time (s)`, `End Time (s)`,
  `Low Freq (Hz)`, `High Freq (Hz)`, `Species eBird Code`.
- `species.csv`: `Species eBird Code`, `Scientific Name`, `Common Name`.

| Topic | Zenodo description | Observed in `reference.json` |
| --- | --- | --- |
| Totals before attrition | 1,115 recordings, 30,324 bounding boxes | Exact match: 1,115 recordings seen, 30,324 rows. |
| Frequency unit | Kilohertz (`kHz`) | **Hertz (`hz`)** in both header (`Low Freq (Hz)`, `High Freq (Hz)`) and values. The description is wrong about the unit; per the frozen rule, values were read directly as Hz. |
| Filename grammar and site tokens | Example `WGH_0106_001_20181201_072000.flac`, glossed as `"site S01"` | All 1,038 kept filenames match `WGH_<seq>_<site>_<YYYYMMDD>_<HHMMSS>.flac` with bare 3-digit site tokens (`002`–`045` in Anamalai, `001` in Palani), matching the example and contradicting `"S01"`. |
| Site counts | Palani: 11 ARUs (9 SM4, 2 SM2); Anamalai: "various forest sites" | **Anamalai**: 44 site tokens (`002`–`045`), 59 days, 272 site-days, 755 kept recordings. **Palani**: **1 site token (`001`)**, 7 days, 7 site-days, 283 kept recordings (`exceeds_11_arus: false`). |
| Recording durations | 4–5 minutes (240–300 s), resampled to 32 kHz FLAC | Anamalai latest box end `240.0` s (`0/755` past 240 s; max-end quantiles: min `3.300`, p25 `116.100`, median `186.600`, p75 `232.250`, p90 `239.200`, p95 `239.700`, max `240.000` s). Palani latest box end `300.0` s (`181/283` past 240 s; min `2.400`, p25 `197.300`, median `281.100`, p75 `297.800`, p90 `299.100`, p95 `299.700`, max `300.000` s). `recordings_empty_in_usable_span`: 0 in both. |
| 10 s clip segmentation | Annotated in 10-second clips; no merge rule stated | Boxes are short (Anamalai median `0.500` s, p95 `2.100` s, max `10.000` s; Palani median `0.800` s, p95 `1.700` s, max `12.000` s), but **3** kept boxes in Palani exceed 10 s. |
| Species labels | 116 bird species (2021 Clements eBird codes) | Anamalai: 108 labels, all in `species.csv` (0 unrecognised boxes). Palani: 15 labels — 14 in `species.csv` plus `????` (20 boxes, kept as third-species boxes only). |
| Above 16 kHz Nyquist | 32 kHz resampled audio (16 kHz Nyquist) | 0 boxes with `high_hz > 16000` in either project. |

### Attrition across `annotation.csv`

Before project assignment, **77 of 1,115 recordings (6.9%, 4,792 rows)** were
excluded as malformed and **22** exact duplicate boxes were collapsed, leaving
**1,038 kept recordings** and **25,510 kept boxes** (755 recordings and 15,245
boxes in Anamalai; 283 recordings and 10,265 boxes in Palani):

| Attrition counter | Count |
| --- | ---: |
| `rows` | 30,324 |
| `recordings_seen` | 1,115 |
| `malformed_recordings` | 77 |
| `rows_in_malformed_recordings` | 4,792 |
| `excluding_rows_end_not_after_start` | 761 |
| `excluding_rows_high_not_above_low` | 3 |
| `excluding_rows_wrong_field_count` | 0 |
| `excluding_rows_missing_or_non_numeric_bounds` | 0 |
| `excluding_rows_negative_or_non_finite_bounds` | 0 |
| `excluding_rows_empty_label` | 0 |
| `excluding_rows_start_at_or_after_300s` | 0 |
| `clipped_at_300s` | 0 |
| `duplicate` | 22 |
| `label_normalized` | 0 |
| `kept_recordings` | 1,038 |
| `kept_boxes` | 25,510 |

Malformed recordings are dropped before filename parsing and project
assignment, so the frozen script does not report how those 77 split between the
projects. A recount after the report does: see
[Checks after the report](#checks-after-the-report).

### Box durations and same-label gaps

| Metric | Anamalai | Palani |
| --- | ---: | ---: |
| Kept boxes | 15,245 | 10,265 |
| Duration min / p25 / median / p75 / p90 / p95 / max (s) | 0.100 / 0.300 / 0.500 / 0.900 / 1.500 / 2.100 / 10.000 | 0.100 / 0.700 / 0.800 / 1.000 / 1.200 / 1.700 / 12.000 |
| Kept boxes `> 2 s` / `> 5 s` / `> 10 s` | 796 / 105 (0.69%) / 0 | 210 / 6 (0.06%) / 3 |
| Top label `> 5 s` | `grtdro1` (13) | `????` (4) |
| Same-label consecutive pairs | 14,018 | 9,715 |
| Same-label overlapping / gap `< 2 s` / gap `>= 2 s` | 55 / 7,136 / 6,827 | 43 / 3,250 / 6,422 |
| Nonnegative gap count and median (p25–p75, max) (s) | 13,963; 1.900 (0.800–3.900, max 189.800) | 9,672; 3.000 (1.500–5.700, max 265.100) |

## Anamalai (`anamalai`)

755 kept recordings, 15,245 kept boxes, 44 sites (`002`–`045`, 7 to 32
recordings and 3 to 10 days per site), 59 dates, 272 site-days, 108 bird
species. Usable span `[0, 240]` s.

### Candidates and B bands

The ten bird species in the most kept recordings, with B bands from isolated
boxes (no other box overlapping in time):

| Species | Recordings | Boxes | Isolated boxes | Band, Hz |
| --- | ---: | ---: | ---: | --- |
| `mawthr1` | 97 | 1,171 | 1,072 | 5263–5754 |
| `whcbar1` | 55 | 1,583 | 1,432 | 883–1472 |
| `sohmyn1` | 51 | 457 | 449 | 2319–5174 |
| `vehpar1` | 51 | 237 | 216 | 5843–8297 |
| `insbab1` | 42 | 389 | 353 | 669–1382 |
| `lblwar1` | 41 | 674 | 658 | 3524–6252 |
| `indwhe1` | 39 | 273 | 252 | 3122–4371 |
| `crbsun2` | 38 | 975 | 888 | 4505–8074 |
| `inbrob1` | 37 | 212 | 200 | 4907–5843 |
| `grewar3` | 32 | 303 | 298 | 3524–8029 |

All 90 ordered pairs were audited (full grid in `reference.json`).

- **0 of 90 pairs** have any supporting site (`>= 5` pairs in both band
  conditions).
- **0 of 90 pairs** have even a single site with at least one pair in both band
  conditions (`sites_with_both_bands = 0`), and **0 of 90 pairs** have positive
  pair counts in both band conditions (`min(pairs_in_band, pairs_out_of_band) =
  0` for all 90). Across all 90 pairs, the maximum `pairs_in_band` is 1 (six
  pairs with `grewar3` as A) and the maximum `pairs_out_of_band` is 3
  (`crbsun2` -> `grewar3` and `crbsun2` -> `inbrob1`).
- Because every pair ties at `(0, 0, 0)`, the frozen alphabetical tie-breaker
  selects **A = `crbsun2`, B = `grewar3`**, band 3524–8029 Hz.

### Counts for `crbsun2` and `grewar3`

| | `in_band` | `out_of_band` | `none` |
| --- | ---: | ---: | ---: |
| Eligible endings | 0 | 14 | 206 |
| Sites, days, site-days with endings | 0, 0, 0 | 6, 6, 7 | 15, 19, 24 |
| Potential pairs | 0 | 3 | 67 |
| Sites, days, site-days with pairs | 0, 0, 0 | 2, 3, 3 | 12, 14, 16 |

- Both band conditions occur at **0** sites, **0** days and **0** site-days by
  endings and by pairs. Supporting sites: **0** of 44.
- Largest site share on exact counts: `in_band` is undefined (`0/0`); for
  `out_of_band`, site `003` holds **2 of 3** pairs (`66.7%`, `4 × 2 = 8 > 3`,
  above the 25% cap), and site `024` holds the remaining 1 of 3.
- Without site `003` (the remaining 43 sites):

| Without site `003` | `in_band` | `out_of_band` | `none` |
| --- | ---: | ---: | ---: |
| Eligible endings | 0 | 11 | 166 |
| Sites, days, site-days with endings | 0, 0, 0 | 5, 4, 5 | 14, 17, 20 |
| Potential pairs | 0 | 1 | 56 |
| Sites, days, site-days with pairs | 0, 0, 0 | 1, 1, 1 | 11, 12, 13 |

Both band conditions remain at 0 sites, 0 days and 0 site-days; supporting
sites stay 0; site `024` holds `1/1` (`100%`) of the remaining `out_of_band`
pairs.

Where the endings go (`primary_funnel`, computed independently and matching the
audit): 232 merged `crbsun2` bouts, 229 cover half of `grewar3`'s band, 224 sit
inside recording margins (`2.0 <= end <= 238.5` s), 224 have no `grewar3` box
in the last 2 s. Of those 224, 2 are dropped for several other boxes in the last
200 ms and 2 for partial overlap, leaving 220 eligible endings: **206 `none`
(93.6% of eligible endings, 92.0% of the 224)**, **14 `out_of_band`** and **0
`in_band`**.

## Palani (`palani`)

283 kept recordings, 10,265 kept boxes, **1 site (`001`)**, 7 dates, 7
site-days, 14 bird species (plus 20 `????` boxes). Usable span `[0, 240]` s.

### Candidates and B bands

| Species | Recordings | Boxes | Isolated boxes | Band, Hz |
| --- | ---: | ---: | ---: | --- |
| `gyhcaf1` | 141 | 4,262 | 3,780 | 2966–4866 |
| `rewbul` | 136 | 3,515 | 3,231 | 1965–4188 |
| `barfly1` | 85 | 696 | 630 | 3797–7433 |
| `kerlau2` | 63 | 285 | 213 | 1165–2389 |
| `lblwar1` | 31 | 298 | 292 | 3500–6241 |
| `grewar3` | 19 | 373 | 274 | 3416–8030 |
| `grejun2` | 15 | 164 | 108 | 822–1768 |
| `insbab1` | 13 | 210 | 158 | 602–1233 |
| `whbsho3` | 13 | 54 | 52 | 2130–7259 |
| `sqtbul1` | 11 | 203 | 188 | 2205–5370 |

All 90 ordered pairs were audited (full grid in `reference.json`).

- **0 of 90 pairs** have any supporting site (and with 1 site in the project,
  supporting sites could never reach 8).
- Exactly **1 of 90 pairs** has a site with pairs in both band conditions:
  **A = `gyhcaf1`, B = `lblwar1`**, band 3500–6241 Hz (1 `in_band` pair, 2
  `out_of_band` pairs; the largest single-band count in the grid is 4
  `out_of_band` pairs for `rewbul` -> `kerlau2` with 0 `in_band`).

### Counts for `gyhcaf1` and `lblwar1`

| | `in_band` | `out_of_band` | `none` |
| --- | ---: | ---: | ---: |
| Eligible endings | 19 | 56 | 1,261 |
| Sites, days, site-days with endings | 1, 4, 4 | 1, 5, 5 | 1, 7, 7 |
| Potential pairs | 1 | 2 | 228 |
| Sites, days, site-days with pairs | 1, 1, 1 | 1, 2, 2 | 1, 5, 5 |

- Both band conditions occur at **1** site (`001`), **4** days and **4**
  site-days by endings, and at **1** site, **1** day and **1** site-day by
  pairs. Supporting sites: **0** of 1.
- Largest site share on exact counts: site `001` holds **1 of 1** (`100%`,
  `4 × 1 = 4 > 1`) of `in_band` pairs and **2 of 2** (`100%`, `4 × 2 = 8 > 2`)
  of `out_of_band` pairs.
- Without site `001`: **0** sites, **0** recordings, **0** endings and **0**
  pairs remain across all conditions.

Where the endings go (`primary_funnel`, agreeing with the audit): 2,463 merged
`gyhcaf1` bouts, 1,378 cover half of `lblwar1`'s band, 1,350 sit inside
recording margins, 1,349 have no `lblwar1` box in the last 2 s. Of those 1,349,
3 are dropped for several other boxes in the last 200 ms and 10 for partial
overlap, leaving 1,336 eligible endings: **1,261 `none` (94.4% of eligible
endings, 93.5% of the 1,349)**, **56 `out_of_band`** and **19 `in_band`**.

## Controls and sensitivity checks

| Control | Anamalai (`crbsun2` -> `grewar3`) | Palani (`gyhcaf1` -> `lblwar1`) |
| --- | --- | --- |
| Leave one site out | Supporting sites `[0, 0]`; `pairs_in_band` `[0, 0]`; `pairs_out_of_band` `[1, 3]` | Supporting sites `[0, 0]`; `pairs_in_band` `[0, 0]`; `pairs_out_of_band` `[0, 0]` |
| Band above Nyquist (`+16 kHz`) | 0 eligible endings, 0 potential pairs (and 0 boxes `> 16 kHz`) | 0 eligible endings, 0 potential pairs (and 0 boxes `> 16 kHz`) |
| Third-species shift (`120 s`) | `in_band`: 0 -> 0 (`null`, 0 pairs); `out_of_band`: 14 -> 8 (`-42.9%`, 0 pairs); `none`: 206 -> 209 (69 pairs); **`coupled: true`** (`4 × 6 = 24 > 14`) | `in_band`: 19 -> 38 (`+100.0%`, 1 pair); `out_of_band`: 56 -> 64 (`+14.3%`, 8 pairs); `none`: 1,261 -> 1,221 (220 pairs); **`coupled: true`** (`4 × 19 = 76 > 19`) |
| Clip boundary (`10 s`) | A bouts in margins: 227 (`6` exact 10 s, `13` within 0.1 s). Eligible exact 10 s: `in_band` `0/0` (`null`), `out_of_band` `0/14` (`0.0%`), `none` `6/206`. Within 0.1 s: `in_band` `0/0`, `out_of_band` `0/14` (`0.0%`), `none` `13/206`. Flags: **`artifact_exact_10s: false`**, **`artifact_within_0_1s: false`** | A bouts in margins: 2,423 (`20` exact 10 s, `66` within 0.1 s). Eligible exact 10 s: `in_band` `0/19` (`0.0%`), `out_of_band` `0/56` (`0.0%`), `none` `12/1,261`. Within 0.1 s: `in_band` `1/19` (`5.26%`), `out_of_band` `1/56` (`1.79%`), `none` `39/1,261`. Flags: **`artifact_exact_10s: false`**, **`artifact_within_0_1s: false`** |
| Long boxes (`> 5 s`) | Project: `105 / 15,245` (`0.69%`, top `grtdro1` 13). Primary C `> 5 s`: `in_band` `0/0` (`null`), `out_of_band` `0/14` (`0.0%`). **`unreadable_200ms: false`** | Project: `6 / 10,265` (`0.06%`, top `????` 4). Primary C `> 5 s`: `in_band` `0/19` (`0.0%`), `out_of_band` `0/56` (`0.0%`). **`unreadable_200ms: false`** |

What each control does and does not show:

1. **Leave one site out.** Gives the range of the counts for the primary pair
   without each site. It is no evidence that the verdict is robust: with the
   pair fixed, dropping a site can only lower the counts, so it can never lift
   a **thin** verdict. Palani has one site, so its only run holds no data. Does
   not address whether other, unpublished sites would change coverage.
2. **Band above Nyquist.** Shows no annotated box extends above the 16 kHz
   Nyquist limit of the 32 kHz audio and the matcher returns zero when B's band
   is shifted out of range. Does not verify whether frequency edges match true
   signal limits or whether faint calls were missed.
3. **Third-species shift (`120 s`).** Both projects flag **`coupled: true`**,
   past the frozen 25% line (`4 × |after - before| > before`). Per the frozen
   plan, A endings and other boxes are coupled in time (by birds or by
   annotators) and any later test must model that coupling. The directions
   differ: in Anamalai, shifting drops `out_of_band` endings from 14 to 8
   (−42.9%); in Palani, shifting doubles `in_band` endings from 19 to 38
   (+100.0%) and raises `out_of_band` from 56 to 64 (+14.3%). The control
   cannot say which side produces the coupling. The S15 protocol left out
   overlapping calls that could not be identified, which by itself removes
   third-species boxes near an A ending. What it does not show: bases of 14
   and 19 endings are too small to estimate a size, and because `120 s` is a
   multiple of `10 s`, the shift keeps 10-second clip alignment and cannot
   separate second-scale coupling from shared activity over minutes.
4. **Clip-boundary control (`10 s`).** Neither project triggers the >10%
   artifact flags on band-classified eligible endings. What it does not show:
   band denominators are very small (`0` and `14` in Anamalai; `19` and `56` in
   Palani), and in Anamalai `none` endings show `13/206` (6.3%) within 0.1 s of
   a 10 s boundary (versus 2% uniform expectation) and `6/206` (2.9%) on an
   exact 10 s boundary. The check does not test other species pairs or verify
   whether calls crossing 10 s boundaries were truncated or dropped.
5. **Long-box readability (`> 5 s` and `unreadable_200ms`).** Shows that, unlike
   S08 MABI, S15 boxes are genuinely short (0.69% and 0.06% over 5 s, 0% among
   primary-pair third-species boxes), so multi-second boxes do not make the
   200 ms window unreadable. Does not show that a shorter box (1–5 s) contains
   continuous sound throughout the last 200 ms, nor does it repair excluded
   faint or overlapping calls.

## Comparison with A02 (S08 MABI)

A07 applies the same frozen stop-rule thresholds as [A02](../h05_mabi_coverage/)
(`8` supporting sites and `100` potential pairs in each band condition to clear
**thin**; `12` sites, `400` pairs and `<= 25%` largest-site share for
**adequate**). All three audited datasets return **thin**, but for different
reasons:

| Metric | S08 MABI (A02) | S15 Anamalai (A07) | S15 Palani (A07) |
| --- | ---: | ---: | ---: |
| Kept recordings (usable span) | 476 (600 s) | 755 (240 s) | 283 (240 s) |
| Malformed recordings excluded | 1 / 477 (0.2%) | 77 / 1,115 (6.9%, combined across S15) | (combined) |
| Kept sites, days, site-days | 24, 24, 476 | 44, 59, 272 | 1, 7, 7 |
| Kept boxes (boxes / recording) | 94,967 (199.5) | 15,245 (20.2) | 10,265 (36.3) |
| Long boxes | 2,923 `> 30 s` (3.1%) | 105 `> 5 s` (0.69%), 0 `> 10 s` | 6 `> 5 s` (0.06%), 3 `> 10 s` |
| Primary pair | `OVEN` -> `SCTA` | `crbsun2` -> `grewar3` | `gyhcaf1` -> `lblwar1` |
| Primary eligible endings (`in` / `out` / `none`) | 6,135 / 201 / 3,716 | 0 / 14 / 206 | 19 / 56 / 1,261 |
| Primary potential pairs (`in` / `out` / `none`) | 1,163 / 19 / 819 | 0 / 3 / 67 | 1 / 2 / 228 |
| Sites with pairs in both bands / supporting sites | 8 / 2 | 0 / 0 | 1 / 0 |
| Shift control (`coupled`) | `true` (`out_of_band` −37.3%) | `true` (`out_of_band` −42.9%) | `true` (`in_band` +100.0%) |
| Verdict | **thin** | **thin** | **thin** |

S15 fixed the two structural issues highlighted in A02 — Anamalai has more
sites than MABI (44 vs. 24), and both S15 projects have short call-level boxes
where MABI has many long joined ones — yet S15 yields even fewer H05
opportunities than MABI. In Anamalai, annotation density is roughly an order of
magnitude lower per recording (~20.2 boxes across 108 species, so even the most
frequent species `mawthr1` appears in only 97 of 755 recordings, versus `OVEN`
in 449 of 476 in MABI), and S15's explicit exclusion of faint, ambiguous and
overlapping calls leaves 206 of 220 `crbsun2` eligible endings (93.6%) with zero
third-species boxes in the last 200 ms. In Palani, one species (`gyhcaf1`)
occurs in 141 of 283 recordings, yet 1,261 of 1,336 eligible endings (94.4%) still have
no third-species box in the last 200 ms and all 283 kept recordings come from
a single site (`001`).

## Stop rule

- **Anamalai: thin.** Both thresholds fail: 0 supporting sites against 8, and 0
  `in_band` / 3 `out_of_band` pairs against 100 each.
- **Palani: thin.** Both thresholds fail: 0 supporting sites against 8 (with
  only 1 site in the project), and 1 `in_band` / 2 `out_of_band` pairs against
  100 each.

Frozen consequence for both: **"Do not plan a behavioral test of H05 on this
S15 project."** The thresholds were fixed before the data and remain judgment
calls. These counts say nothing about whether Western Ghats birds wait for a
free frequency band.

## Deviations from the plan

The frozen script differs from the frozen plan in three rules. A review found
them on 2026-12-30, after the run. None is reached by the pinned files, so no
count, flag or verdict changes. The script and the plan stay as frozen.

- **Site tokens.** The plan stops the audit when two site tokens share a numeric
  value. The script also compares the suffix letter, so it accepts `01A` and
  `01B` as two sites, and a test records that. S15 has bare digits only, `001` to
  `045`, all with different values.
- **Shift control.** The plan flags `coupled` when `4 * |after - before| > before`
  for either band. The script, through the A02 function, skips a band with no
  eligible ending before the shift. Anamalai has such a band, `in_band`, and it
  stays at 0 after the shift, so the plan's rule gives no flag there either. Both
  projects are flagged on another band.
- **Unit in the header.** The plan stops the audit unless the header and the
  values agree on one unit. The script reads the table as hertz when either
  frequency column says so, even if the other says kilohertz. Both S15 columns
  say hertz.

The checks in the next section were added after the report and are not part of
the plan.

## Checks after the report

Done on 2026-12-29 by the reviewer, after the verdicts above were written.
They read `annotation.csv` outside the frozen script, so they are post hoc.
They count rows and opportunities only. No B start at or after an anchor was
scored, plotted or tabulated. Ranking the candidates and fixing B's band use
every kept box, later B boxes included, here as in the frozen run.

The code is [post_hoc.py](post_hoc.py) and its output
[post_hoc.json](post_hoc.json). Both were added on 2026-12-30: the first version
of this section gave the numbers without the code. The script was tidied from
the one used on 2026-12-29 and returns every number below.

**Recount with separate code.** `recount` shares only the MD5 check with
`coverage.py`. It counted the table again: 30,324 rows, 1,115 recordings, 761 rows with
`end <= start`, 3 with `high <= low`, 77 malformed recordings holding 4,792
rows, 22 duplicates, 1,038 kept recordings and 25,510 kept boxes. Per project
it gave the same recordings, boxes, sites, days, site-days, latest box end and
boxes over 5 s as `reference.json`, and the same ten candidates in the same
order. The matching rule itself was not rewritten: eligible endings and pairs
rest on the A01 code that A02 also used. A rerun of the frozen script gave a
byte-identical `reference.json`.

**What the malformed rows are.** All 761 rows with `end <= start` have
`end == start`: boxes of zero length, none reversed. 76 of the 77 excluded
recordings are Anamalai (4,673 rows, 26 of its 44 sites) and 1 is Palani
(119 rows). The frozen rule drops a whole recording for one such row, which
removed 23% of Anamalai's rows.

**Sensitivity: drop the rows, keep the recordings.** Removing only the 763
malformed rows and running the same script on the rest keeps all 1,115
recordings and 29,539 boxes. Both projects stay **thin**:

| | Anamalai | Palani |
| --- | ---: | ---: |
| Recordings, boxes, sites | 831, 19,156, 44 | 284, 10,383, 1 |
| Most supporting sites over the 90 pairs | 0 | 0 |
| Most sites with both band conditions | 0 | 1 |
| Most `in_band` / `out_of_band` pairs for any pair | 1 / 3 | 1 / 5 |
| Primary pair by the frozen ordering | `grewar3` and `crbsun2` | `gyhcaf1` and `lblwar1` |
| Its supporting sites; `in_band` / `out_of_band` pairs | 0; 1 / 1 | 0; 1 / 2 |

The verdict does not rest on the exclusion rule. A zero-length box still
marks a sound the annotator placed, so dropping the row treats that instant as
unlabelled; the frozen rule is the stricter of the two for that reason.

## Limits and what was not done

- **Missing box is not silence (strongest rival for any later test).** S15
  explicitly excluded faint, ambiguous and overlapping calls that could not be
  reliably identified. Absence of a B box after an A ending cannot distinguish
  silence from masking or annotator exclusion, and excluding overlapping calls
  directly reduces third-species boxes in the 200 ms context window. Any future
  dataset that could separate bird timing from annotator masking needs
  continuous audio with blind note-level re-annotation or audio-energy checks
  in both the 200 ms context window and the 0.5–1.5 s follow-up window.
- **Short recordings undetectable without audio.** Usable span was fixed at
  `[0, 240]` s, but a recording shorter than 240 s cannot be detected from
  `annotation.csv` alone. In `recording_max_end_s`, 25% of Anamalai recordings
  have their latest box at or before `116.100` s (min `3.300` s) and 25% of
  Palani recordings at or before `197.300` s (min `2.400` s); how many are
  sparse versus shorter than 240 s is unknown.
- **Two projects never pooled.** Anamalai and Palani are separate hill-range
  communities recorded in different years and were never pooled.
- **Exploratory status.** A07 read every kept recording in `annotation.csv` to
  rank candidates, estimate bands and count opportunities. Any later behavioral
  test on these S15 sites is therefore **exploratory** (and must be flagged
  `non-independent` if scored as `held-out`).
- **Site count in Palani and zero-length boxes.** Why Palani carries only site
  token `001` when the description names 11 recorders, and why 761 rows have
  zero length, is not known. Neither was asked of the authors. Which species
  occur in both projects was not tabulated.
- **Non-independent days.** Sites in Anamalai share recording dates (44 sites
  over 59 dates, 272 site-days); all 283 Palani recordings come from 1 site on
  7 dates.
- **What was not done.** No B start at or after an anchor was scored, plotted
  or tabulated. No audio (`soundscape_data.zip`,
  `unlabeled_soundscape_data.zip`), coordinate table
  (`recording_location.txt`), or `description.pdf` was downloaded or opened.
  No behavioral model or power estimate was run.
