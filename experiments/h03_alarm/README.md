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

## Published counts 2026-12-28

The 28 cells below were compared with the papers after the counts had been written down from the sources. The task text the checker worked from already gave the approach and trial totals (25 of 84 and 22 of 93), the 12 trials per Japanese tit condition and the seven coal tit trial counts. Only the split of approaches across cells was written down without knowing the values in the file. Japanese tit approaches and trial counts are the fractions in the S04 results text. Coal tit trial counts are the sample sizes printed under the bars in S05 Fig. 2. Coal tit approaches are read off the bar heights in that figure, not from printed numbers: each height matches one integer count, and neighbouring counts are at least 5 percentage points apart. The file calls the swinging movement `shrub`. S04 describes that movement as swinging from a low shrub, and S05 Fig. 2 labels it "Swinging on a shrub". No count was changed. This check adds no evidence.

| Cell | Repository | Found | Where | Match |
| --- | --- | --- | --- | --- |
| Japanese tit, trunk, snake, approaches | 11 | 11 | S04 results text | yes |
| Japanese tit, trunk, snake, trials | 12 | 12 | S04 results text | yes |
| Coal tit, trunk, snake, approaches | 10 | 10 | S05 Fig. 2 bar height | yes |
| Coal tit, trunk, snake, trials | 13 | 13 | S05 Fig. 2 label | yes |
| Japanese tit, trunk, general, approaches | 1 | 1 | S04 results text | yes |
| Japanese tit, trunk, general, trials | 12 | 12 | S04 results text | yes |
| Coal tit, trunk, general, approaches | 2 | 2 | S05 Fig. 2 bar height | yes |
| Coal tit, trunk, general, trials | 18 | 18 | S05 Fig. 2 label | yes |
| Japanese tit, trunk, recruitment, approaches | 2 | 2 | S04 results text | yes |
| Japanese tit, trunk, recruitment, trials | 12 | 12 | S04 results text | yes |
| Coal tit, trunk, recruitment, approaches | 2 | 2 | S05 Fig. 2 bar height | yes |
| Coal tit, trunk, recruitment, trials | 13 | 13 | S05 Fig. 2 label | yes |
| Japanese tit, ground, snake, approaches | 10 | 10 | S04 results text | yes |
| Japanese tit, ground, snake, trials | 12 | 12 | S04 results text | yes |
| Coal tit, ground, snake, approaches | 7 | 7 | S05 Fig. 2 bar height | yes |
| Coal tit, ground, snake, trials | 13 | 13 | S05 Fig. 2 label | yes |
| Japanese tit, ground, general, approaches | 0 | 0 | S04 results text | yes |
| Japanese tit, ground, general, trials | 12 | 12 | S04 results text | yes |
| Coal tit, ground, general, approaches | 1 | 1 | S05 Fig. 2 bar height | yes |
| Coal tit, ground, general, trials | 12 | 12 | S05 Fig. 2 label | yes |
| Japanese tit, shrub, snake, approaches | 1 | 1 | S04 results text | yes |
| Japanese tit, shrub, snake, trials | 12 | 12 | S04 results text | yes |
| Coal tit, shrub, snake, approaches | 0 | 0 | S05 Fig. 2 bar height | yes |
| Coal tit, shrub, snake, trials | 12 | 12 | S05 Fig. 2 label | yes |
| Japanese tit, shrub, general, approaches | 0 | 0 | S04 results text | yes |
| Japanese tit, shrub, general, trials | 12 | 12 | S04 results text | yes |
| Coal tit, shrub, general, approaches | 0 | 0 | S05 Fig. 2 bar height | yes |
| Coal tit, shrub, general, trials | 12 | 12 | S05 Fig. 2 label | yes |

S04 Fig. 3 states 12 trials in each treatment. S05 Supplement Table S1 fits snake versus general alarm calls and trunk versus ground, and states n = 56, which is the sum of those four coal tit denominators (13 + 18 + 13 + 12).

Recruitment with the stick on the ground, and recruitment with the stick swinging, are not in the file. S04 did not run them: Experiment 2 was two call types by two movements, and the results text gives 0/12 where a tested cell had no approaches. S05 Fig. 2 has the same seven cells and draws the tested zeros on the axis. The S05 results and methods text was not read, so the coal tit approach counts were not checked against any values printed there, and that paper's own sentence on the two missing cells was not checked. The Mendeley zip was not downloaded. Fig. 2 and Table S1 do not name a stimulus recording, a site, or a flock.
