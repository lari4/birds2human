# Experiment log

The primary aim is to predict a listener's behavior from a signal after accounting for the setting and recent behavior. A useful negative result can narrow the question. [Source ledger](SOURCES.md) · [Reading list](LITERATURE.md) · [Open work](https://github.com/lari4/birds2human/pulls)

## Open tracks

| ID | Stage | Most useful next step |
| --- | --- | --- |
| [H01 · Familiarity](theories/current/h01.md) | exploratory | Check whether S02 preserves IDs for a three-way choice in both trials. |
| [H02 · Memory](theories/current/h02.md) | exploratory | Reconstruct the original exclusions and match exposure counts across new renditions. |
| [H03 · Alarm calls](theories/current/h03.md) | exploratory | Find stimuli that separate movement from location. |
| [H04 · Call order](theories/current/h04.md) | proposed | Confirm whether S06 contains a recoverable sound-set key before splitting flocks. |
| [H05 · Dawn chorus](theories/current/h05.md) | synthetic | **Start here.** Build a MABI-only converter for S08 and count sites with both band conditions. Keep ACAD sealed. |
| [H06 · Timing](theories/current/h06.md) | proposed | Validate reconstructed playback phase against the S09 indicator. |
| [H07 · Head turns](theories/current/h07.md) | proposed | Check pose coverage, frame timing and caller labels across the same source clips. |

## Baseline runs · 2026-12-25

| Run | Source | Observed | Remaining explanation |
| --- | --- | --- | --- |
| [B01 · response latency](experiments/h01_familiarity/) | S01 | 7/9 correct, 5–6/7 after removing repeat panels. | Some voices elicit fast replies across listeners. |
| [B02 · rendition diversity](experiments/h02_memory/) | S03 | 437 trials. Average difference +1.2 percentage points, 95% listener bootstrap −26.5 to +28.0. | Training schedule and caller effects remain. Direction unresolved. |
| [B03 · cross-species approach](experiments/h03_alarm/) | S04, S05 | 84 training trials, 93 test trials. Brier 0.1610 for call alone and 0.1239 with movement. | A smoothed additive model performed just as well as a smoothed combination model. |
| [A01 · coverage audit](experiments/h05_chorus/) | Invented rows based on the S08 use case | Six eligible endings and three pairs in one synthetic site-day. | No real recordings have been scored. Corrected in the next row. |
| [A01 · correction, 2026-12-25](experiments/h05_chorus/README.md#read-the-coverage) | Same invented rows | Counts unchanged: six eligible endings and three pairs at one site on one day. The first report counted only site-day combinations, so one site over ten days and ten sites on one day both read as 10. It now lists sites, days and site-days separately, for endings and for pairs, with per-site counts. | Reported by an external reviewer and corrected in [#2](https://github.com/lari4/birds2human/pull/2). The [first report](https://github.com/lari4/birds2human/blob/8e67049659f23f283ffe8cebf7ceb4af145b566a/experiments/h05_chorus/reference.json) stays in history. Its keys map to `paired_units.<condition>.site_days` and `both_bands.paired.site_days`. No real recordings have been scored. |

Software and initial reanalyses were prepared with AI assistance. All entries describe work in this repository. None is a preregistered discovery.

## Evidence stages

- **Proposed** — a measurable question with a rival and a stopping condition.
- **Synthetic** — an implementation tested only on fabricated rows.
- **Exploratory** — real observations were examined and the analysis can be repeated.
- **Inconclusive** — a declared test could not distinguish the explanations.
- **Failed** — a prediction missed a declared test with adequate measurement.
- **Replicated** — a previously frozen prediction held on independent material with controls. Document shared sources, remaining alternatives and review before changing this status.

Append runs with dates, source IDs, protocol revision, code, exact commands, counts and limitations. Keep disputes and corrections linked. Update the [cover ledger](assets/progress.json) when the stage of a question changes.
