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

The original analysis excluded a different female in each modality for stimulus-selection errors. We could not verify the two IDs. Our primary calculation includes all 20 listeners. Across the 90 possible ordered exclusions the mean ranges from −4.2 to +5.1 points. The delayed test includes just two listeners.

These histories were selected retrospectively. Listener resampling does not account for variation across vocalizers or training schedules. An extension could match all first encounters with new renditions on prior exposure count and stage, then hold out entire vocalizers. Reusing these trials would remain exploratory.

**Credit.** Yu et al. (2020), [High-capacity auditory memory for vocal communication in a social songbird](https://doi.org/10.1126/sciadv.abe0440), Fig. 4, and [the authors’ data dictionary](https://github.com/theunissenlab/zebra-finch-memory#trial-data). The fixed-sixth comparison is a Birds2Human reanalysis. Source data are not bundled.
