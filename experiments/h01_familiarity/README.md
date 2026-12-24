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
