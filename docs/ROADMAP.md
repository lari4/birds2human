# Roadmap

The first goal is a public, reproducible analysis with a failure condition declared in advance. A few tables are enough to begin. Neither a large language model nor a trained neural network is required.

This page turns the "first 30 days" of the maintainer's research report into phases with gates. The day ranges are the report's pacing. The gates decide when to move on. Current status is recorded in the [experiment log](../LOG.md). The **Repository** notes say where to look and do not repeat it.

## H05 · the staged route

Each phase starts when the previous one has met its exit gate, with one exception. The coverage count of Phase 3 scores no response. It is not gated by the Powdermill baseline or the known-shift test of Phase 2 and can start once its own entry condition is met. Those two checks are prerequisites for scoring a response, from Phase 4 on. The [log](../LOG.md) records whether the count has been run. Definitions are in the [methodology](METHODOLOGY.md) and criteria in [evidence](EVIDENCE.md).

Before Phase 6 only MABI annotation rows of S08 are opened. ACAD annotations and audio stay unopened until Phase 6 begins under the frozen and reviewed confirmation plan. That includes ACAD rows in the mixed-park bundle (`DatasetSIMR`). HBEF and KAWW rows are reserved and stay unopened throughout this route.

### Phase 1 · Inventory (days 1–3)

- **Work.** Save versions, licenses and checksums. Take the Powdermill annotations (S07). From Panwar et al. (S08) take the metadata tables and, for the recount, the annotation rows of MABI recordings only. Convert time to seconds within a file and frequency to hertz.
- **Enter when.** Source terms are reviewed and the exact record version is cited, as the [source ledger](../SOURCES.md) asks.
- **Leave when.** A version register exists. The dataset-wide totals stated for S08, such as sites, species and annotation counts, are compared with the published metadata tables only. Intervals, simultaneous coverage and nested boxes are recounted for S07 and for the MABI annotation rows of S08. File boundaries and uncertain species labels in those rows are written to a log. The register says that the S08 totals have not been verified against annotation rows.
- **Repository.** The [source ledger](../SOURCES.md) lists S07 and S08 and names the files with pinned checksums.

Nothing in this phase opens, counts or summarizes ACAD annotations. The [archive card](https://zenodo.org/records/20038954) describes three annotation archives, and one of them (`DatasetSIMR`) covers recordings from all four parks. The recount can use the MABI archive alone. If MABI rows from the mixed-park bundle are wanted, first confirm in the recording metadata which annotation files belong to MABI recordings, then extract only those. ACAD rows in that bundle stay unopened, and so do HBEF and KAWW rows. The metadata tables serve the totals only. Pairs are never chosen from what they say about ACAD. The full S08 totals stay unverified against annotations until ACAD is opened under the reviewed confirmation plan, and for HBEF and KAWW while they are reserved.

The check matters. The [paper abstract](https://doi.org/10.1038/s41597-026-08226-8) reports 88 species and the archive card names 96. An [outside review](https://metivity.github.io/talk2nature/research/northeastern-forest-bird-soundscapes-2026/) cited in the report read the metadata tables. It found 182,633 annotations in the species table and a discrepancy in the breakdown by site. That review is a web note. It describes itself as no peer review and no independent replication, and it is listed in neither the [reading list](../LITERATURE.md) nor the source ledger. Both discrepancies can be examined in the metadata tables without opening an annotation file. The log records any count made here.

### Phase 2 · Checks and baseline (days 4–7)

- **Enter when.** Phase 1 has met its exit gate.
- **Work.** Check boundaries, gaps and duplicates in S07 and in the MABI rows. Repeat the basic Powdermill analysis of frequency overlap and temporal overlap (S07). Write an automated test on invented event tables, one with a known shift and one with independent series.
- **Leave when.** The published baseline is reproduced or the difference is explained, and the code behaves as expected on both kinds of invented table.
- **Repository.** [A01](../experiments/h05_chorus/README.md) is a synthetic run that tests the matching rule on invented rows. It counts opportunities and scores no response, so it is no estimator to test against a known shift. The log shows whether a Powdermill baseline or an estimator test has been run.

### Phase 3 · Coverage on MABI (days 8–12)

- **Enter when.** Source terms are reviewed, the S08 record version is cited and the MABI rows are converted. Phase 2 is not required, because nothing is scored here.
- **Work.** Count eligible triples, sites and days on MABI. Score no B start. Choose the pairs A and B by counts and coverage without looking at the sign of any effect.
- **Leave when.** Enough sites support both band conditions. If sites are few, switch to H06 and record the reason. The report gives no number for "few". Set one in the plan before counting.
- **Repository.** The log records whether the count has been run and what it found. The coverage audit accepts MABI or synthetic rows only.

### Phase 4 · Audio check and power (days 13–18)

- **Enter when.** Phases 2 and 3 have met their exit gates. A development plan that fixes the pairs, B's band, the windows, the rule for matched false endings, the exclusions and the rule for drawing the audit sample on MABI is committed and its revision is linked. No B start is scored before that.
- **Work.** Check annotations against MABI audio. Select matched false endings by the plan's rule. Score the primary contrast on MABI under the development plan and record its sign and size as exploratory. Compare how the model behaves under time shifts. Estimate the smallest detectable difference by resampling sites. Run the [audit of missed detections](FIELD_RESEARCH.md#audit-of-missed-detections-in-existing-recordings) on MABI audio. A change to pairs, bands or windows after scoring is a labelled deviation from the development plan, and the results stay exploratory.
- **Leave when.** The development sign and size are recorded as exploratory. The smallest detectable difference is known and can be compared with the practically relevant size. The audit result on MABI is recorded, with the original and the corrected contrast side by side.
- **Repository.** The log records any run. Audio stays outside Git.

### Phase 5 · Freeze (days 19–22)

- **Enter when.** Phase 4 has met its exit gate.
- **Work.** Fix the exact question, inclusion criteria, direction, controls, unit of uncertainty and stopping rules in an immutable version of the protocol. Fix in it as well the rule for drawing the audit sample in ACAD, such as the number of windows per group and the seed, and the rule for robustness to the audit. The windows themselves are drawn only in Phase 6. This confirmation freeze is separate from the development plan of Phase 4. Repeat the search for direct analogues.
- **Leave when.** The plan is committed, its revision is linked and a reviewed confirmation plan defines access to ACAD, as [AGENTS.md](../AGENTS.md) requires.
- **Repository.** The [plan template](../experiments/PLAN.md) exists. The log links a frozen plan when there is one.

### Phase 6 · One run on ACAD (days 23–27)

- **Enter when.** Phase 5 is complete, so the plan is frozen and reviewed. Until then no ACAD annotation or audio is opened.
- **Work.** Run the calculation once. Run the [audit of missed detections](FIELD_RESEARCH.md#audit-of-missed-detections-in-existing-recordings) on a blind sample of ACAD audio, drawn by the rule the confirmation plan fixed. If the analysis had to be corrected after the result was seen, label the correction and keep another park for confirmation.
- **Leave when.** The single run is recorded. The audit result is recorded with the original and the corrected contrast, computed with the same denominators and site weights. Without the audit result no conclusion about behavior is drawn. If ACAD shares no pairs with MABI, or the contrast cannot be computed for the frozen pairs because one of its four groups has no eligible moments, there is no contrast to audit and the phase ends with the feasibility result, which names the empty groups.
- **Repository.** ACAD is sealed. The coverage audit refuses ACAD, HBEF and KAWW rows.

### Phase 7 · Report (days 28–30)

- **Enter when.** Phase 6 has met its exit gate.
- **Work.** Prepare the code, instructions, links, the number of observations after each exclusion and a plot of effects by site. Report a negative or inconclusive result on the same footing as a positive one.
- **Leave when.** The run is appended to the log and the use of each source is recorded.

### After the route

HBEF and KAWW are reserved for the next check. They stay unopened in this route, and using one as a confirmation park would need its own frozen and reviewed plan. Two further datasets would show whether the sign holds in a different community. Hawai‘i (S12) may combine calls less than 0.5 s apart, and precise locations of rare species must not be published. For a rough comparison with the southwestern Amazon (S13), join boxes of the same species at gaps shorter than 5 s in every dataset. Notes cannot be separated out of a box that is already merged. A possible check with new passive recordings is described in the [field note](FIELD_RESEARCH.md).

### Working setup

Code committed to this repository uses Python's standard library and CSV, as the existing studies do, and the checks install no packages. The report suggests DuckDB or Polars with Parquet files for the first three weeks. That is an option for private exploration only. Nothing committed here may depend on it.

The report starts from an event table with the columns `dataset, file_id, site, day, species, start_s, end_s, low_hz, high_hz, annotation_id`. Before Phase 6 that table holds S07 rows and MABI rows only. A separate table of A boundaries is built from it, with a block identifier, the moment, the status of C and the outcome for B. The outcome is filled in only under a committed plan. Missed periods are stored apart from confirmed silence. The coverage audit in this repository defines its own input header in its [README](../experiments/h05_chorus/README.md), and that header is the one to use with it.

Agents can divide the work. One reproduces the published Powdermill baseline. A second implements permutations and tests on small invented tables. A third looks for examples in MABI where annotation creates a false effect. They receive the path to the confirmation data only after the protocol is frozen and a reviewed confirmation plan defines access to ACAD. Failed variants stay in the log. Numbers are extracted by code. A model is never trusted to decide what a call means.

## Shorter routes for the other questions

The log names the most useful next step for each question. The report adds these orders of work. Each route starts with a plan written from the [plan template](../experiments/PLAN.md) and committed before any outcome is scored, with outcomes already seen marked in it. Stopping conditions are collected in the [methodology](METHODOLOGY.md#stopping-conditions).

### H06 · the fallback

1. Read the description of `dataset.csv` (S09). It lists `BeginTime` from the start of the experiment, `EndTime`, `treatmentOrder`, `treatmentType` and `Begin`. Drop the `pre` rows.
2. Restore the start of each block from the protocol. Check that phase 0–5 s corresponds to playback being on in the interference treatments. Compare with `Begin` away from the boundaries.
3. Each block holds 15 periods of 10 s. Compare cycles 1–5 with cycles 11–15. Set the change in the share of starts in the first second of silence against the change around the same notional boundaries in the silent control.
4. Check the result for each male and by species. Also show starts per available second of observation, allowing for a song already in progress.
5. Compare fully masking with partially masking treatments once their grouping is settled, as described below. Account for the change of speaker and the order of blocks.

The report makes the comparison in step 3 for the treatment coded R. The [card](../theories/current/h06.md) says to use the fully masking treatment first. The article abstract describes three treatments: a continuous narrow one that masks partially, and two broad ones that mask fully, one non-continuous and one continuous. The data dictionary of the archive, in the version 4 record, labels I as continuous, narrow and partially masking and R as continuous, broad and fully masking. It labels C, the non-continuous broad treatment, as partially masking. The abstract and the dictionary therefore disagree about C. R fits the abstract's continuous, broad, fully masking treatment, so step 3 can start with R. Reconcile C with the article text before grouping treatments in step 5, and record which reading was used.

### H07 · after the clocks are checked

[A05](../experiments/h07_sync/) checked them on the S10 release and found none of the three stop criteria verified in BP01 or BP05. The steps below wait for pose from continuous video and a call list of known completeness. BP02 stays sealed.

1. **Synchronize.** Take non-overlapping source segments from the start, middle and end of a recording. Compare audio seconds, frame indices and video timestamps. Confirm that poses cover 800 to 150 ms before the start of A and that smoothing uses no future frames.
2. **Build the sequence.** Merge repeated references to one call by file, individual and boundaries. For each A with at least two known alternatives, find the first other caller after A ends. Include the episode if that start comes 150–1,000 ms later, the recording is complete and the order is unambiguous.
3. **Check the feature.** Compute both individual fractions of lateral orientation and the fraction of frames in which they coincide, on the same valid frames. Synchrony is the joint fraction minus the product of the two.
4. **Set a strong baseline.** A conditional logistic choice among candidates with distance, speed, B's own turns, earlier calls of both birds, individual activity and pose availability. Then add the two orientation fractions, then synchrony.
5. **Test transfer.** BP01 to BP02 first. Compare log loss per event and the share of first-place picks.

### H01, H02, H03 and H04

| Question | Order of work |
| --- | --- |
| [H01](../theories/current/h01.md) | Check the identifiers in S02. Done on S02: [A09](../experiments/h01_mate_audit/) returned a frozen no-go on the trial labels; post hoc the IDs link six males across both trials. Scored on S02 under a separate frozen plan: [B05](../experiments/h01_mate_test/) reads inconclusive, mates first for 4 of 6 males in each trial, with the comparison against the familiar female and the answer counts reported separately. The playback file names do name the source females ([A10](../experiments/h01_stimulus_names/), post hoc): no female was fastest for all her listeners, but one order of the six recordings, fitted on the first trial, picks the fastest female in the second as often as the mate rule does (4 of 6). A confirmation needs new pairs and several recordings of each voice. |
| [H02](../theories/current/h02.md) | Reconstruct the original exclusions. Done on S03: [B02](../experiments/h02_memory/README.md#original-exclusions) infers both IDs from the final test day. Check where both levels of variety occur and how the schedule reacts to interruptions. Fit all first encounters with new renditions at matched exposure. Hold out a whole voice. |
| [H03](../theories/current/h03.md) | The 2020 table has keys for the stimulus recording, stick and year, and none for site or flock (A06). It covers four of the seven conditions. Estimate the spread across recordings and hold out one sound set, together with any set that shares its recordings. The outcomes have been seen, so this stays exploratory. The two untested combinations need a new sample. |
| [H04](../theories/current/h04.md) | Match the two tables and the R code in S06 and reproduce the authors' result. Check that all four conditions of each set are labelled and whether source voices recur between sets. Define one outcome per flock. Hold out all four observations of a set together, and hold out sets linked by shared source voices together, as the card requires. Done on S06: [A04](../experiments/h04_set_key/) found the key and [B04](../experiments/h04_transfer/) scored the withheld sets. The authors' mixed models were not refitted. A further test needs a source with a graded factor. |

[Agenda](RESEARCH_AGENDA.md) · [Methodology](METHODOLOGY.md) · [Evidence](EVIDENCE.md) · [Field research](FIELD_RESEARCH.md) · [Experiment log](../LOG.md)
