# H2 · Do five different examples help more than four?

**Exploratory result.** On hearing a voice for the sixth time, finches discriminated the two reward classes 1.2 percentage points better on average after five distinct examples than after four. The listener bootstrap spans −26.5 to +28.0 points. These trials cannot resolve the size or direction of the effect.

## Reproduce

Use Python 3.9+ from the repository root. Download [TrialData.csv](https://github.com/theunissenlab/zebra-finch-memory/blob/68a52c100898ca7f932064d59a1c3b75a0fcc023/TrialData.csv) as raw bytes. Store it outside the checkout. The command checks the Git blob ID before parsing and writes JSON to stdout.

```sh
python3 experiments/h02_memory/run.py ../TrialData.csv
python3 -m unittest discover -s tests -p test_memory.py
```

[Reference output](reference.json) uses Git blob `6b829595ff4b6e76d471e03327e6fe3abb832fd9`. All effects in JSON are proportions. Multiply by 100 for percentage points.

## Comparison

1. Across 129,153 trials select the 84,495 trials in the initial training ladders. Sort within each listener × vocalizer × call type. Include interrupted trials. All 560 panels reach six presentations.
2. Keep the 456 sixth presentations with an unheard rendition number. Ignore filename copy suffixes. Counting filenames changes the previous diversity in 93 of these panels. A distance-call rendition can contain several calls.
3. Compare 89 histories with four distinct examples and 348 with five. Set aside the 19 with only three. Class comes from `Stimulus Class`. Actual receipt of food depends on the response and would leak the outcome.
4. Calculate selectivity as the interruption rate for nonrewarded voices minus that for rewarded voices. Subtract the four-example selectivity from the five-example selectivity. Average the two call types equally.

| Type | Prior distinct | Nonrewarded interruptions | Rewarded interruptions | Selectivity |
| --- | ---: | ---: | ---: | ---: |
| Song (SO) | 4 | 7/23 | 3/29 | 20.1 pp |
| Song (SO) | 5 | 36/96 | 17/88 | 18.2 pp |
| Distance call (DC) | 4 | 11/19 | 9/18 | 7.9 pp |
| Distance call (DC) | 5 | 44/82 | 34/82 | 12.2 pp |

The song change is −1.9 points and the distance-call change is +4.3. We resample 20 listeners with replacement, keeping both modalities together, for 10,000 draws with seed 20261225. The interval uses sorted indices floor(0.025 × n) and floor(0.975 × n), zero-based, among draws with every cell populated.

## Limits and next step

The original analysis excluded a different female in each modality for stimulus-selection errors. Our primary calculation includes all 20 listeners. Across the 90 possible ordered exclusions the mean ranges from −4.2 to +5.1 points. The delayed test includes just two listeners. The two females, reconstructed on 2026-12-28, are listed below. That row does not replace the 20-listener result.

## Original exclusions

Added 2026-12-28. Yu et al., Materials and Methods, Subjects:

> One female subject was excluded from the song memory test analysis due to errors in stimulus selection. A different female subject was excluded from the DC memory test analysis for the same reason, resulting in n = 19 for both the song and DC analysis.

The sentence names neither bird. At the pinned commit, `notebooks/Generate Paper Figures.ipynb` does not name them either. The figure code keeps every subject who has rows with `Condition` `None` in `SovsSo_8v8_d2` or in `DCvsDC_6v6_d2`. Those cohorts have 19 subjects each. `XXXBla0054F` is the only listener missing from the song test. `XXXOra0039F` is the only listener missing from the distance-call test. Both are female, one for each modality. The IDs are therefore inferred from absence. The data do not show the stimulus-selection error itself. The supplementary PDF (Figs. S1 to S5) names neither bird and does not mention the exclusions. Its Fig. S3 shows 19 subjects for songs and 19 for distance calls, which agrees with these cohorts.

The target of the check was written down before the odds ratios were calculated. It was Fig. 1D: song OR 15.5 (95% CI 9.9 to 24.4), distance-call OR 8.4 (95% CI 5.6 to 12.9), 19 of 19 song subjects and 18 of 19 distance-call subjects significant. The notebook's own summary on these cohorts is song 15.54 [9.88, 24.43] and distance calls 8.44 [5.55, 12.85], with 19 of 19 and 18 of 19 significant. Those are the figures printed in the saved notebook, and they round to the paper's. `final_day_cohorts` in [reference.json](reference.json) holds the cohorts, the absent listeners and these figures.

The check departs from what was written down in two ways. First, the odds-ratio formula. The written target adds 0.5 only when a table has a zero cell, as the docstring in the authors' `code/stats.py` describes. Their code adds 0.5 to every cell of every table, and the figures above follow the code. None of the 38 tables has a zero cell, so the formula as written applies no correction. It gives song 16.94 [10.50, 27.33] and distance calls 8.60 [5.63, 13.14], and five of the six printed numbers do not match. The change was made after the target was written. It does not affect the two IDs, which come from the cohort rule alone. Second, with the authors' formula one endpoint still fails: the unrounded upper end for distance calls is 12.845, which rounds to 12.8, while the paper prints 12.9, the one-decimal form of the notebook's 12.85. The target was saved to a scratch file five seconds before `TrialData.csv` was downloaded. Both times come from one machine and nobody else saw the order. Dropping `XXXOra0039F` from the song cohort as well leaves 18 birds and a song OR of 14.8, which is not 15.5.

`XXXBla0054F` still has earlier song trials in the file, and `XXXOra0039F` still has earlier distance-call trials. The learning-curve cells in the notebook filter on the whole ladder, so those trials would still enter that curve. Fig. 1D does not use them. Other odd sets were not used to choose this pair. `XXXOra0039F` has three `SovsSo_4v4` trials, both vocalizers nonrewarded, and she stays in the song cohort of 19. `WhiWhi2526M` has 15 song vocalizers on `SovsSo_8v8_d1` and stays in it.

The sensitivity row drops `XXXBla0054F` from songs only and `XXXOra0039F` from distance calls only. It removes 14 analyzed song trials and 10 analyzed distance-call trials, leaving 413 of the 437. Effects below are percentage points. The listener interval resamples all 20 listeners with replacement, seed 20261225, 10,000 draws, then applies the two drops. All 10,000 draws stayed populated. The percentile indices are the same as in the primary interval.

| | Song | Distance call | Equal weight |
| --- | ---: | ---: | ---: |
| 20 listeners | −1.9 | +4.3 | +1.2 |
| Reconstructed exclusion | +0.5 | +7.3 | +3.9 |

The exclusion interval is −24.5 to +31.2 points. It still covers both signs. The 90-pair range above is unchanged. `stimulus_selection_exclusion` in [reference.json](reference.json) holds the proportions.

These histories were selected retrospectively. Listener resampling does not account for variation across vocalizers or training schedules. An extension could match all first encounters with new renditions on prior exposure count and stage, then hold out entire vocalizers. Reusing these trials would remain exploratory.

**Credit.** Yu et al. (2020), [High-capacity auditory memory for vocal communication in a social songbird](https://doi.org/10.1126/sciadv.abe0440), Fig. 4, and [the authors’ data dictionary](https://github.com/theunissenlab/zebra-finch-memory#trial-data). The fixed-sixth comparison is a Birds2Human reanalysis. Source data are not bundled.
