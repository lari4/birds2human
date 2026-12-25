# Recording register

One recording can sit in two datasets, one bird in two experiments and one call in several overlapping windows. [recording-register.csv](recording-register.csv) lists the units each run has looked at and the units being kept unseen. `python3 scripts/register.py --check` tests that list for leaks. Without `--check` the [script](../scripts/register.py) prints units per run after merging aliases.

The idea follows the [encounter register](https://github.com/DenisSergeevitch/whales2human/blob/main/tools/encounter-register.md) of whales2human. The schema and rules were written separately for birds.

## What a row means

A row with a `run` says that the run saw outcomes from one unit, in one role. A row without a `run` is a declaration about a unit, made before anyone uses it.

| Column | Content |
| --- | --- |
| `date` | Day of the run or declaration as `YYYY-MM-DD`. One date per run. |
| `run` | Run ID from a [LOG.md](../LOG.md) table headed Run. Empty for a declaration. |
| `source` | Source ID from [SOURCES.md](../SOURCES.md), or `synthetic`. |
| `source_version` | Commit, record or figure that pins what was read. |
| `unit_type` | `individual`, `group`, `stimulus_set`, `event`, `recording`, `session`, `site`, `park`, `dataset` or `aggregate`. |
| `unit_id` | The source's own label, copied exactly. For an aggregate, a short name for the published table. |
| `within` | Optional container in the same source, written `unit_type:unit_id`. The container needs a row of its own. |
| `role` | See the next section. |
| `flag` | `non-independent` on a held-out row whose outcomes were already known. Otherwise empty. |
| `alias_group` | Label shared by units that are one bird, recording or event, or that nobody has shown to differ. |
| `units` | How many units the row stands for. Usually 1. |
| `note` | A sentence or two. A `confirmation` row cites its frozen plan here. |

`source`, `unit_type` and `unit_id` identify a unit. The version does not, so one label in two releases of a source is one unit. If a label is unique only inside a container, as bird colors are in S10, prefix it with the container.

An `individual` is a bird whose behavior is the outcome. A `stimulus_set` is the playback material from one caller or one prepared set. A `session` is one recording or playback occasion such as a site-day. An `event` is one annotated sound or clip. An `aggregate` is a published table of counts with no recoverable individuals.

## Roles

| With a run | Meaning |
| --- | --- |
| `development` | Used to fit, tune or choose anything. |
| `exploratory` | Real outcomes examined without a frozen plan. |
| `held-out` | Scored as the test split of the run's plan. |
| `confirmation` | Scored once against a prediction frozen beforehand. |
| `synthetic` | Invented rows with source `synthetic`. No overlap rule applies. |

| Without a run | Meaning |
| --- | --- |
| `sealed` | Kept unseen for a test. Only `held-out` or `confirmation` may use it. |
| `reserved` | Not to be used at all until a reviewed change lifts the reservation. |
| `development` | Open for development work. |
| `unassigned` | Listed so that its aliases and contents are on record. |

The checker enforces `sealed` and `reserved`. The other two declarations inform. Under [AGENTS.md](../AGENTS.md), ACAD may be tested only as a `confirmation` with a reviewed plan.

## Containers and aliases

`within` says that a unit is part of a larger one, such as a site in a park or a bird in a group. A seal or reservation on the larger unit covers everything inside it. Two parts of one container are distinct.

Units sharing an `alias_group` count as one unit everywhere. Use it for a bird with two labels, a recording in two datasets, or a padded clip and its central event. A unit takes the group from any of its rows. An unverified suspicion is also entered as an alias and described in the note. S11 stays grouped with S10 on that basis.

When two containers are aliased, the same material was published twice and the register cannot tell which parts match. Each part of one is presumed to overlap each part of the other. To lift the presumption, replace the container alias with aliases between the parts that match.

## When to add rows

1. **Before scoring, with the [plan](../experiments/PLAN.md).** Declare the units you will test on as `sealed`. The check fails if a logged run has already developed on them. Declarations need no run ID.
2. **When the run enters LOG.md.** Add a row for each unit the run read, at the granularity of its split and its uncertainty unit. Flag a held-out unit `non-independent` when its outcomes were known before the plan, from an earlier run or from a publication. A logged run without rows fails the check.
3. **When two labels turn out to be one unit.** Add the alias group to both.

Where a source has declared `dataset`, `park`, `site` or `group` units, every unit used from it must be one of them or sit within one. That holds for S08, S10 and S11 today.

Copy labels and counts only. Leave out coordinates, local paths, measurements and media. A row may stand for many unlisted units through `units`. The checker then sees one opaque unit. Lift a seal or reservation by editing its row in a reviewed pull request. Git keeps the history.

## What the check guarantees

- The header, vocabularies, dates and counts are valid. No unit appears twice in one run or in two declarations.
- Every source is in SOURCES.md. Every run is in LOG.md and every logged run has rows.
- Each unit has one container and one alias group. An alias group links at least two units.
- No run developed or explored on a sealed unit. No run used a reserved unit.
- Within a run, no test unit overlaps a development or exploratory unit.
- A held-out unit overlapping anything inspected by an earlier run carries the flag. A confirmation unit overlaps nothing inspected earlier. Earlier means an earlier date, or the same date and a higher place in the file.

Two units overlap when they are one unit or aliases, when one contains the other or its alias, or when they sit in two different aliased containers.

## What it cannot see

- Units nobody registered, and overlaps nobody entered as an alias or a container. The script reads this file, LOG.md and SOURCES.md. It never opens data.
- Overlapping windows cut from one recording, unless the recording is the registered unit.
- The inside of an aggregate or of a row with `units` above 1.
- One bird with different labels in two sources, or shared callers across stimulus sets such as those in S06, until someone adds the alias.
- Whether a plan was frozen or reviewed, and outcomes seen outside a logged run.

A pass means the registered history is consistent. It does not certify independence.
