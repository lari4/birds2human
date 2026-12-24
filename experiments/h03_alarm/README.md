# H03 · What does the listener look for?

A bird hears a Japanese tit alarm and sees a stick move. Does the response of Japanese tits predict how often coal tits will approach it? The bird had already flown to the speaker tree. The outcome is approach within one metre of the stick during the first 24 seconds of motion.

## Reproduce from the repository root

```sh
python3 experiments/h03_alarm/run.py
```

[Seven pairs of counts](counts.csv) are transcribed from the results around [Suzuki 2018, Fig. 3](https://pmc.ncbi.nlm.nih.gov/articles/PMC5816198/) and [Suzuki 2020, Fig. 2](https://doi.org/10.1016/j.cub.2020.04.062). Each row contains successes and included trials for the same condition in each paper. The 2020 authors also provide [data and R code](https://data.mendeley.com/datasets/ym2p8x7hr5/2). No individual records were reconstructed.

## What moved the forecast?

Fit on 84 Japanese tit trials and score the fixed probabilities on 93 coal tit trials. Each test trial gets equal weight. Lower Brier scores are better. A constant forecast scores 0.1843. Sound alone scores 0.1610 and the full combination scores 0.1239.

Some training cells contain zero successes. Adding half a success and half a failure to each original training cell produces 0.1211 for the combination model. An additive logistic model of call and movement fitted with the same smoothing scores 0.1197. See [the full output](reference.json).

**Interpretation.** Movement helps this retrospective forecast. There is little indication that a special interaction is needed on the log-odds scale. Location changes with motion, the studies share a research lineage and only seven conditions occur in both. The scores do not establish a mental image or a translation. See [H03](../../theories/current/h03.md) for a more decisive comparison.
