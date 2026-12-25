# Field note · detectability and a passive-recording check

A design note. It covers two things from the maintainer's research report of 2026-12-25. The first is how to check for errors of audibility in existing recordings. The second is a possible independent check with new passive recordings.

**Status.** The audit of existing recordings belongs to phases 4 and 6 of the [roadmap](ROADMAP.md) and is part of the work on H05. The check with new recordings is a proposal only, and it is not part of the agent workflow. The project has no field site and has collected no recordings. [AGENTS.md](../AGENTS.md) limits the agent workflow to authorized existing recordings and tables, and it does not instruct field playback, animal handling or new disturbances. New recording would be led by people, would be passive only and would need its own authorization.

## Why detectability comes first

The H05 question has a rival that no reanalysis of annotation tables can remove. B may become easier to hear when A and C stop. An annotator then marks a B start after the pause although B began earlier. The contrast would look like behavior and would be a property of the annotation.

The same concern applies elsewhere. A box can span several calls and hide silence. A missing label is not observed silence. In H04, parts of a call sequence can differ in audibility under noise, which could change the response by itself in future recordings.

## Audit of missed detections in existing recordings

This is the report's main condition for any conclusion about behavior in H05.

1. Fix the sampling rule in the plan before anyone listens, including the number of windows per group and the seed. Draw windows at random from all four combinations of "A ends or A continues" and "C in band or C out of band". Include windows that carry no B annotation.
2. Two annotators mark B starts independently. They see neither the source table nor the hypothesis. The plan says how their disagreements are resolved.
3. For each audited window, determine the primary outcome again from the blind annotation. The outcome is defined in the [methodology](METHODOLOGY.md): B's first new start falls between +0.5 and +1.5 s. A newly found earlier start can change which start is first. A start found in the 2 s before zero can make a window ineligible, and the plan says beforehand how such a window is handled.
4. Compute the primary contrast twice over the audited windows, once from the original annotation and once from the blind one. Use the same four groups, the same denominators and the same site weights for both.
5. If the corrected contrast no longer shows what the original showed, by the rule fixed in the plan, the result concerns detection of the signal.

Do not compare a share of missed starts with the contrast. The share is taken over B starts. The contrast is a difference of differences of shares over all eligible windows. The two have different denominators.

During development the windows come from MABI. Windows from ACAD are drawn only in Phase 6, under the frozen and reviewed confirmation plan.

Two limits remain. Agreement between annotators does not exclude a B song that the interference hid completely. And the audit needs audio, which is used under the terms of its source and stays outside Git. Audio from the sealed park is opened only under that frozen and reviewed confirmation plan.

Check also, on development audio, how well a rectangular box matches the actual energy in the recording, since the band conditions are computed from box edges.

## A possible independent check with two passive recorders

A single microphone cannot say whether B was silent or merely inaudible. Two can, within limits.

**Design.**

- Two synchronized passive recorders with partly overlapping audible zones.
- Check the clocks and their drift before the main season.
- At several plots, record equal intervals relative to sunrise.
- Log weather and wind. Log intermittent noise such as passing traffic as a source of disturbance.
- Choose common local species from a pilot.

**The key question for the second microphone.** Had B already started during A, although the first microphone picked it up only after the pause?

**What to account for.** The delay of sound travelling between the two points, and coincidences that cannot be assigned to one singer. The outcome windows in H05 are fractions of a second, so the delay has to be estimated from the geometry and kept in the comparison.

**What it would and would not show.**

| Use | Requirement |
| --- | --- |
| A direct test of the audibility error | Two synchronized recorders at one plot, as above. |
| An independent check of the behavior | Different points and different days. |

Any such study would need its own plan, written with the [plan template](../experiments/PLAN.md) before anyone listens to the recordings, and would be judged by the [evidence criteria](EVIDENCE.md).

## Conditions for any recording

- Passive observation only. No playback of alarm calls or of any other sound.
- Stay away from nests.
- Do not publish coordinates. Keep sensitive locations out of Git, issues and pull requests.
- Do not publish or commit recordings of human conversations.
- Keep raw media out of Git. Record versions, dates and access steps in the [source ledger](../SOURCES.md) once data exist.
- Obtain authorization for the recording itself before it starts. A contributor's permission to open a pull request does not cover it.

## Where this sits in the roadmap

The audit of missed detections belongs to phases 4 and 6 of the [roadmap](ROADMAP.md). In Phase 4 it runs on MABI audio. In Phase 6 it runs on ACAD audio, and the exit gate of that phase requires its result. The two-recorder check comes after the route. It is one way to test the strongest remaining rival once the analysis of existing recordings is reported.

[Agenda](RESEARCH_AGENDA.md) · [Roadmap](ROADMAP.md) · [Methodology](METHODOLOGY.md) · [Evidence](EVIDENCE.md) · [Experiment log](../LOG.md)
