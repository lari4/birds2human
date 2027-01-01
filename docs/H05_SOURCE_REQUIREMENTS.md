# H05 · Source requirements and the out-of-band condition

What a recording and annotation source must provide before a behavioural test of [H05](../theories/current/h05.md) can be planned on it, and how to define the out-of-band condition without padded box edges. Two coverage audits under the frozen [A01](../experiments/h05_chorus/README.md) matching rule and [A02](../experiments/h05_mabi_coverage/PLAN.md) stop rule both returned **thin**: [A02](../experiments/h05_mabi_coverage/README.md) on S08 MABI and [A07](../experiments/h05_ghats_coverage/README.md) on both S15 Western Ghats projects. This note turns those results into a pre-audit checklist and answers [issue #19](https://github.com/lari4/birds2human/issues/19).

## 1. Why the two audits failed

Every count below comes from committed outputs: `experiments/h05_mabi_coverage/reference.json`, `PLAN.md` and `README.md` (A02), and `experiments/h05_ghats_coverage/reference.json`, `PLAN.md`, `README.md` and `post_hoc.json` (A07).

| Metric | S08 MABI (A02) | S15 Anamalai (A07) | S15 Palani (A07) |
| --- | ---: | ---: | ---: |
| Kept sites / days / site-days | 24 / 24 / 476 | 44 (`002`–`045`) / 59 / 272 | 1 (`001`) / 7 / 7 |
| Kept recordings (fixed span) | 476 of 477 (600 s) | 755 (240 s) | 283 (240 s) |
| Malformed recordings dropped | 1 (238 rows) | 77 of 1,115 S15 total (4,792 rows; post hoc: 76 Anamalai, 1 Palani) | (see Anamalai) |
| Kept boxes (boxes / recording) | 94,967 (199.5) | 15,245 (20.2) | 10,265 (36.3) |
| Box durations | 2,923 > 30 s (3.1%; 2,665 REVI); quantiles not in A02 | med 0.500 s, p95 2.100 s, max 10.000 s; 105 > 5 s (0.69%) | med 0.800 s, p95 1.700 s, max 12.000 s; 6 > 5 s (0.06%), 3 > 10 s |
| Primary pair (B band, Hz; width) | `OVEN` -> `SCTA` (1235–4964; 3,729) | `crbsun2` -> `grewar3` (3524–8029; 4,505) | `gyhcaf1` -> `lblwar1` (3500–6241; 2,741) |
| Eligible endings (`in` / `out` / `none`) | 6,135 / 201 / 3,716 | 0 / 14 / 206 | 19 / 56 / 1,261 |
| Share of endings with no C (`none`) | 37.0% (3,716 / 10,052) | 93.6% (206 / 220) | 94.4% (1,261 / 1,336) |
| Potential pairs (`in` / `out` / `none`) | 1,163 / 19 / 819 | 0 / 3 / 67 | 1 / 2 / 228 |
| Sites with pairs in both bands / supporting sites | 8 / 2 | 0 / 0 | 1 / 0 |
| Largest-site share (`in` / `out`) | 16.2% / 31.6% | undefined / 66.7% | 100% / 100% |
| Shift control (`coupled`) | `true` (`out` −37.3%, 300 s shift) | `true` (`out` −42.9%, 120 s shift) | `true` (`in` +100.0%, 120 s shift) |

The two audits returned **thin** for opposite reasons. Separating source properties from rule properties shows what a new dataset must supply and what only a revised rule can change.

### Properties of the source

- **Annotation density and species prevalence.** MABI averages 199.5 boxes per recording with `OVEN` in 449 of 476 recordings (`h05_mabi_coverage/reference.json`). Anamalai averages 20.2 boxes across 108 species; its most frequent species (`mawthr1`) appears in 97 of 755 recordings and `crbsun2` in 38 (`h05_ghats_coverage/reference.json`). Palani averages 36.3 boxes across 14 bird species (`gyhcaf1` in 141 of 283).
- **Box padding and merging.** MABI frequency edges include padding, making candidate B bands 2.5 to 6.5 kHz wide (`2,540–6,466 Hz`, `h05_mabi_coverage/reference.json`, `README.md`), and optional `< 2 s` merging left 2,923 boxes over 30 s (`12,280` same-label gaps `< 2 s` remain). S15 boxes are short call-level boxes (medians 0.500 s and 0.800 s; `0%` of primary C boxes over 5 s, `h05_ghats_coverage/reference.json`).
- **Site count and site tokens.** MABI has 24 sites. Anamalai has 44 sites, but Palani has only one site token (`001`) across 7 days despite 11 ARUs in its description (`h05_ghats_coverage/README.md`), making 8 supporting sites impossible.
- **Excluded faint and overlapping calls.** S15 explicitly excluded faint, ambiguous and overlapping calls that could not be reliably identified (`h05_ghats_coverage/PLAN.md`). In A07, 93.6% and 94.4% of primary eligible endings had no third-species box in the last 200 ms (`none`). The exclusions can lower the number of such boxes, but A07 opened no audio, so how much of the `none` share they explain was not measured. An empty window may hold no third singer, or one that was missed or left out. MABI also warns that faint sounds may be unlabelled (`h05_mabi_coverage/PLAN.md`).
- **Malformed rows, metadata mismatches and unknown file lengths.** S15 dropped 77 of 1,115 recordings (761 zero-length `end == start` rows and 3 `high <= low`; dropping only the 763 malformed rows post hoc still leaves 0 supporting sites in both projects, `h05_ghats_coverage/post_hoc.json`), contradicted its `kHz` and `S01` prose (`h05_ghats_coverage/README.md`), and gave no file lengths, so whether any recording is shorter than 240 s is unknown without audio (`recording_max_end_s` p25 is 116.100 s in Anamalai and 197.300 s in Palani, but that is the last box end, not the file length). MABI had 1 malformed recording (`high <= low`) and a `BCCH` box-count mismatch (`2,539` vs `2,535`, `h05_mabi_coverage/README.md`).

### Properties of the rule

Defined in `experiments/h05_chorus/README.md` (A01 synthetic baseline: 1 site, 1 day, 6 eligible endings, 3 pairs in `experiments/h05_chorus/reference.json`) and `experiments/h05_mabi_coverage/PLAN.md`:

- **Band from box edges.** Setting B's band to the median low and median high of isolated B boxes inherits annotator padding directly.
- **10% and 50% overlap thresholds.** Requiring `>= 50%` overlap for `in_band` and `<= 10%` for `out_of_band` discards intermediate overlaps and multiple C boxes in the last 200 ms (`336` partial and `2,670` multiple in MABI; `2` and `2` in Anamalai; `10` and `3` in Palani, `primary_funnel` in both `reference.json` files).
- **The 200 ms window.** Only boxes touching the final 200 ms before an A ending classify C. Long merged boxes do not verify sound in that slice; short sparse boxes miss it.
- **Same-file control matching.** Requiring another A bout in the same file at the same elapsed time with `>= 1.5 s` remaining, matching C species, C band condition and B recency within 5 s without reusing an A bout reduces 201 out-of-band endings to 19 pairs in MABI (`14 -> 3` in Anamalai; `19 -> 1` in-band and `56 -> 2` out-of-band in Palani).
- **5-pairs-per-site and 8-site thresholds.** A supporting site needs `>= 5` pairs in each band. **Thin** is `< 8` supporting sites or `< 100` pairs in either band; **adequate** is `>= 12` supporting sites and `>= 400` pairs per band surviving removal of the largest site, with no site above 25% in either band.

## 2. Requirements for a source

Check each item from the record description first. Proceed to a first count only if no item is ruled out.

1. **Independent sites in one community.**
   - *Prevents and serves:* Palani's 1 site token; pooling separate hill-range communities; single-site dominance (`31.6%` in MABI, `66.7%` in Anamalai, `100%` in Palani). Serves `>= 8` supporting sites (`>= 12`, surviving largest-site removal and `<= 25%` share for adequate).
   - *From description:* At least 8 named sites in one ecological community, with an explicit site key in filenames or tables. Reaching adequate takes at least 13, because 12 supporting sites must remain after the largest site is removed.
   - *First count:* Distinct site IDs, recordings per site and candidate species co-occurrence by site; `< 8` sites stops immediately.

2. **Annotation completeness and treatment of missed or excluded calls.**
   - *Prevents and serves:* A `none` share as high as S15's 93.6–94.4%, to which sparse tables and excluded overlaps may contribute by an unmeasured amount; treating missing boxes as silence. Serves `>= 100` pairs per band and the mandatory blind audio audit ([FIELD_RESEARCH.md](FIELD_RESEARCH.md#audit-of-missed-detections-in-existing-recordings)).
   - *From description:* Full-file multi-species annotation; overlapping calls boxed rather than excluded; unidentifiable sounds tagged (e.g. `????`); audio accessible for blind re-annotation of a sample.
   - *First count:* Boxes per recording, share of primary endings classified `none`, and recordings per candidate species.

3. **Box timing precision (call-level ends, no multi-second padding or merging).**
   - *Prevents and serves:* MABI's 2,923 boxes `> 30 s` and S13's 5 s merge hiding silence across the 200 ms context and 0.5–1.5 s response windows; clip-boundary truncation (S15 10 s clips). Serves A07's `<= 25%` boxes `> 5 s` and `<= 10%` clip-boundary rules.
   - *From description:* Call- or note-level onsets and offsets, no rule that lets one box span a pause of 200 ms or longer (an optional merge counts), and no fixed-window presence tags (e.g. 2 s windows).
   - *First count:* Box duration quantiles, share `> 5 s` overall and for primary C, `end <= start` count, and boundary-spike check if segmented.

4. **Frequency edges that are call edges, with documented unit.**
   - *Prevents and serves:* MABI's 2.5–6.5 kHz padded bands collapsing `out_of_band`; S15's `kHz` prose vs `Hz` table error. Serves `>= 100` pairs in the scarcer band condition.
   - *From description:* Low and high frequency columns defined as call edges or energy percentiles (not padded boxes), with explicit unit and sample-rate Nyquist limit.
   - *First count:* Header/value unit agreement, `0` boxes above Nyquist, `high <= low` count, and isolated-box bandwidth per candidate species.

5. **Known recording length without audio.**
   - *Prevents and serves:* Files that may end before the assumed span. A07 could not tell whether any S15 recording is shorter than 240 s. In such a file, an A ending near the true end would be counted without a recorded 1.5 s follow-up, and the gap would read as silence. Serves valid 2.0 s pre-anchor and 1.5 s post-anchor margins.
   - *From description:* Uniform fixed recording length, or a per-recording duration column in a metadata CSV downloadable without audio.
   - *First count:* Distribution of `recording_max_end_s`, boxes past stated duration, and verification against metadata durations.

6. **Explicit annotation protocol.**
   - *Prevents and serves:* Unexplained zero-length rows (`761` in S15), site-token contradictions, optional merges and annotator-induced shift coupling. Serves pre-freeze auditability.
   - *From description:* States annotator rounds, merge/overlap/faint-call rules, taxonomy version, filename grammar and any clip segmentation.
   - *First count:* Attrition by cause, duplicate count, unmapped labels, filename/date parse checks, and table totals checked against the description.

7. **Open licence and access without sign-in (tables separate from audio).**
   - *Prevents and serves:* Dryad download holds (S07), unstated reuse terms, or tables locked inside multi-GB audio archives. Serves reproducible pinned audits.
   - *From description:* Explicit open licence (e.g. CC BY 4.0 or CC0), versioned DOI, direct download without sign-in, standalone table files with published checksums.
   - *First count:* Checksum verification and exact file-set check on the downloaded tables before parsing rows.

8. **No sensitive site coordinates in files that must be read.**
   - *Prevents and serves:* Downloading or exposing threatened-species coordinates (`site_metadata.csv` in S08, `recording_location.txt` in S15). Serves `AGENTS.md` data rules.
   - *From description:* Coordinates live in a separate optional file or are omitted/coarsened so site IDs can be read without opening coordinates.
   - *First count:* Confirm the audit folder holds only non-coordinate tables and site IDs carry no raw coordinates.

## 3. Observed yield

This table is **planning arithmetic**, not a power analysis. It assumes pair yield scales linearly with recording hours, using only committed counts (`experiments/h05_mabi_coverage/reference.json`, `PLAN.md`; `experiments/h05_ghats_coverage/reference.json`, `PLAN.md`, `README.md`). Neither audit downloaded audio, so actual audio duration is not measured in any of the three sources. S15's published `> 79 h` total covers all 1,115 recordings across both projects and is not split by project (`h05_ghats_coverage/PLAN.md`), so the table computes nominal audited hours from each run's fixed span (`kept_recordings × fixed span`) and leaves undefined multiples blank (`—`).

| Source and primary pair | Scarcer-band pairs | Audited recordings × fixed span | Nominal audited hours | Yield (pairs / h) | Multiple for 100 pairs (hours) | Multiple for 8 supporting sites (5 pairs each) |
| --- | ---: | --- | ---: | ---: | --- | --- |
| S08 MABI (`OVEN` -> `SCTA`) | 19 (`out_of_band`) | `476 × 600 s / 3,600` | 79.33 | 0.240 | 5.26× (418 h) | 4.0× the 2 supporting sites (96 sites, 317 h); 8×5 = 40 pairs floor is 2.11× (167 h) |
| S15 Anamalai (`crbsun2` -> `grewar3`) | 0 (`in_band`) | `755 × 240 s / 3,600` | 50.33* | 0 | — (0 observed) | — (0 supporting sites) |
| S15 Palani (`gyhcaf1` -> `lblwar1`) | 1 (`in_band`) | `283 × 240 s / 3,600` | 18.87* | 0.053 | 100× (1,887 h) | — (0 supporting sites on 1 site; 40-pair floor is 40× = 755 h, still needs `>= 8` sites) |

\*True recording duration per S15 project is not in the committed files: whether any file is shorter than 240 s cannot be told without audio (p25 of `recording_max_end_s`, the last box end, is 116.100 s in Anamalai and 197.300 s in Palani), while 181 of 283 Palani files extend past 240 s up to 300 s (`h05_ghats_coverage/reference.json`). Under MABI's average per-site rate (`19 / 24 = 0.792` scarcer-band pairs in `3.31 h/site`), lifting a typical site to 5 pairs would take `6.32×` more hours per site (`20.9 h/site`). The adequate bar of the A02 rule (400 pairs per band, 12 supporting sites) must still hold after the largest site is removed. So `400 / 19 = 21.1×` (1,670 h) is a floor, and if the removed site is a supporting one, 13 are needed: `13 / 2 = 6.5×` (156 sites, 516 h).

The arithmetic describes the rule. It does not propose adding S08 parks or S15 recordings: the stop rules exclude both.

**Why linear scaling in hours is weak.** Pair yield depends on species composition, site-level co-occurrence of A, B and C, box padding, overlap-exclusion rules and file length (longer files allow more within-file A-bout matches), not on hours alone. Adding hours at one site (as in Palani) adds zero independent sites. Statistical power also depends on between-site variance and the practical effect threshold (see `.agents/skills/statistical-power/SKILL.md`), neither of which is estimated here.

## 4. The out-of-band condition (issue #19)

In A02, padded box edges made candidate B bands 2.5 to 6.5 kHz wide and left 19 out-of-band pairs against 1,163 in band (`h05_mabi_coverage/reference.json`). Three definitions reduce the reliance on padded box edges. None removes it in every variant, so each says where it remains. None is computed on MABI or S15 rows.

### Option A · Inner quantile of isolated edges, or energy-percentile bounds

- **Definition.** Set B's band to an inner quantile of isolated B edges (for example 75th percentile of `low_hz` to 25th percentile of `high_hz`), or to the median of energy-derived bounds (5%–95% spectral energy) when the source provides them. Apply the same rule to C before computing overlap under `>= 50%` / `<= 10%`.
- **Data needed.** Frequency columns in the table (or audio / precomputed energy percentiles for the energy variant).
- **Direction on opportunities.** Depends on where C sits, because overlap is divided by B's bandwidth and narrowing B shrinks that too. A C near B's edge moves from `in_band` or partial overlap toward `out_of_band`. A C nested inside a wide B can move the other way: with B at 1000–5000 Hz and C at 2200–3800 Hz overlap is 40% (dropped), and after trimming to 2000–4000 Hz and 2400–3600 Hz it is 60% (`in_band`). Whether A's 50% overlap filter admits more or fewer A bouts depends on whether B's narrowed band stays inside A's core.
- **Rivals opened and closed.** The quantile variant still starts from padded edges, and trimming them does not recover true signal edges: if trimming cuts off real notes of B or C, an overlapping C enters `out_of_band`, opening acoustic masking inside the `out_of_band` class. Energy bounds from audio close annotator-padding bias, but leave physical masking open: a missing B box is still not silence and a loud C can still hide a faint B. Picking quantiles after inspecting rows opens tuning bias.
- **Frozen plan must fix.** Exact quantile pair (or spectrogram and energy-percentile settings), minimum isolated B count (`>= 30`), rule when `low >= high` after trimming, and whether A's 50% overlap uses the trimmed band.

### Option B · External published species frequency ranges

- **Definition.** Take B's band from a named, independent published reference (species handbook or focal-recording library for the region) instead of the soundscape's annotation boxes. Take C's band, and A's band for the 50% overlap filter, from the same reference or from verified call edges or energy bounds, never from a box whose padding is unknown. Compute overlap of C's band against B's published band.
- **Data needed.** Unambiguous mapping from dataset species codes to the external reference; no soundscape audio needed to set B's band. Verified call edges or energy bounds for any A or C band not taken from the reference.
- **Direction on opportunities.** Published bands can be narrower than padded soundscape boxes for narrow-band singers and wider for species whose full repertoire spans calls and songs. As in Option A, the effect of a narrower B band on `out_of_band` counts depends on where C sits. Fixing C by species removes per-box noise but assigns every bout of species C to one fixed overlap class.
- **Rivals opened and closed.** Closes circularity with annotator padding and cross-annotator drift only when the bands of B, C and A all avoid boxes of unknown padding. With a padded C box the artefact returns (check 2 below). Opens call-type mismatch, geographic dialect mismatch and distance attenuation (high frequencies fade before reaching the recorder). Does not close audibility: a missing B box is still not silence, and a loud C whose harmonics or call variant enter B's local band can still hide a faint B even when published ranges look disjoint.
- **Frozen plan must fix.** Exact reference edition, rule mapping songs vs calls and subspecies, treatment of unlisted species, and whether the C and A bands come from the reference or from verified edges.

### Option C · Continuous spectral overlap in place of two classes

- **Definition.** Replace binary `in_band` / `out_of_band` classes with a continuous overlap measure in `[0, 1]` (intersection divided by B's bandwidth, from unpadded call edges or audio band energy), keeping `none` separate. Estimate the slope of the real-vs-control B-start excess across overlap, weighted equally by site. Center-frequency separation in octaves is a different scale, not a variant of this one: it is 0 when the centers coincide and has no upper bound. It usually grows as overlap falls when bandwidths are similar, but not when C's width varies: with B at 2000–3000 Hz, C at 2300–2700 Hz gives 40% overlap at 0 octaves and C at 2000–4000 Hz gives 100% at 0.26. Predict the sign of its slope separately instead of reversing the sign for overlap.
- **Data needed.** Unpadded call-edge frequencies (or audio energy in the 200 ms window) and a control-matching rule (exact C species, or overlap within a fixed tolerance).
- **Direction on opportunities.** Increases usable opportunities by reclaiming endings dropped in the 10%–50% dead zone (`336` in MABI, `2` in Anamalai, `10` in Palani, `primary_funnel` in both `reference.json` files) and removes the cliff of requiring `>= 5` pairs at `<= 10%` overlap per site. Precision still requires overlap spread within each site.
- **Rivals opened and closed.** Closes sensitivity to the 10% and 50% cutoffs and lowers reliance on rare zero-overlap C species. Opens functional-form bias (linear slope pulled by extreme overlap) and C-species confounding if different C species occupy different frequencies. Does not close audibility: acoustic masking also increases smoothly with overlap, so a slope can still reflect observer detectability alone.
- **Frozen plan must fix.** Exact metric (overlap or separation) and the sign of slope that would count against H05, B-band source, control-matching rule, site-level estimator, minimum within-site overlap range for a supporting site, and blind-audit strata across the overlap scale.

### Recommendation and check on invented tables

Do not rely on inner quantiles of padded boxes alone: trimming arbitrary box edges cannot guarantee unmasked `out_of_band` cases. On a new, uninspected source meeting Section 2 (call-edge or energy-percentile frequencies), pair **Option B or verified energy-percentile bounds** for the bands of B, C and A with **Option C (continuous overlap)** as the primary exposure—or keep two classes only if a coverage audit on unpadded edges clears the frozen site and pair bars. Under every option, a blind audio audit of missed B starts ([FIELD_RESEARCH.md](FIELD_RESEARCH.md#audit-of-missed-detections-in-existing-recordings)) stays mandatory.

**Check on invented tables.** Build a synthetic CSV with fixed A and B bouts (true B band `2000–3000 Hz`) and two third species: `C_in` (`2200–2800 Hz`, 60% unpadded overlap) and `C_out` (`3200–3800 Hz`, 0% unpadded overlap). Run three checks before touching real data:
1. *Clean separation.* Verify the definition separates `C_in` (`in_band` / high overlap) from `C_out` (`out_of_band` / low overlap) and yields `0` eligible endings when B's band is shifted above Nyquist.
2. *Padding stress test.* Add `±500 Hz` box padding to every box, A's included: B becomes `1500–3500 Hz`, `C_in` `1700–3300 Hz` and `C_out` `2700–4300 Hz`. Under the A01 box-edge rule `C_in` stays `in_band` (`1600 / 2000 = 80%`), but `C_out` rises to `800 / 2000 = 40%` and is dropped. At `±1000 Hz` `C_in` is at `2600 / 3000 = 87%` and `C_out` at `1800 / 3000 = 60%`, so both are `in_band`. Verify that the proposed definition (published or verified bands for B, C and A, energy bounds, or center-frequency separation) still separates `C_in` from `C_out`. A mixed version of Option B, with B's band published and C's taken from the padded box, must fail here: `C_out` is at `300 / 1000 = 30%` (dropped) and then `800 / 1000 = 80%` (`in_band`).
3. *No-leakage and null test.* Keep B's band fixed and take one anchor at a time. Change only the B boxes that start at or after that anchor, and verify that its own eligibility and overlap assignment stay the same. Do not compare other anchors or the matching: a B box after one anchor can fall in the 2 s history of the next and should change it. Then set equal post-anchor B-start rates across conditions and verify zero estimated contrast or slope.

## 5. Candidate sources against the requirements

Assessed from what the repository records (`SOURCES.md`, `LOG.md`, `docs/ROADMAP.md`, `docs/SOURCE_SEARCH_2026-12.md`) and from the public record descriptions of S07 (Dryad), S12 (Zenodo 7078499) and S13 (Zenodo 7079124), read through the repositories' metadata APIs on 2026-12-30. No annotation table, audio or coordinate file was opened. "Met by description" means the record says so and nothing was checked.

| Requirement | S07 · Powdermill | S12 · Hawai‘i | S13 · SW Amazon | S16 · El Silencio |
| --- | --- | --- | --- | --- |
| 1. Independent sites (`>= 8`) | **not established**. The description gives 385 minutes on four days and no site count. | **not met**. "four sites across Hawai‘i Island". | **not met**. 21 dawn hours from "7 of the 10 sites". | **not met**. Seven sites (`SOURCES.md`). |
| 2. Complete annotation, overlaps kept | **not established**. Not stated in the description. | **not met**. Annotators boxed every call they could recognize, "ignoring those that were too faint or unidentifiable". Recordings without the target species were left out. | **not established**. One annotator boxed every call he could identify and ignored faint ones. Unidentifiable calls are kept as `????`. | **not established**. `SOURCE_SEARCH_2026-12.md`: "Coverage of faint or missed sound is not stated." |
| 3. Call-level timing | **not established**. Five-minute segments. No merge rule is stated. | **not met**. Calls less than 0.5 s apart may share a box, so one box can span a silent 200 ms window. How often it happens is not known. | **not met**. Calls less than five seconds apart may share a box. | **not established**. Box durations are not known (`SOURCE_SEARCH_2026-12.md`). |
| 4. Frequency edges are call edges | **not established**. Padding is not mentioned. | **not established**. "Full bird calls that are boxed in time and frequency", in hertz. Padding is not mentioned. | **not established**. Same sentence as S12. Padding is not mentioned. | **not established**. The description mentions "5% and 95% frequency bounds" as an example (`SOURCE_SEARCH_2026-12.md`). |
| 5. Recording length known without audio | **not established**. Five-minute segments, and `SOURCES.md` says segment boundaries must be reconstructed. | **not established**. Lengths run "from just under a minute to 9 minutes". A duration column is not mentioned. | **met by description**. Hour-long files. | **met by description**. One-minute files (`SOURCE_SEARCH_2026-12.md`). |
| 6. Annotation protocol stated | **not established**. The record's README was not read. | **met by description**, except how overlapping calls were handled. | **met by description**, except how overlapping calls were handled. | **not established**. The overview PDF was not read. |
| 7. Open licence, tables apart from audio, no sign-in | **not met** for access. CC0, but Dryad holds downloads from a new account (`LOG.md`). | **met by description**. CC BY 4.0. `annotations.csv` is a separate file. | **met by description**. CC BY 4.0. `annotations.csv` is a separate file. | **met by description**. CC BY 4.0. Label tables are separate files. |
| 8. No coordinates in the files to read | **not established**. | **met by description**. Coordinates sit in a separate `recording_location.csv`. | **met by description**. Locations sit in a separate `recording_location.txt`. | **met by description**. No coordinate file in the list. |

**What this adds up to.** No candidate has eight sites by its own description: S12 has four, S13 and S16 seven, and S07 does not say. Under the A02 rule S12, S13 and S16 cannot reach eight supporting sites alone, so a coverage count on any of the three would return thin before a row is read. S07 is not ruled out on sites: an unstated count is not a count below eight. Establish it first from the record's README or the paper's supplement, and give no verdict on S07 until then. Pooling sources is not a way round this: they are different bird communities with different annotation rules.

**Update, 2027-01-02.** The S07 count is now established from the record's `README.txt`: "Four continuous recordings were selected and split into five-minute segments". Four recordings mean four recorder positions at most, so requirement 1 is **not met** for S07 and no listed candidate can reach eight supporting sites. The same README changes other S07 cells; the table above is left as written on 2026-12-30.

- Requirement 2: **not met**, on the same ground as S12. "All vocalizations that were not short "chips" and could be identified were annotated", so chips and unidentified sounds are left out. How overlaps were handled is not stated.
- Requirement 4: still **not established**. The frequency columns are "the highest frequency of a sound" and "the lowest frequency of a sound" in Hz, and the audio is "sampled at 32kHz". Padding is not mentioned.
- Requirement 5: **met by description**. "Audio recordings are all five minutes in length".
- Requirement 6: **met by description**, except the merge and overlap rules. The README names three annotators working in sequence, the chip rule and the naming convention `Recording_N_Segment_##`.
- Requirement 7: **met by description** through the open CC0 copy on Zenodo (record 4656848), where `annotation_Files.zip` is a separate file. Whether that copy matches the current Dryad version is not checked.
- Requirement 8: still **not established**.

A [second search](SOURCE_SEARCH_2027-01.md) found no published source that passes the requirements by description; its three leads are S19–S21.

**Box padding (issue #19).** None of the four descriptions says whether boxes are padded. Option B is independent of it only when the C and A bands also come from the reference or from verified edges. Options A and C need frequency columns that are call edges or energy percentiles, which only S16 hints at. S13's five-second merge rules out sub-second timing under any band definition.

## 6. What this note does not do

- It is a pre-audit checklist and design note, not a study plan and not a frozen protocol.
- It changes no frozen rule. The stop-rule thresholds of A02 (`8` supporting sites and `100` potential pairs per band for **thin**; `12` sites, `400` pairs per band surviving largest-site removal and `<= 25%` largest-site share for **adequate**) stay as frozen.
- It proposes no behavioural test on MABI, on any other S08 park, or on either S15 project; the frozen stop rules of A02 and A07 exclude that.
- It proposes no field playback, animal handling or new recording.
- No annotation table or audio was opened, and no definition was tuned on inspected MABI or S15 rows. Any new out-of-band definition needs its own frozen, reviewed plan on a source whose rows have not been inspected.

[H05 card](../theories/current/h05.md) · [Methodology](METHODOLOGY.md) · [Field research](FIELD_RESEARCH.md) · [Source search](SOURCE_SEARCH_2026-12.md) · [Second search](SOURCE_SEARCH_2027-01.md) · [Sources](../SOURCES.md) · [Experiment log](../LOG.md)
