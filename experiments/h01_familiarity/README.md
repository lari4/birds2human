# H01 · Which female did the listener know?

[Gomez-Guzman, Vallentin and Benichov (2026)](https://doi.org/10.1371/journal.pcbi.1014024) showed that male zebra finches responded faster to familiar calls, including a female-only comparison. We ask how often one simple rule identifies a familiar female among the voices offered to one male.

## Reproduce from the repository root

Download [the authors' workbook](https://github.com/vallentinlab/SocialContext_calls_HVC/blob/302813b411c1b21c70683baf10226caf873730c0/Manucript_Data.xlsx) as raw bytes. Keep its original spelling. The run verifies its Git blob before reading the first sheet.

```sh
python3 experiments/h01_familiarity/run.py ../Manucript_Data.xlsx
```

From `Fig1_d,e,f`, keep 26 female playback rows (`StF`) out of 45 summaries. A panel is a listener with one particular set of candidate calls. Pick the shortest mean onset-to-onset latency, giving ties no credit. Define the gap as the mean of the other female latencies minus the familiar latency in milliseconds. Each panel gets one vote.

## What survived?

The fastest response picked the familiar female in 3/4 four-voice panels and 4/5 two-voice panels. Mean advantage was 36.2 ms and median advantage 18.4 ms. The two repeated males M324 and M325 each contributed twice. Keeping just one panel for each gives 5 or 6 hits among 7 males, depending on the selection.

Reassign familiar labels within identical candidate sets while keeping their frequencies. Of 4! × 10 possible allocations, 8 give at least seven hits. These are descriptive comparisons. Familiarity was not necessarily randomized this way and outcomes were seen before this analysis.

The secondary rule centers each male's latencies, then subtracts the mean centered latency to each voice among other listeners with the same candidate set. It gives 8/9 hits, still 5–6/7 after removing repeat panels. It uses other listeners' responses and has no independent validation. The [full sensitivity table](reference.json) names the omitted panels.

Aggregates cannot recover responses that never occurred. The [next test](../../theories/current/h01.md) separates a mate from a merely familiar bird in an independent study. This pilot alone cannot do that.

## Leave one male out

Added 2026-12-25 for [#12](https://github.com/lari4/birds2human/issues/12). This is a sensitivity check on the nine panels already reported above, so it stays exploratory. It is no new test. The 7/9 result and the figures above stand as written.

The same command now also prints `panel_gaps` and `leave_one_male_out`. The recorded output is in [reference.json](reference.json). A panel belongs to the male named before the first underscore of its label, so M324_2 is a second panel of M324.

Each panel's own result with all nine kept. A hit means the familiar female drew the shortest latency. The gap is the mean of the other female latencies minus the familiar latency.

| Panel | Male | Voices | Hit | Gap, ms | Voice-adjusted hit | Voice-adjusted gap, ms |
| --- | --- | --- | --- | --- | --- | --- |
| M322 | M322 | 4 | yes | 157.0 | yes | 150.3 |
| M324 | M324 | 4 | yes | 24.3 | yes | 52.9 |
| M324_2 | M324 | 2 | yes | 17.4 | yes | 4.9 |
| M325 | M325 | 4 | yes | 63.1 | yes | 76.5 |
| M325_2 | M325 | 2 | no | −6.1 | yes | 9.2 |
| M373 | M373 | 2 | yes | 5.1 | no | −10.4 |
| M380 | M380 | 2 | yes | 18.4 | yes | 39.7 |
| M878 | M878 | 4 | no | −10.2 | yes | 32.5 |
| M982 | M982 | 2 | yes | 57.0 | yes | 54.4 |

M322 has the largest gap under both rules. His 157.0 ms is 48% of the sum of the nine plain gaps.

Drop every panel of one male, then score the rest. Both panels of M324 go together, and both of M325.

| Male dropped | Panels dropped | Panels left | Hits | Mean gap, ms | Median gap, ms | Voice-adjusted hits | Voice-adjusted mean gap, ms | Voice-adjusted median gap, ms |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| None | None | 9 | 7 | 36.2 | 18.4 | 8 | 45.6 | 39.7 |
| M322 | M322 | 8 | 6 | 21.1 | 17.9 | 7 | 28.0 | 34.9 |
| M324 | M324, M324_2 | 7 | 5 | 40.6 | 18.4 | 5 | 53.0 | 41.1 |
| M325 | M325, M325_2 | 7 | 6 | 38.4 | 18.4 | 6 | 46.6 | 44.8 |
| M373 | M373 | 8 | 6 | 40.1 | 21.3 | 8 | 53.5 | 49.0 |
| M380 | M380 | 8 | 6 | 38.5 | 20.8 | 6 | 44.1 | 40.0 |
| M878 | M878 | 8 | 7 | 42.0 | 21.3 | 7 | 50.1 | 47.1 |
| M982 | M982 | 8 | 6 | 33.6 | 17.9 | 7 | 44.8 | 30.2 |

Across the seven omissions the plain rule gives between 5/7 and 7/8 hits. Its mean gap ranges from 21.1 to 42.0 ms and its median gap from 17.9 to 21.3 ms. The low end of the mean is the run without M322. The other six omissions keep it between 33.6 and 42.0 ms. So about 15 ms of the 36.2 ms mean rests on one male. Without him the hits go from 7/9 to 6/8 and the median from 18.4 to 17.9 ms.

The voice-adjusted rule gives between 5/7 and 8/8 hits. Its mean gap ranges from 28.0 to 53.5 ms and its median gap from 30.2 to 49.0 ms. Dropping a male also removes him from the estimate of each voice's effect, so the adjusted latencies change for the remaining listeners with the same candidate set. A set that loses no panel is unaffected. M324 and M325 each have a panel in both sets. Answers change in three of the seven runs. Without M324, M878 becomes a miss, so the rerun gives 5/7 where 6/7 would remain. Without M380, M324_2 becomes a miss, which gives 6/8 where 7/8 would remain. Without M982, M325_2 becomes a miss and M373 a hit. These two cancel, so the total stays at 7/8. The plain rule has no such dependence.

The seven omissions share most of their panels, so these ranges are not intervals. Outcomes were seen before this analysis. Seven males cannot show that either rule generalizes, whatever the table shows.
