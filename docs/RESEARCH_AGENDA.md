# Research agenda

Seven questions about a listener: what it heard, what it could see and what it did next. This page records what the original authors already published, what remains open, which explanations compete for each effect and what would change our view. It carries over the reasoning of the maintainer's research report of 2026-12-25. No call has been translated here.

Four labels are kept apart.

- **Published** — a result reported by the original authors. The [reading list](../LITERATURE.md) has the references.
- **Reanalysis** — a retrospective calculation in this repository on published data, made after reading the publication. Runs B01–B05 in the [experiment log](../LOG.md) are reanalyses.
- **Synthetic** — a software check on invented rows. It shows that code behaves as intended and nothing about birds. Run A01 is synthetic.
- **Proposed** — a test nobody has run yet. Each section lists these under **Open**.

The stage of each question is recorded in the [log](../LOG.md), which also defines the stages. Sources are cited by their IDs in the [source ledger](../SOURCES.md).

## What counts as a result

The unit of analysis is an episode with a defined listener, a context and a possible response. A useful conclusion sounds like "with this call and this movement of the object, the probability of approach rose". A conclusion about meaning needs more. Startle, general activity, familiarity and acoustic salience have to be excluded separately.

| What is known | What it lets us ask | Where the limit lies |
| --- | --- | --- |
| Who called and when | Whose turn is predictable after accounting for rhythm? | The next caller may be reacting to the shared situation. |
| Who heard which signal | Does a listener recognize a familiar bird from a new example? | Familiarity with an individual must be separated from familiarity with one recording. |
| What the listener saw at that moment | Does the response to one object change when the sound changes? | The behavior fits several mechanisms of perception. |
| What the experimenters changed | Do birds distinguish order, source or interference? | Even a causal change in behavior does not establish a literal translation. |

## The seven questions at a glance

| Question | Possible contribution beyond the publications | Main obstacle |
| --- | --- | --- |
| [H05 · Third species](../theories/current/h05.md) | Show that the effect of A ending depends on the interference that remains and carries over between parks. | Missed B sounds and few comparable triples. |
| [H06 · Period](../theories/current/h06.md) | Separate attachment to a boundary from a change in overall activity across cycles. | Phase and the time the bird was present. |
| [H01 · Familiarity](../theories/current/h01.md) | Check whether the mate's rank holds for individual listeners. | Few birds and differing protocols. |
| [H02 · Examples](../theories/current/h02.md) | Separate the number of presentations from the variety of experience. | Few repeats and two exclusions. |
| [H03 · Movement](../theories/current/h03.md) | Separate general conspicuousness from a match with the signal. | A strong conclusion needs new conditions. |
| [H04 · Order](../theories/current/h04.md) | Test transfer to an entirely new sound set. | All 16 public sets have been scored, and a two-by-two design leaves two accounts standing. |
| [H07 · Orientation](../theories/current/h07.md) | Estimate how informative synchrony is before the first call. | Clocks, pose coverage and the number of groups. |

## H01 · A familiar voice

**Published.** In [Gomez-Guzman et al.](https://doi.org/10.1371/journal.pcbi.1014024) (S01) a male lived with a female for at least five days. Over the next four days he heard short stack contact calls in pseudorandom order. Males answered familiar calls faster on average. The difference also held when only female voices were compared. The authors report about 80% in a binary classification from three features. [D'Amelio et al.](https://doi.org/10.1038/s41598-017-05982-x) (S02) add a harder contrast with a mate, another familiar female and an unfamiliar one. A group advantage for the mate among male listeners is already shown for stack calls in their second trial.

**Reanalysis.** [B01](../experiments/h01_familiarity/README.md) asks a different question. Can the shortest mean latency pick the familiar female among the voices offered to one male? [B05](../experiments/h01_mate_test/README.md) applies the same rule to the six males of S02: mates first for 4 of 6 in each trial, inconclusive under its frozen rule.

**Open.** Whether one rule chosen beforehand carries over to individual listeners in both S02 trials, including the less successful first one: B05 scored it and six listeners did not settle it. Still open on S02: whether a male knows the bird or her three recorded calls ([A10](../experiments/h01_stimulus_names/README.md) found that a mate is always the same three files, and that one order of the six recordings, fitted on the first trial, picks the fastest female in the second as often as the mate rule does (4 of 6)), whether order explains the second trial, and whether a faster mean is more than more calling. The [card](../theories/current/h01.md) states the test. The report adds three working rules.

- Check that the archive keeps identifiers for male, series, category and call type, with trials A and B separate. Do not mix a whole-series mean with its first and last 30 presentations.
- Fix the unadjusted minimum of mean latency before analysis. The null share of 1/3 applies only if the three females had equal chances.
- Publish the paired comparison with the merely familiar female as well. Analyze silence separately. If unanswered presentations are available, use time to first reply with the window capped at 1.5 s.

**Competing explanations.**

- One voice prompts fast replies from almost every listener. The adjustment in B01 addresses this but uses other listeners' responses.
- The male knows the recording, not the bird. Several recordings of each voice are needed.
- Ordinary familiarity is enough and the pair bond adds nothing.
- A few panels carry the result. In the report's table one male accounts for a large part of the mean advantage, and two males contributed two panels each.
- Tables of averages hide the trials with no reply.

**What would change our view.** If the rule works only against unfamiliar females, or only in trial B, it is no stable marker of a pair bond. Success in both trials would still be a reproduction on another sample whose group results are already known. Confirmation needs new pairs and several recordings of each voice.

## H02 · Learning a voice

**Published.** In [Yu et al.](https://doi.org/10.1126/sciadv.abe0440) (S03) zebra finches could peck a key to interrupt a playback. Some voices were paired with a food reward and others were not. After several examples the birds also distinguished renditions they had not heard. Fig. 4 of the paper looks at the order in which new renditions appeared. [Elie and Theunissen](https://doi.org/10.1038/s41467-018-06394-9) showed that identity signatures depend on call type, so songs and distance calls should be analyzed separately.

**Reanalysis.** [B02](../experiments/h02_memory/README.md). Auditing the file sharpened the question. Among the novel sixth presentations no history contains five repeats of one rendition. The real comparison is five distinct examples against four distinct examples and one repeat.

**Open.** The effect of variety at an equal number of presentations. The report proposes using all first encounters with new renditions at comparable prior exposure, with a binary interruption outcome, an interaction of assigned class and variety, adjustments for stage, call type, training order, time since the last presentation and accumulated experience, and random effects for listener and voice. One whole voice stays out of fitting.

**Competing explanations.**

- The bird interrupts everything more often as training goes on. Discrimination is a difference of two rates for this reason.
- Presentation order or count changes together with variety.
- The playback schedule may react to earlier interruptions. This has to be checked.
- A change of reward class between call types cannot be separated from voice properties. Within a call type the class of each voice is balanced across listeners. In the initial ladders every voice is rewarded for ten listeners and nonrewarded for the other ten, for songs and for distance calls. Only six callers are represented by both call types. For every listener the same four switch class between songs and distance calls and the same two keep it. A direct test of transfer between call types needs that keep-or-switch status to vary across listeners. These assignments were recounted for this page from the pinned S03 file, over the 84,495 trials of the initial ladders, without reading any outcome. The recount is not a logged run.

**What would change our view.** If discrimination does not grow from four to five distinct examples, or changes only with order, the variety claim is set aside for this range. A wide interval means too little power. The `MonthLater` condition has 3,254 rows from two birds. It can describe two individual histories and nothing about a typical rate of forgetting.

## H03 · Hearing danger

**Published.** Suzuki tested [Japanese tits](https://doi.org/10.1073/pnas.1718884115) (S04) and [coal tits](https://doi.org/10.1016/j.cub.2020.04.062) (S05). Both heard recordings of Japanese tits. The focal bird was the first to arrive at the speaker tree. The outcome was an approach within one metre of a moving stick during the first 24 seconds of movement. Seven conditions occur in both studies. Two combinations with the recruitment call were never tested. An untested combination is not a count of zero.

**Reanalysis.** [B03](../experiments/h03_alarm/README.md) transfers frequencies from the 2018 study to the 2020 study.

**Open.** Whether the match between movement and signal matters. Compare two models chosen in advance on new conditions. One adds the effects of signal and of movement salience on log odds. The other allows an extra response to the congruent pairing of danger and movement. First check whether the 2020 tables keep stimulus, site and flock keys. If they do, estimate the spread across recordings and hold out one sound set entirely, together with any set that shares its recordings.

**Competing explanations.**

- Some movements are simply easier to see. Site, height, type of movement and visibility of the object are tied together in the existing trials.
- The two studies come from one research line and share seven conditions. These do not become 177 independent tests of generalization.
- An additive model on log odds still produces different changes in probability at different baseline rates.

**What would change our view.** If separate effects predict as well as combinations, the comparison gives little support for a special pairing. The most valuable trials keep background, path, speed and contrast fixed and vary only the kind of movement. A test at another site with new recordings is required. Without new samples for the two missing combinations, forecasts can be compared but movement cannot be separated from place.

## H04 · Call order

**Published.** In Japanese tits the ABC sequence is associated with scanning and the D series with approach. In the [2016 study](https://pmc.ncbi.nlm.nih.gov/articles/PMC4786783/) natural ABC–D order elicited both responses more often than the reversed order. The [2017 study](https://doi.org/10.1016/j.cub.2017.06.031) (S14) replaced one component with willow tit calls of two types. [Suzuki and Matsumoto](https://doi.org/10.1038/s41467-022-33360-3) (S06) then varied the spatial source. Sixteen sound sets gave 64 presentations to different flocks. Each set was used in normal and reversed order, from one and from two speakers. In half of the sets both calls came from one bird. The measures were approach to a shrike mount and wing flicks. Dependence on order and source is already published.

The report reads these counts of approach within two metres of the speaker from Fig. 2 of the 2017 study. They have not been re-derived in this repository.

| Willow tit call | ABC first | Willow tit call first |
| --- | ---: | ---: |
| tää · recruitment | 12/14 | 2/14 |
| zi · alarm | 1/14 | 2/14 |

**Reanalysis.** [A04](../experiments/h04_set_key/README.md) found the set key without reading an outcome. [B04](../experiments/h04_transfer/README.md) then withheld each S06 set in turn. Knowing the treatment cell predicted approach better than separate effects of order and speaker count. The outcomes were public, so this confirms nothing, and no S06 set is unseen any more.

**Open.** Whether the response needs a combined percept, or two independent requirements above a floor of approaches. A two-by-two design cannot tell them apart. That takes a new source with a graded factor, such as several distances between the speakers or several delays between the calls. The [card](../theories/current/h04.md) states the test on S06, and sets that share source voices are held out together. Freeze the plan before reading outcomes. Never use flock size after the response began as a predictor. Wing flicks are a secondary outcome.

**Competing explanations.** The interpretation is disputed, as the [reading list](../LITERATURE.md) notes.

- The parts combine into one meaning.
- The birds follow two separate instructions in sequence.
- A familiar order is easier to respond to.
- The birds infer from the situation, or group sounds by their source.
- One salient sound set drives the result.
- Parts of a sequence differ in audibility. [Moriya et al. (2026)](https://pubmed.ncbi.nlm.nih.gov/41591726/) report that traffic noise reduced approach more for combined calls than for single calls. This matters for future recordings.

To separate these, hold the order of actions constant while changing the source.

**What would change our view.** If the advantage of the interaction disappears without one set, there is no stable transfer to new voices. Even a successful test fits grouping by source and a habitual order of actions.

## H05 · The dawn chorus

**Published.** [Powdermill research](https://doi.org/10.1111/ibi.13192) (S07) found that species with more similar frequencies sing at the same time less often. [Walters et al.](https://doi.org/10.1038/s41598-026-62575-3) showed temporal partitioning at several scales. [Suzuki and Cody](https://sites.google.com/view/alcore-suzuki/home/songbirds) studied asymmetric influence between species. A finding that B is often heard after A would add little to these results.

**Synthetic.** [A01](../experiments/h05_chorus/README.md) tests a matching rule on invented rows. No response in a real recording had been scored when this page was written. The log lists later runs.

**Open.** A ends while C keeps singing. Does B start less often when C occupies B's band than when C sings elsewhere in frequency? The natural contrast separates waiting for a free band from reacting to a particular neighbor.

**Competing explanations.**

| Explanation | After A ends | The control that threatens it |
| --- | --- | --- |
| The band became free | The rise in B starts is weaker while C occupies the same band. | The same difference appears when C is far away in frequency. |
| A reaction to species A itself | The rise persists with C in the band. Another A with similar frequencies gives a smaller effect. | The influence disappears when the name of A is replaced by its frequency properties and loudness. |
| The shared rhythm of the chorus | B starts are frequent because of B's own periodicity and the time after dawn. | After accounting for rhythm, true endings still differ from false ones. |
| Masking for the observer | B becomes easier to hear when A and C stop. | Blind repeat annotation and separated microphones confirm that B really started later. |

**What would change our view.** See [methodology](METHODOLOGY.md) for the definitions, [evidence](EVIDENCE.md) for the criteria and the [roadmap](ROADMAP.md) for the route.

## H06 · Waiting for a pause

**Published.** [Staniewicz et al.](https://doi.org/10.1093/beheco/araf154) (S09) recorded 9,361 songs from 60 males of five species. Each male had four ten-minute sessions made of 150-second blocks with one of three kinds of interference or control silence. The abstract describes one narrow treatment that masks partially and two broad ones that mask fully, one continuous and one non-continuous. The archive's data dictionary labels one of the broad treatments as partially masking, so the grouping has to be reconciled before treatments are compared, as the [roadmap](ROADMAP.md) notes. The authors already showed that species avoid overlap in different ways, including changes in song frequency, duration and timing.

**Open.** Whether song starts become more tightly attached to the boundary between interference and silence as the cycle repeats. The [card](../theories/current/h06.md) states the test.

**Competing explanations.**

- The bird sings less overall, which can raise a conditional share without any change in timing.
- The bird reacts to the interference switching off and anticipates nothing.
- The kind of interference is tied to its spectrum.
- Speaker changes and block order differ between blocks.
- The bird was away from the playback zone for part of the time.

**What would change our view.** A similar shift in the silent controls weakens the timing account. A growing peak means stronger attachment to the boundary. Anticipation and a plain reaction to the offset can be separated with confidence only by unpredictable omissions or a changed period length.

## H07 · Head turns

**Published.** [Perez et al.](https://doi.org/10.1016/j.anbehav.2015.05.019) studied visual contact and call turn-taking in pairs. [Stowell et al.](https://doi.org/10.1098/rsif.2016.0296) modeled group sequences from earlier calls. The [ZF-AIM preprint](https://doi.org/10.64898/2026.02.12.705387) of James et al. trained a model that sustains call exchanges. [Fujibayashi et al.](https://doi.org/10.1016/j.crmeth.2024.100844) studied attention through head position. The [V33DA preprint](https://arxiv.org/abs/2610.38109) (S10) attributes a call that is already sounding.

**Open.** A narrower question. Does the simultaneity of two birds' head turns add information beyond how often each turns and the group's usual rhythm?

**Why not start by training a model.** The report inspected a sample of S10 and found three reasons for caution.

- Padded versions add two seconds of context on each side of an event. They cannot be added to the original rows as independent events. An `overlap` label can link calls that only fall close together in the padded window.
- Published frame boundaries for one file matched 47 × time while the metadata state 47.6837158 Hz. This is a reason to establish the origin of the scale and the conversion. It is no proof of a sensor offset.
- One group has more pose positions than labelled callers. A bird without a vocalization label is not confirmed silent.

**Competing explanations.**

- Constant geometry of the flock or perches.
- Each bird's own rate of turning.
- The usual rhythm of the group, earlier calls and individual activity.
- Pose availability that differs between birds.

**What would change our view.** If the gain remains after one trajectory is shifted in time, constant geometry may explain it. If complete sequences are unavailable, the next label means only the next registered bird. The work then moves to continuous recordings (S11) with additional annotation. An accurate forecast of the next caller establishes neither addressee nor intention.

## Why H05, H06 and H07 form a sequence

The three timing questions narrow one problem from a forest to named individuals.

1. **H05 · turn-taking between species.** Passive forest recordings annotated by species. Two explanations can be set against each other and tested in another park. Nobody controlled the interference, and a masked singer may go unannotated.
2. **H06 · waiting for a pause.** The experimenters switched the interference on a schedule, so its timing is known. H06 complements the forest analysis. It does not reproduce an interaction among three species.
3. **H07 · interaction between identified individuals.** Callers are identified within a group and pose is recorded. The question moves from when a bird starts to which bird starts next.

The report recommends starting with H05 and comparing it with H06, which is also the fallback when the development park offers too few sites. It calls H07 the boldest bet and makes it conditional on checking that video and audio clocks agree. H01 and H02 can run on a laptop in parallel. None of the three identifies who was addressed.

[Roadmap](ROADMAP.md) · [Methodology](METHODOLOGY.md) · [Evidence](EVIDENCE.md) · [Field research](FIELD_RESEARCH.md) · [Experiment log](../LOG.md)
