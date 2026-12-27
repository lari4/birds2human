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

In a LOG.md table whose first header cell is `Run`, every row below the separator names a run. Its first cell starts with the run ID, made of letters, digits, hyphens or underscores. The ID may stand alone or be followed by a space and a description, and the cell may be a link whose text starts that way. `B01`, `B01 · correction, 2026-12-25` and a link with the text `B01 · response latency` all name run B01. Rows that repeat an ID, such as a correction, belong to that one run. A new run needs a new ID. Any other first cell, such as `**B01**`, `B01: latency` or an empty one, stops the check with an error that names the line.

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
| `sealed` | Kept unseen for a test. Only `held-out` or `confirmation` may use it. A sealed `park` admits `confirmation` only. |
| `reserved` | Not to be used at all until a reviewed change lifts the reservation. |
| `development` | Open for development work. |
| `unassigned` | Listed so that its aliases and contents are on record. |

The checker enforces `sealed` and `reserved`. The other two declarations inform. Under [AGENTS.md](../AGENTS.md), ACAD may be tested only as a `confirmation` with a reviewed plan. The checker therefore refuses `held-out` for a sealed park and for every unit that overlaps it. It cannot tell whether the plan cited in the note was reviewed.

## Containers and aliases

`within` says that a unit is part of a larger one, such as a site in a park or a bird in a group. A seal or reservation on the larger unit covers everything inside it. Two parts of one container are distinct.

Units sharing an `alias_group` count as one unit everywhere. Use it for a bird with two labels, a recording in two datasets, or a padded clip and its central event. A unit takes the group from any of its rows. An unverified suspicion is also entered as an alias and described in the note. S11 was grouped with S10 on that basis. A05 has since matched one recording by name, and the rest is still unchecked.

When two containers are aliased, the same material was published twice and the register cannot tell which parts match. Each part of one is presumed to overlap each part of the other. An alias of a part counts as that part, so a recording in a third dataset that is aliased to a file in one release overlaps every part of the other release.

Two units are cleared of the presumption when one container of the alias group is known to hold them both. They are then two parts of that container. BP01 and BP02 within `v33da` stay distinct when BP02 also has an aliased label within `v33da_pp`. To lift the presumption elsewhere, alias the parts that match, or replace the container alias with such aliases.

## When to add rows

1. **Before scoring, with the [plan](../experiments/PLAN.md).** Declare the units you will test on as `sealed`, unless a logged run has already inspected them. Those stay unsealed and are flagged in step 2. The check fails if a logged run has developed or explored on a sealed unit. Declarations need no run ID. In a source with no declared park or dataset, the first declared `group` or `site` makes declared groups and sites the only homes. When you seal one there, also declare the other groups or sites that the source's rows use, or declare a dataset and place every row of that source within it.
2. **When the run enters LOG.md.** Add a row for each unit the run read, at the granularity of its split and its uncertainty unit. Flag a held-out unit `non-independent` when its outcomes were known before the plan, from an earlier run or from a publication. A logged run without rows fails the check.
3. **When two labels turn out to be one unit.** Add the alias group to both.

Where a source has declared `dataset`, `park`, `site` or `group` units, every unit registered from it, used or declared, must be one of them or sit within one. Where the source declares a `park` or a `dataset`, only those count, so a declared `site` or `group` names its park or dataset too. Where it declares a `park`, only parks count, so a `dataset` names its park as well and an archive that spans several parks, as DatasetSIMR does in S08, cannot be a unit. Register its material by site within each park. A unit's own `within` chain must lead there. Declaring a unit does not place it, and neither does an alias, a `recording` or a `session`. That holds for S08, S10 and S11 today.

Copy labels and counts only. Leave out coordinates, local paths, measurements and media. A row may stand for many unlisted units through `units`. The checker then sees one opaque unit. Lift a seal or reservation by editing its row in a reviewed pull request. Git keeps the history.

## What the check guarantees

- The header, vocabularies, dates and counts are valid. Every quoted field is closed. No unit appears twice in one run or in two declarations.
- Every source is in SOURCES.md. Every run is in LOG.md. Every row of a LOG.md table headed Run yields a run ID, and every logged run has rows.
- Each unit has one container and one alias group. An alias group links at least two units.
- In a source with declared containers, every registered unit sits within one.
- No run developed or explored on a sealed unit. No run scored a sealed park as `held-out`. No run used a reserved unit.
- Within a run, no test unit overlaps a development or exploratory unit.
- A held-out unit overlapping anything inspected by an earlier run carries the flag. A confirmation unit overlaps nothing inspected earlier. Earlier means an earlier date, or the same date and a higher place in the file.

Two units overlap when they are one unit or aliases, or when one contains the other. Two units also overlap when both sit in containers of one alias group and no single container of that group holds both. A container overlaps whatever a registered unit inside it overlaps, so registering a dataset, group or session as a whole hides nothing that is registered within it. A dataset therefore overlaps another dataset that holds an alias of one of its recordings. In each case a unit stands for all its aliases, and its containers include those of its aliases and of the containers themselves.

## What it cannot see

- Units nobody registered, and overlaps nobody entered as an alias or a container. Two containers that share an unregistered recording look distinct. The script reads this file, LOG.md and SOURCES.md. It never opens data.
- Overlapping windows cut from one recording, unless the recording is the registered unit.
- A run logged outside a table headed Run, or in a table row that does not start with `|`.
- The inside of an aggregate or of a row with `units` above 1.
- One bird with different labels in two sources, or shared callers across stimulus sets, until someone adds the alias. A04 found none in S06, by the article's own table.
- Whether a plan was frozen or reviewed, and outcomes seen outside a logged run.

A pass means the registered history is consistent. It does not certify independence.
