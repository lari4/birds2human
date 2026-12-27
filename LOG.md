# Experiment log

The primary aim is to predict a listener's behavior from a signal after accounting for the setting and recent behavior. A useful negative result can narrow the question. [Source ledger](SOURCES.md) · [Reading list](LITERATURE.md) · [Open work](https://github.com/lari4/birds2human/pulls)

## Open tracks

| ID | Stage | Most useful next step |
| --- | --- | --- |
| [H01 · Familiarity](theories/current/h01.md) | exploratory | Check whether S02 preserves IDs for a three-way choice in both trials. |
| [H02 · Memory](theories/current/h02.md) | exploratory | Reconstruct the original exclusions and match exposure counts across new renditions. |
| [H03 · Alarm calls](theories/current/h03.md) | exploratory | Find stimuli that separate movement from location. |
| [H04 · Call order](theories/current/h04.md) | proposed | Confirm whether S06 contains a recoverable sound-set key before splitting flocks. |
| [H05 · Dawn chorus](theories/current/h05.md) | exploratory | Coverage on MABI is thin (A02). The frozen stop rule reads: "Do not plan a behavioral test of H05 on S08. Record the reason and move the first field study to H06." No next step on S08. The question stays open for other recordings. Keep ACAD sealed. |
| [H06 · Timing](theories/current/h06.md) | proposed | **Start here.** Validate reconstructed playback phase against the S09 indicator. The A02 plan moves the first field study here because H05 coverage is thin. |
| [H07 · Head turns](theories/current/h07.md) | exploratory | No test on the S10 release (A05): the stop criteria of the card are not verified in BP01 or BP05. Published frame indices are floor(47 × seconds), padded pose arrays are at most 4 frames longer than the call, and the call list is incomplete. One raw file in S11 could show how clips were cut. BP02 stays sealed. |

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
| [A05 · S10 clocks, pose and coverage](experiments/h07_sync/) | S10 at pinned revisions, juvExpBP01 and juvExpBP05. Timing, labels and pose validity of 24,165 calls, plus the containers of 67 sample clips | Recordings run at 47.6836 Hz by file structure. Published frame indices equal floor(47 × seconds) for 100% of events in every third of a file; the documented rate fits 0 to 2%. Seconds stay inside the 419.43 s file, so they are the recording clock. Padded pose arrays are 2 or 4 frames longer than the call: 0 of 22,048 events cover 38 to 8 frames before the onset. 36,606 rows for 18,468 unique calls in BP01, 11,724 for 5,870 in BP05. 173 calls named in overlap lists are no row. BP05 has four pose slots and three birds with labelled calls. Verdict under the frozen rule: recording clocks, pose before the call and call coverage are each not verified in both groups. [Plan frozen in `c5f818a`](https://github.com/lari4/birds2human/blob/c5f818a50904d4334263f5879af2ec4c395bddde/experiments/h07_sync/PLAN.md) and pushed before any row was read. Commands: `uv run experiments/h07_sync/extract.py OUT_DIR --sample-dir SAMPLE_DIR`, then `python3 -I experiments/h07_sync/audit.py OUT_DIR`. | Not verified is not shown wrong. No image or audio sample was decoded, so whether clips were cut by time or by the 47 Hz index is open; the two differ by up to 6.0 s. Bird identity uses later frames by the preprint, and the extraction code is not public. juvExpBP02 was sealed and not read. A file without a released event is not shown silent. |

A02 protocol: [plan frozen in `fb336f8`](https://github.com/lari4/birds2human/blob/fb336f855dcac67548cdda191bfeecdbfcec00ea/experiments/h05_mabi_coverage/PLAN.md) before the tables were downloaded. Command: `python3 -I experiments/h05_mabi_coverage/coverage.py PATH_TO_S08_FILES`. One recording was excluded for a box without a positive bandwidth: `attrition.excluding_rows_high_not_above_low` is 1 in `reference.json` and the other six causes are 0. ACAD, HBEF and KAWW were not opened.

Software and initial reanalyses were prepared with AI assistance. All entries describe work in this repository. None is a preregistered discovery.

## Evidence stages

- **Proposed** — a measurable question with a rival and a stopping condition.
- **Synthetic** — an implementation tested only on fabricated rows.
- **Exploratory** — real observations were examined and the analysis can be repeated.
- **Inconclusive** — a declared test could not distinguish the explanations.
- **Failed** — a prediction missed a declared test with adequate measurement.
- **Replicated** — a previously frozen prediction held on independent material with controls. Document shared sources, remaining alternatives and review before changing this status.

Append runs with dates, source IDs, protocol revision, code, exact commands, counts and limitations. Give each run its rows in the [recording register](tools/recording-register.md). Keep disputes and corrections linked. Update the [cover ledger](assets/progress.json) when the stage of a question changes.
