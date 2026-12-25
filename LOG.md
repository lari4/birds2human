# Experiment log

The primary aim is to predict a listener's behavior from a signal after accounting for the setting and recent behavior. A useful negative result can narrow the question. [Source ledger](SOURCES.md) · [Reading list](LITERATURE.md) · [Open work](https://github.com/lari4/birds2human/pulls)

## Open tracks

| ID | Stage | Most useful next step |
| --- | --- | --- |
| [H01 · Familiarity](theories/current/h01.md) | exploratory | Check whether S02 preserves IDs for a three-way choice in both trials. |
| [H02 · Memory](theories/current/h02.md) | exploratory | Reconstruct the original exclusions and match exposure counts across new renditions. |
| [H03 · Alarm calls](theories/current/h03.md) | exploratory | Find stimuli that separate movement from location. |
| [H04 · Call order](theories/current/h04.md) | proposed | Confirm whether S06 contains a recoverable sound-set key before splitting flocks. |
| [H05 · Dawn chorus](theories/current/h05.md) | exploratory | Coverage on MABI is thin (A02). Do not score B on S08 with the A01 rule. Write a design note on an out-of-band condition that does not rest on padded box edges, then a new plan. Keep ACAD sealed. |
| [H06 · Timing](theories/current/h06.md) | proposed | **Start here.** Validate reconstructed playback phase against the S09 indicator. The A02 plan moves the first field study here because H05 coverage is thin. |
| [H07 · Head turns](theories/current/h07.md) | proposed | Check pose coverage, frame timing and caller labels across the same source clips. |

## Baseline runs · 2026-12-25

| Run | Source | Observed | Remaining explanation |
| --- | --- | --- | --- |
| [B01 · response latency](experiments/h01_familiarity/) | S01 | 7/9 correct, 5–6/7 after removing repeat panels. | Some voices elicit fast replies across listeners. |
| [B02 · rendition diversity](experiments/h02_memory/) | S03 | 437 trials. Average difference +1.2 percentage points, 95% listener bootstrap −26.5 to +28.0. | Training schedule and caller effects remain. Direction unresolved. |
| [B03 · cross-species approach](experiments/h03_alarm/) | S04, S05 | 84 training trials, 93 test trials. Brier 0.1610 for call alone and 0.1239 with movement. | A smoothed additive model performed just as well as a smoothed combination model. |
| [A01 · coverage audit](experiments/h05_chorus/) | Invented rows based on the S08 use case | Six eligible endings and three pairs in one synthetic site-day. | No real recordings have been scored. |
| A01 · correction, 2026-12-25 | Same invented rows | Counts unchanged: six eligible endings and three pairs at one site on one day. The first report counted only site-day combinations, so one site over ten days and ten sites on one day both read as 10. It now lists sites, days and site-days separately, for endings and for pairs, with per-site counts. | Reported by an external reviewer. The earlier keys map to `paired_units.<condition>.site_days` and `both_bands.paired.site_days`. No real recordings have been scored. |

## Data audits · 2026-12-25

| Run | Source | Observed | Remaining explanation |
| --- | --- | --- | --- |
| [A02 · MABI coverage](experiments/h05_mabi_coverage/) | S08 version 2, DatasetMABI annotations only | 476 recordings, 24 sites, 24 days, 94,967 boxes. 90 species pairs audited. Best pair OVEN and SCTA: 6,135 in-band and 201 out-of-band eligible endings, 1,163 and 19 potential pairs. 8 sites have a pair in both band conditions and 2 have five in each. Stop rule: thin. No B response scored. | Annotators may miss a faint B, so a missing box is not silence. Out-of-band cases are scarce partly because bands come from padded boxes. Shifting third-species boxes by 300 s removes 37% of out-of-band endings, so those endings are not a random sample of the chorus. |

A02 protocol: [plan frozen in `fb336f8`](https://github.com/lari4/birds2human/blob/fb336f855dcac67548cdda191bfeecdbfcec00ea/experiments/h05_mabi_coverage/PLAN.md) before the tables were downloaded. Command: `python3 -I experiments/h05_mabi_coverage/coverage.py PATH_TO_S08_FILES`. One recording was excluded for a box without a positive bandwidth. ACAD, HBEF and KAWW were not opened.

Software and initial reanalyses were prepared with AI assistance. All entries describe work in this repository. None is a preregistered discovery.

## Evidence stages

- **Proposed** — a measurable question with a rival and a stopping condition.
- **Synthetic** — an implementation tested only on fabricated rows.
- **Exploratory** — real observations were examined and the analysis can be repeated.
- **Inconclusive** — a declared test could not distinguish the explanations.
- **Failed** — a prediction missed a declared test with adequate measurement.
- **Replicated** — a previously frozen prediction held on independent material with controls. Document shared sources, remaining alternatives and review before changing this status.

Append runs with dates, source IDs, protocol revision, code, exact commands, counts and limitations. Give each run its rows in the [recording register](tools/recording-register.md). Keep disputes and corrections linked. Update the [cover ledger](assets/progress.json) when the stage of a question changes.
