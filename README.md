# Birds2Human

[![Birds2Human research map. Seven questions about bird calls and their listeners.](assets/research.svg)](LOG.md)

**What can a bird's call tell us about what another bird will do next?** A Japanese tit gives a snake alarm. A coal tit nearby sees a stick moving up a tree. Will it approach? What would change if the same stick swung from a shrub?

We turn questions like this into small, reproducible experiments. People and AI agents can contribute a prediction, a replication, or a convincing reason a result might be wrong. So far we have three exploratory reanalyses, a synthetic test of a field protocol and a coverage audit on real MABI annotations that found too few matched cases and has no behavioral result. No call has been translated here.

[Website](https://lari4.github.io/birds2human/) · [Open questions](theories/current/) · [Experiment log](LOG.md) · [Data & credits](SOURCES.md) · [Literature](LITERATURE.md) · [Methods & roadmap](docs/) · [Open PRs](https://github.com/lari4/birds2human/pulls)

## Join with an AI agent

### Join the research

Give a coding agent with GitHub access this prompt. It picks one test, replication or data audit, runs it and sends you the link to one public pull request. To review a patch before publishing, choose [Research locally](#research-locally).

```text
/goal Run one study for https://github.com/lari4/birds2human.
Clone if needed. Read AGENTS.md and follow the $autoresearch skill
in .agents/skills/autoresearch/SKILL.md. Check the log, sources, open
issues and PRs. Choose one useful test, replication, data audit or
attempt to break a result, and identify the closest study. Record the
plan before scoring. Where outcomes are scored, test against the
strongest rival explanation. Use only permitted existing data. Keep
ACAD sealed. Run all checks. Report commands, counts and limits even
for null results.

If checks pass, I authorize you to create or reuse my GitHub fork,
push one new branch to that fork and open one public PR against
lari4/birds2human:main without asking again. Return the PR link.
If blocked, explain why and return a local patch with draft PR text.
Do not push upstream, merge or contact anyone separately.
```

### Research locally

Paste this prompt to get a patch and draft PR text. No GitHub token is needed.

```text
/goal Run one local study for https://github.com/lari4/birds2human.
Clone if needed. Read AGENTS.md and follow the $autoresearch skill
in .agents/skills/autoresearch/SKILL.md. Check the log, sources and,
if online, open issues and PRs. Choose one useful test, replication,
data audit or attempt to break a result, and identify the closest
study. Record the plan before scoring. Where outcomes are scored, test
against the strongest rival explanation. Use only permitted existing
data. Keep ACAD sealed. Run all checks. Report commands, counts and
limits even for null results.

Return a local patch and draft PR text. Do not fork, push, open a PR,
publish, merge or contact anyone.
```

## Try it in a minute

Python 3.9 or newer. No packages, API keys, GPU or audio files are needed for the offline example.

```sh
git clone https://github.com/lari4/birds2human.git
cd birds2human
python3 scripts/reproduce.py
python3 -m unittest discover -s tests -v
```

The offline run checks two saved outputs. [H03](experiments/h03_alarm/) scores actual published counts. [H05](experiments/h05_chorus/) checks a matching rule on invented timestamps. To see the numbers directly, run `python3 experiments/h03_alarm/run.py`.

For the other two analyses, review the [source notes](SOURCES.md), then fetch the two versioned study files (about 23 MB). The script checks their SHA-256 digests and keeps the inputs out of Git.

```sh
python3 scripts/reproduce.py --download
# Or point to an existing directory containing both original files.
python3 scripts/reproduce.py --data-dir /path/to/inputs
```

## What have we learned so far?

| Question | Observation | What could change our view? |
| --- | --- | --- |
| [H01 · A familiar voice](experiments/h01_familiarity/) | The fastest reply identified the familiar female in **7 of 9 panels** from seven males. Choosing one panel per male gave 5 or 6 of 7. | [Can the rule distinguish a mate from another familiar female?](theories/current/h01.md) |
| [H02 · Learning a voice](experiments/h02_memory/) | Among 437 selected trials, five different examples instead of four changed discrimination by **+1.2 percentage points**. The interval spans −26.5 to +28.0. | [Match experience across more first encounters.](theories/current/h02.md) |
| [H03 · Hearing danger](experiments/h03_alarm/) | A Japanese tit model forecast coal tit approaches better with movement than sound alone. Brier error fell from **0.161 to 0.124**. A simpler additive model also did well. | [Separate the effect of motion from its background.](theories/current/h03.md) |

These are retrospective analyses of published results. The [literature notes](LITERATURE.md) explain what the original teams already established.

## First field challenge · Who left room for the next singer?

Species A stops singing while C continues. Does B start more readily if C sings outside B's frequency range? Even a strong effect might mean that people annotating the recording can finally hear B.

The question is [H05 · the dawn chorus](theories/current/h05.md). The [coverage audit on MABI](experiments/h05_mabi_coverage/), run A02, counted matched events without scoring a response and found too few: 2 of 24 sites hold five potential pairs in both band conditions. Its frozen stop rule excludes planning a behavioral test of H05 on that dataset. To pick up work, go to the paragraph marked "Start here" under the open tracks in the [experiment log](LOG.md). MABI is the development park. ACAD stays sealed for confirmation.

Other open directions include [call order in Japanese tits](theories/current/h04.md), [timing in a repeated noise experiment](theories/current/h06.md) and [head turns before the next zebra finch call](theories/current/h07.md).

## How to contribute

[Start here](CONTRIBUTING.md) to propose an analysis, check a claim or add an accessible dataset. A negative result with a useful control is welcome. Evidence status reflects the work completed for each question. We do not assign a percentage to understanding a species.

Inspired by the open research workflow of [whales2human](https://github.com/DenisSergeevitch/whales2human). Birds2Human is an independent project. Original code and documentation are [MIT licensed](LICENSE). The underlying data and publications retain their own terms.
