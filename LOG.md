# Experiment log

The primary aim is to predict a listener's behavior from a signal after accounting for the setting and recent behavior. A useful negative result can narrow the question. [Source ledger](SOURCES.md) · [Reading list](LITERATURE.md) · [Open work](https://github.com/lari4/birds2human/pulls)

## Open tracks

| ID | Stage | Most useful next step |
| --- | --- | --- |
| [H01 · Familiarity](theories/current/h01.md) | exploratory | Check whether S02 preserves IDs for a three-way choice in both trials. |
| [H02 · Memory](theories/current/h02.md) | exploratory | Reconstruct the original exclusions and match exposure counts across new renditions. |
| [H03 · Alarm calls](theories/current/h03.md) | exploratory | Find stimuli that separate movement from location. |
| [H04 · Call order](theories/current/h04.md) | exploratory | On S06 the treatment cell predicts approach on a withheld set better than separate shifts for order and speaker count (B04). The gain stays positive without any one set, which the published totals nearly guaranteed. The outcomes were public, so this confirms nothing. A two-by-two design cannot separate a combined percept from two independent requirements above a floor. Find a source with a graded factor before freezing another plan. |
| [H05 · Dawn chorus](theories/current/h05.md) | exploratory | Coverage on MABI is thin (A02). The frozen stop rule reads: "Do not plan a behavioral test of H05 on S08. Record the reason and move the first field study to H06." No next step on S08. The question stays open for other recordings. Keep ACAD sealed. |
| [H06 · Timing](theories/current/h06.md) | proposed | **Start here.** Validate reconstructed playback phase against the S09 indicator. The A02 plan moves the first field study here because H05 coverage is thin. |
| [H07 · Head turns](theories/current/h07.md) | proposed | Check pose coverage, frame timing and caller labels across the same source clips. |

## Baseline runs · 2026-12-25

| Run | Source | Observed | Remaining explanation |
| --- | --- | --- | --- |
| [B01 · response latency](experiments/h01_familiarity/) | S01 | 7/9 correct, 5–6/7 after removing repeat panels. | Some voices elicit fast replies across listeners. |
| [B02 · rendition diversity](experiments/h02_memory/) | S03 | 437 trials. Average difference +1.2 percentage points, 95% listener bootstrap −26.5 to +28.0. | Training schedule and caller effects remain. Direction unresolved. |
| [B03 · cross-species approach](experiments/h03_alarm/) | S04, S05 | 84 training trials, 93 test trials. Brier 0.1610 for call alone and 0.1239 with movement. | A smoothed additive model performed just as well as a smoothed combination model. |
| [A01 · coverage audit](experiments/h05_chorus/) | Invented rows based on the S08 use case | Six eligible endings and three pairs in one synthetic site-day. | No real recordings have been scored. Corrected in the next row. |
| [A01 · correction, 2026-12-25](experiments/h05_chorus/README.md#read-the-coverage) | Same invented rows | Counts unchanged: six eligible endings and three pairs at one site on one day. The first report counted only site-day combinations, so one site over ten days and ten sites on one day both read as 10. It now lists sites, days and site-days separately, for endings and for pairs, with per-site counts. | Reported by an external reviewer and corrected in [#2](https://github.com/lari4/birds2human/pull/2). The [first report](https://github.com/lari4/birds2human/blob/8e67049659f23f283ffe8cebf7ceb4af145b566a/experiments/h05_chorus/reference.json) stays in history. Its keys map to `paired_units.<condition>.site_days` and `both_bands.paired.site_days`. No real recordings have been scored. |

## Data audits · 2026-12-25

| Run | Source | Observed | Remaining explanation |
| --- | --- | --- | --- |
| [A02 · MABI coverage](experiments/h05_mabi_coverage/) | S08 version 2, DatasetMABI annotations only | 476 recordings, 24 sites, 24 days, 94,967 boxes. 90 species pairs audited. Best pair OVEN and SCTA: 6,135 in-band and 201 out-of-band eligible endings, 1,163 and 19 potential pairs. 8 sites have a pair in both band conditions and 2 have five in each. Stop rule: thin. No B response scored. | Annotators may miss a faint B, so a missing box is not silence. Out-of-band cases are scarce partly because bands come from padded boxes. Shifting third-species boxes by 300 s removes 37% of out-of-band endings, past the plan's 25% line. The plan's reading for that case is that A endings and other boxes are coupled in fine time, by birds or by annotators, and that a later test must model it. One shift on 201 endings cannot tell coupling within seconds from shared activity over minutes, so the report words the reading with that caveat and lists it as a deviation. |
| [A02 · corrections after review, 2026-12-25](experiments/h05_mabi_coverage/README.md#corrections-after-review) | Same S08 files | Counts, pair, band and verdict unchanged. `reference.json` gained the sites, days and site-days per condition without the largest site, MABI1104, which the plan's step 4 asks for: the 19 out-of-band pairs stay at 8 sites, 8 days and 11 site-days. It also gained one count per exclusion cause: 1 row with a high edge not above its low edge and 0 for the other six causes. Both `both_bands` blocks gained `days` once the A01 audit counted days with both band conditions: 19 by endings and 8 by pairs. | The first report quoted the stop rule with the added words "with this design" and gave a redesign on MABI as the next step. The plan has no such qualifier. The redesign is now listed in the report as a suggestion that needs a new reviewed plan and the maintainer's approval. |
| [A04 · S06 set key](experiments/h04_set_key/) | S06 version 1, design columns of two tables and the text of two R scripts | 64 rows, 8 columns and 16 sets in each table. Every set has the four treatments exactly once. `caller_ID` is the key and is the grouping term in both scripts. 8 sets take both calls from one bird and 8 from two. The article lists 24 source birds, none in two sets. Verdict under the frozen rule: go for planning a leave-one-set-out test. No outcome read, no model fitted. [Plan frozen in `30fe0c4`](https://github.com/lari4/birds2human/blob/30fe0c42ac5e221da7d56a481f3d71365be81f7e/experiments/h04_set_key/PLAN.md) before the files were downloaded. Command: `python3 -I experiments/h04_set_key/inventory.py PATH_TO_S06_FILES`. | The outcomes are published, so any test on these flocks is non-independent. 7 of 13 dates carry trials of several sets and each set saw one of two shrike specimens. No site column, so flock spacing rests on the authors. Reuse terms of the record are unstated. Outcome coding is inferred from the scripts. |

A02 protocol: [plan frozen in `fb336f8`](https://github.com/lari4/birds2human/blob/fb336f855dcac67548cdda191bfeecdbfcec00ea/experiments/h05_mabi_coverage/PLAN.md) before the tables were downloaded. Command: `python3 -I experiments/h05_mabi_coverage/coverage.py PATH_TO_S08_FILES`. One recording was excluded for a box without a positive bandwidth: `attrition.excluding_rows_high_not_above_low` is 1 in `reference.json` and the other six causes are 0. ACAD, HBEF and KAWW were not opened.

## Held-out reanalyses · 2026-12-27

| Run | Source | Observed | Remaining explanation |
| --- | --- | --- | --- |
| [B04 · held-out sound sets](experiments/h04_transfer/) | S06 version 1, both tables, columns `caller_ID`, `trt`, `date`, `call_source`, `2m` and `wing` | 64 flocks, 16 sets, each set withheld in turn. Flocks approaching within 2 m: 13, 3, 2 and 3 of 16 for `1A-R`, `2A-R`, `1R-A` and `2R-A`. Brier 0.1826 for a sum of separate shifts, 0.1735 for logit-additive effects and 0.1603 for one share per cell. Primary gain 0.0223 against a threshold of 0.01, positive in 12 sets, and 0.0137 to 0.0318 without any one set, a check that could hardly fail given the published totals. Reading under the frozen rule: consistent. No interval or p-value: 16 sets cannot carry one. Labels permuted within sets give −0.0035. [Plan frozen in `97cd018`](https://github.com/lari4/birds2human/blob/97cd01859604e8157629afffcbbc52a2b2671f84/experiments/h04_transfer/PLAN.md) before any outcome value was read. Command: `python3 -I experiments/h04_transfer/run.py PATH_TO_S06_FILES`. | Two independent requirements above a floor of approaches fit a two-by-two table as well as a combined percept. Grouping by source and a habitual order of actions remain. The gain is larger in the eight sets built from two birds. Outcomes were public, sets share dates and specimens, scoring is not described as blind, and flock size is left out. |

Software and initial reanalyses were prepared with AI assistance. All entries describe work in this repository. None is a preregistered discovery.

## Evidence stages

- **Proposed** — a measurable question with a rival and a stopping condition.
- **Synthetic** — an implementation tested only on fabricated rows.
- **Exploratory** — real observations were examined and the analysis can be repeated.
- **Inconclusive** — a declared test could not distinguish the explanations.
- **Failed** — a prediction missed a declared test with adequate measurement.
- **Replicated** — a previously frozen prediction held on independent material with controls. Document shared sources, remaining alternatives and review before changing this status.

Append runs with dates, source IDs, protocol revision, code, exact commands, counts and limitations. Give each run its rows in the [recording register](tools/recording-register.md). Keep disputes and corrections linked. Update the [cover ledger](assets/progress.json) when the stage of a question changes.
