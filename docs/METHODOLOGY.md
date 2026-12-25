# Methodology

How a question becomes a study. The rules below come from the maintainer's research report of 2026-12-25 and are written for H05, the first field question, with notes for the other six. They explain the fields of the [plan template](../experiments/PLAN.md). The working rules for contributors are in [AGENTS.md](../AGENTS.md). Where this page and a theory card or the H05 [audit README](../experiments/h05_chorus/README.md) differ, the card and the README are the record.

The H05 rules here are proposals from the report. No response in a real recording had been scored when this page was written. The [log](../LOG.md) shows the current stage.

## From question to study

| Field in the plan | What has to be decided | H05 |
| --- | --- | --- |
| Claim and rival | Two accounts and the observation that separates them | A free band against a reaction to one neighbor, chorus rhythm and masking for the observer. See the [agenda](RESEARCH_AGENDA.md). |
| Prediction clock | The anchor and what is known by then | The end of an A bout. C is classified from the 200 ms before it. |
| Opportunities | What counts as a chance to respond, including chances with no response | Real endings and matched moments at which A continues, with or without a later B annotation. |
| Split | Development and held-out units | MABI for development. ACAD sealed. HBEF and KAWW reserved. |
| Analysis | One primary contrast, its direction and the unit of uncertainty | A difference of differences. Sites, then days within sites. |
| Failure | A negative control and a stopping condition | Shifted series, swapped direction, other windows. See [stopping conditions](#stopping-conditions). |

## The unit

Before scoring any response, reproduce the basic Powdermill link between frequency overlap and temporal overlap (S07). The coverage count on MABI scores no response and does not wait for that baseline. The field data are Panwar et al. version 2 (S08), where the authors allowed calls less than two seconds apart to be merged. Use MABI rows only. Count the boundaries of one species' bouts. Never join different files unless continuity is certain.

A box can span several calls and hide silence inside it. Its frequency edges can summarize a whole bout. Missed periods are stored apart from confirmed silence.

## Development and sealed units

- **MABI** is the development park. Pairs, bands, windows and thresholds are chosen there.
- **ACAD** is the confirmation park. It stays closed until a reviewed plan is frozen. That covers its annotations, its audio and the ACAD rows in the mixed-park bundle of S08.
- **HBEF and KAWW** are kept for the next check and stay unopened as well.

Choose A and B by their counts and coverage on MABI, before any effect is calculated. Then commit a development plan that fixes the pairs, bands and windows before any B start is scored on MABI. A contrast scored under it is exploratory. The confirmation plan for ACAD is a separate freeze.

If ACAD turns out to share no pairs with MABI, change the status of the study to a feasibility check. Do the same if the contrast cannot be computed for the frozen pairs because one of its four groups (real or false boundary, with C in or out of the band) has no eligible moments, and name the empty groups. That is learned only at the single run under the confirmation plan. Nobody opens or counts ACAD rows earlier to find out. Do not pick a replacement by looking at results.

## The prediction clock for H05

**The band of B.** Fix it beforehand. Take separate B bouts on the development sites and use the medians of their lower and upper frequency edges. For each C box calculate the share of B's bandwidth that C occupies. The proposed thresholds are at least 50% for "in band" and at most 10% for "out of band". Check against development audio how well a rectangular box matches the actual energy. Limit the primary analysis to cases with a single additional C. Where possible, compare the same C species.

**Moments at risk.** Time zero is the end of an A bout that overlaps B's band. B must not be annotated in the last 2 s before zero. Keep the full observation window. Matched control points lie in the same file, where A is sounding and continues until +1.5 s. Match them on time since A began, time since B last sang, chorus activity, site, time from sunrise and signal level where available. Points inside long songs can differ from endings even after matching.

**The primary outcome.** B's first new start falls between +0.5 and +1.5 s. Starts in the first 0.5 s stay in the denominator and are shown separately. For each status of C, calculate the difference between the shares after a real and after a false boundary. Subtract the difference with C in the band from the difference with C out of the band. A positive result agrees with waiting for the band to clear. Show cases without C separately.

**Description and forecast.** The main comparison defines C from the last 200 ms before zero. An alternative would require C to continue after zero. That is closer to the question of an occupied band, but B's own start can interrupt C. Such a condition selects episodes by their future and serves description only. The false boundaries are also defined in retrospect.

The [audit README](../experiments/h05_chorus/README.md) states the matching rule as implemented. It is the record for what the audit matches on. The report's longer list of matching variables, such as chorus activity, time from sunrise and signal level, belongs to the later test of behavior.

## Uncertainty

Weight sites equally. Resample whole sites, then days within them. Keep identical events in one block. One site recorded over many days and many sites recorded once are different amounts of evidence, so count sites, days and their combinations separately.

The same principle holds elsewhere. Keep each male's trials together in H01 and each male's blocks together in H06. Resample whole listeners in H02 and remember that such an interval ignores variation among voices. In H07 take intervals over whole files and days and report the number of groups separately.

## Negative controls

For H05 the report names three.

- Shift whole B series in time within a file.
- Swap the direction of A and B.
- Repeat with another window width.

The [audit of missed detections](FIELD_RESEARCH.md#audit-of-missed-detections-in-existing-recordings) in the field note is a further check. It decides whether a result is about behavior at all.

The other questions have their own.

| Question | Control |
| --- | --- |
| H03 | An additive model fitted with the same smoothing as the combination model. |
| H04 | Removal of any single sound set. |
| H06 | The same notional boundaries in the silent control. |
| H07 | A shift of the second bird's trajectory in time within a continuous recording. A straight-ahead direction of ±15° in place of the lateral one. The reverse transfer from BP02 to BP01, which is not independent. |

## One primary contrast

Declare one primary comparison. When many pairs are searched, control the false discovery rate. Name secondary outcomes as such beforehand, for example wing flicks in H04.

## Guarding against leakage

- Hold out whole biological or recording units. Never split rows at random. This applies to the 64 flocks of H04 and to the events of H07. In H04, sets linked by shared source voices are held out together.
- Group by original recording before building overlapping windows. A padded version of an event duplicates the central event.
- In H02 use the assigned class and never the delivered reward, which depends on the response. Do not select only the trials that were heard to the end.
- Give a model no information from after the anchor. In H07 this excludes sensor data recorded after the event, `overlap` labels and the output of automatic source attribution.
- Do not present an extension on rows already inspected as independent confirmation.

## Stopping conditions

| Question | Stop or narrow the claim when |
| --- | --- |
| H01 | Listener and series identifiers cannot be linked. Report frequencies by condition only. |
| H02 | Discrimination does not grow from four to five examples, or changes only with order. Set the claim aside for this range. A wide interval leaves it unresolved. |
| H03 | No new sample exists for the two untested combinations. Compare forecasts but do not separate movement from place. A difference as small as the one in B03 cannot choose a mechanism. |
| H04 | The sound-set key cannot be recovered. A blocked test is then impossible. If the advantage disappears without one set, make no claim of stable transfer. |
| H05 | MABI has too few sites. Switch to H06 and record the reason. |
| H05 | ACAD shares no pairs with MABI, or one of the four groups of the contrast has no eligible moments for the frozen pairs. Change the status to a feasibility check. |
| H05 | The contrast recomputed from the blind annotation in the audit of missed detections no longer shows the effect, by the rule fixed in the plan. The result then concerns detection of the signal. |
| H05 | The analysis was corrected after the result was seen. Label it and keep another park for confirmation. |
| H06 | The reconstructed phase has an ambiguous offset. Stop the phase analysis. |
| H06 | The intervals in which the bird was present are unknown. Describe only the distribution of phase among recorded starts. Do not carry notional pauses over to the control without checking the schedule. |
| H07 | Timing is uncertain. Stop any analysis of what happened before a call. Missing poses would have to be extracted from the full video using only preceding frames. |
| H07 | Complete sequences are unavailable. The next label then means only the next registered bird. |

The cards under [theories/current](../theories/current/) hold the binding wording.

## How novelty was checked

The search covered publications, supplements and registries of open data as of 2026-12-25. Its main directions were individual recognition and response latency, transfer to new renditions, combinations of tit calls, movement of an object, overlap of song between species and head direction in a group. For each candidate the unit of analysis, the measured response, the control conditions and the transfer to other groups were compared. Preprints were marked separately.

No exact match was found for two tests. One is the test of remaining third-species interference with transfer between parks. The other is the test of mutual lateral orientation before a call in a group. This was a targeted review. A claim of priority would need a repeated search that includes the literature on acoustic communities, masking, multi-voice choruses and related species, and new articles citing the closest work. The [reading list](../LITERATURE.md) makes no claim of priority either.

Search phrases for an update.

```text
heterospecific song onset after offset
multi-species chorus spectral release
third-party acoustic masking
zebra finch partner latency individual ranking
exemplar variability caller recognition
mutual head orientation next caller prediction
alarm call visual search image cross-species generalization
```

[Agenda](RESEARCH_AGENDA.md) · [Roadmap](ROADMAP.md) · [Evidence](EVIDENCE.md) · [Field research](FIELD_RESEARCH.md) · [Experiment log](../LOG.md)
