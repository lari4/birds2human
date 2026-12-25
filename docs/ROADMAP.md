# Roadmap

The first goal is a public, reproducible analysis with a failure condition declared in advance. A few tables are enough to begin. Neither a large language model nor a trained neural network is required.

This page turns the "first 30 days" of the maintainer's research report into phases with gates. The day ranges are the report's pacing. The gates decide when to move on. Current status is recorded in the [experiment log](../LOG.md). The notes below describe the repository when this page was written.

## H05 · the staged route

Each phase starts when the previous one has met its exit gate. Definitions are in the [methodology](METHODOLOGY.md) and criteria in [evidence](EVIDENCE.md).

### Phase 1 · Inventory (days 1–3)

- **Work.** Save versions, licenses and checksums. Take only the Powdermill annotations (S07) and the metadata tables of Panwar et al. (S08). Convert time to seconds within a file and frequency to hertz.
- **Enter when.** Source terms are reviewed and the exact record version is cited, as the [source ledger](../SOURCES.md) asks.
- **Leave when.** A version register exists. Unique sites, species, intervals and simultaneous coverage are recounted. Nested boxes, file boundaries and uncertain species labels are written to a log.
- **Repository.** S07 and S08 are listed as candidates. Checksums are pinned for S01 and S03 only.

The recount matters. The [paper abstract](https://doi.org/10.1038/s41597-026-08226-8) reports 88 species and the [archive card](https://zenodo.org/records/20038954) names 96. An [outside review](https://metivity.github.io/talk2nature/research/northeastern-forest-bird-soundscapes-2026/) cited in the report counted 182,633 annotations and found discrepancies in the breakdown by site. None of these tables has been recounted here. The number of eligible triples is unknown.

### Phase 2 · Checks and baseline (days 4–7)

- **Work.** Check boundaries, gaps and duplicates. Repeat the basic Powdermill analysis of frequency overlap and temporal overlap. Write an automated test on invented event tables, one with a known shift and one with independent series.
- **Leave when.** The published baseline is reproduced or the difference is explained, and the code behaves as expected on both kinds of invented table.
- **Repository.** [A01](../experiments/h05_chorus/README.md) tests the matching rule on invented rows. It counts opportunities and scores no response, so there is no estimator to test against a known shift yet. The Powdermill baseline has no entry in the log.

### Phase 3 · Coverage on MABI (days 8–12)

- **Work.** Count eligible triples, sites and days on MABI. Choose the pairs A and B by counts and coverage without looking at the sign of any effect.
- **Leave when.** Enough sites support both band conditions. If sites are few, switch to H06 and record the reason. The report gives no number for "few". Set one in the plan before counting.
- **Repository.** This is the step the log marks as the place to start. The audit accepts MABI or synthetic rows only.

### Phase 4 · Audio check and power (days 13–18)

- **Work.** Check annotations against audio. Select matched false endings. Compare how the model behaves under time shifts. Estimate the smallest detectable difference by resampling sites.
- **Leave when.** The smallest detectable difference is known and can be compared with the practically relevant size.
- **Repository.** Not started. Audio stays outside Git.

### Phase 5 · Freeze (days 19–22)

- **Work.** Fix the exact question, inclusion criteria, direction, controls, unit of uncertainty and stopping rules in an immutable version of the protocol. Repeat the search for direct analogues.
- **Leave when.** The plan is committed, its revision is linked and a reviewed confirmation plan defines access to ACAD, as [AGENTS.md](../AGENTS.md) requires.
- **Repository.** The [plan template](../experiments/PLAN.md) exists. No H05 plan is frozen.

### Phase 6 · One run on ACAD (days 23–27)

- **Enter when.** Phase 5 is complete. Until then no ACAD annotation is opened.
- **Work.** Run the calculation once. Check a blind sample of audio. If the analysis had to be corrected after the result was seen, label the correction and keep another park for confirmation.
- **Repository.** ACAD is sealed. The audit refuses ACAD, HBEF and KAWW rows.

### Phase 7 · Report (days 28–30)

- **Work.** Prepare the code, instructions, links, the number of observations after each exclusion and a plot of effects by site. Report a negative or inconclusive result on the same footing as a positive one.
- **Leave when.** The run is appended to the log and the use of each source is recorded.

### After the route

HBEF and KAWW are reserved for the next check. Two further datasets would show whether the sign holds in a different community. Hawai‘i (S12) may combine calls less than 0.5 s apart, and precise locations of rare species must not be published. For a rough comparison with the southwestern Amazon (S13), join boxes of the same species at gaps shorter than 5 s in every dataset. Notes cannot be separated out of a box that is already merged. A possible check with new passive recordings is described in the [field note](FIELD_RESEARCH.md).

### Working setup

Python with DuckDB or Polars and Parquet files is enough for the first three weeks. The report starts from an event table with the columns `dataset, file_id, site, day, species, start_s, end_s, low_hz, high_hz, annotation_id`. A separate table of A boundaries is built from it, with a block identifier, the moment, the status of C and the outcome for B. Missed periods are stored apart from confirmed silence. The audit in this repository defines its own input header in its [README](../experiments/h05_chorus/README.md), and that header is the one to use with the audit.

Agents can divide the work. One reproduces the authors' result. A second implements permutations and tests on small invented tables. A third looks for examples where annotation creates a false effect. They receive the path to the confirmation data only after the protocol is frozen. Failed variants stay in the log. Numbers are extracted by code. A model is never trusted to decide what a call means.

## Shorter routes for the other questions

The log names the most useful next step for each question. The report adds these orders of work. Stopping conditions are collected in the [methodology](METHODOLOGY.md#stopping-conditions).

### H06 · the fallback

1. Read the description of `dataset.csv` (S09). It lists `BeginTime` from the start of the experiment, `EndTime`, `treatmentOrder`, `treatmentType` and `Begin`. Drop the `pre` rows.
2. Restore the start of each block from the protocol. Check that phase 0–5 s corresponds to playback being on in the interference treatments. Compare with `Begin` away from the boundaries.
3. Each block holds 15 periods of 10 s. Compare cycles 1–5 with cycles 11–15. Set the change in the share of starts in the first second of silence against the change around the same notional boundaries in the silent control.
4. Check the result for each male and by species. Also show starts per available second of observation, allowing for a song already in progress.
5. Compare full interference with the partial kinds. Account for the change of speaker and the order of blocks.

The report makes the comparison in step 3 for the treatment coded R. The [card](../theories/current/h06.md) says to use the fully masking treatment first. Confirm from the data dictionary which code that is.

### H07 · after the clocks are checked

1. **Synchronize.** Take non-overlapping source segments from the start, middle and end of a recording. Compare audio seconds, frame indices and video timestamps. Confirm that poses cover 800 to 150 ms before the start of A and that smoothing uses no future frames.
2. **Build the sequence.** Merge repeated references to one call by file, individual and boundaries. For each A with at least two known alternatives, find the first other caller after A ends. Include the episode if that start comes 150–1,000 ms later, the recording is complete and the order is unambiguous.
3. **Check the feature.** Compute both individual fractions of lateral orientation and the fraction of frames in which they coincide, on the same valid frames. Synchrony is the joint fraction minus the product of the two.
4. **Set a strong baseline.** A conditional logistic choice among candidates with distance, speed, B's own turns, earlier calls of both birds, individual activity and pose availability. Then add the two orientation fractions, then synchrony.
5. **Test transfer.** BP01 to BP02 first. Compare log loss per event and the share of first-place picks.

### H01, H02, H03 and H04

| Question | Order of work |
| --- | --- |
| [H01](../theories/current/h01.md) | Check the identifiers in S02. Fix the rule. Score trial A, then B, then both by male. Report the comparison with the familiar female and the silent trials separately. |
| [H02](../theories/current/h02.md) | Reconstruct the original exclusions. Check where both levels of variety occur and how the schedule reacts to interruptions. Fit all first encounters with new renditions at matched exposure. Hold out a whole voice. |
| [H03](../theories/current/h03.md) | Check the 2020 tables for stimulus, site and flock keys. If present, estimate the spread across recordings and hold out one sound set. The two untested combinations need a new sample. |
| [H04](../theories/current/h04.md) | Match the two tables and the R code in S06 and reproduce the authors' result. Check that all four conditions of each set are labelled and whether source voices recur between sets. Define one outcome per flock and hold out whole sets. |

[Agenda](RESEARCH_AGENDA.md) · [Methodology](METHODOLOGY.md) · [Evidence](EVIDENCE.md) · [Field research](FIELD_RESEARCH.md) · [Experiment log](../LOG.md)
