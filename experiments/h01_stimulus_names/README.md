# A10 · Do the S02 playback file names identify the source females?

[B05](../h01_mate_test/) left one rival open for
[H01](../../theories/current/h01.md): a female's recorded calls may be
answered fast by anyone. The tables name no source bird. This audit lists the
names in the playback archive of D'Amelio et al. (2017) to see whether they do.

**Verdict under the rule frozen in [PLAN.md](PLAN.md): not recovered.** The
archive holds six nested tars and a short text file. No audio member sits at
the level the plan read.

**Post hoc, one level down: the names identify the source of every playback
file of the six male listeners.** The stimuli are the calls of the six focal
females themselves. Each female's three stack calls were played to her mate
and to one, two or three other males, in different roles.

**What it shows about B05: the two accounts cannot be separated on these six
males.** No female is the fastest for all her listeners. But one order of the
six females' recordings, with no role for the pair bond and fitted after the
fact on the first trial, picks the fastest female in the second trial as often
as "the mate" does, 4 of 6. On the pairs that include the mate, the mate rule
does a little better: 10 of 12 against 8 of 12 in the second trial.

Everything after the verdict is exploratory. The latencies were read in B05
before this audit was planned. No audio was decoded or played.

Report dated 2027-01-02.

## Order of events

| Time (UTC) | Event |
| --- | --- |
| 2027-01-01, by 22:05:59 | [`2b1e7e2`](https://github.com/lari4/birds2human/blob/2b1e7e298520e4dcb51b362729e23b3b76a3cac5/experiments/h01_stimulus_names/PLAN.md) on GitHub: plan, script and tests. |
| 22:06:31 | `wav_files_playback.tar` downloaded from Zenodo record 4952970, without sign-in. Bytes and MD5 equal the pin. |
| after that | Frozen listing, output [reference.json](reference.json). Verdict: not recovered. |
| after the verdict | [nested.py](nested.py), committed in `082b504` before it ran: headers of the nested tars and the text of `help.txt`. Output [nested.json](nested.json). |
| after the names | [cross.py](cross.py): the name code, the plan's table, then the rank column and the fixed-order rival. Output [cross.json](cross.json). |

## What the archive holds

`wav_files_playback.tar`, 21,430,784 bytes, SHA-256
`8241003d05b68aef89c8d3ca1f9b32079084a1eb85511f62e55797e8c7b253d3`. One folder
with `couple1.tar`, `couple2.tar`, `couple5.tar`, `couple8.tar`, `couple9.tar`,
`couple11.tar` and `help.txt`. The text file reads:

> file name code: "f_male5_stack_2.wav" = familiarity of the call _ bird that
> emmits the call _ calltype _ idnumber of the call .wav

Each nested tar has a folder for the male and one for the female of the pair,
holding the files played to that bird. The real names shorten the bird to
`fem5` or `mal5`: `male1/uf_fem11_stack_3.wav` is a stack call of female 11,
played to male 1 as the unfamiliar female.

- 598 audio members. The code parses 576: all 264 in the male folders and 312
  in the female folders.
- The other 22 are in `female1` of `couple1.tar`, which also holds working
  files of the authors (cluster images, spreadsheets, a concatenated file per
  call type). They were listed and not opened. Condition 2 of the plan, "one
  rule parses every audio member", fails on them. It holds for every male
  folder. Three of the 22 are named `stack.wav`, so condition 3, "a source for
  every stack-call file", also fails as written and holds for the male folders.
- Every listener, role, source and call type has exactly three files.
- No name carries a trial. There is one set of files per listener.

## Who heard whom

Stack calls, male listeners:

| Listener | Mate | Familiar | Unfamiliar |
| --- | --- | --- | --- |
| male1 | female1 | female5 | female11 |
| male2 | female2 | female5 | female9 |
| male5 | female5 | female1 | female8 |
| male8 | female8 | female11 | female1 |
| male9 | female9 | female8 | female5 |
| male11 | female11 | female8 | female2 |

- The mate in the names is the partner by `couple` for all six.
- For each female, every listener got the same three stack files: same call
  numbers, same byte sizes.
- `male1` heard another unfamiliar female, female9, for hat and kackle calls.
  `male8` and `male11` have no kackle files of female11.
- The female folders mirror this with male callers. Their latencies have not
  been read.

## One recording, several listeners

The table the plan fixed, with the rank column added afterwards. Rank 1 is the
female a male answered fastest among his three, from the means B05 stored.

| Female | Listener | Role | Rank, trial 1 | Rank, trial 2 |
| --- | --- | --- | ---: | ---: |
| female1 | male1 | mate | 2 | 2 |
| | male5 | familiar | 2 | 3 |
| | male8 | unfamiliar | 3 | 3 |
| female2 | male2 | mate | 1 | 1 |
| | male11 | unfamiliar | 2 | 2 |
| female5 | male5 | mate | 3 | 2 |
| | male1 | familiar | 3 | 1 |
| | male2 | familiar | 3 | 3 |
| | male9 | unfamiliar | 3 | 3 |
| female8 | male8 | mate | 1 | 1 |
| | male9 | familiar | 2 | 2 |
| | male11 | familiar | 3 | 3 |
| | male5 | unfamiliar | 1 | 1 |
| female9 | male9 | mate | 1 | 1 |
| | male2 | unfamiliar | 2 | 2 |
| female11 | male11 | mate | 1 | 1 |
| | male8 | familiar | 2 | 2 |
| | male1 | unfamiliar | 1 | 3 |

| | Trial 1 | Trial 2 |
| --- | ---: | ---: |
| Females fastest for all their listeners | 0 of 6 | 0 of 6 |
| Females fastest for their mate only | 2 | 3 |
| Females fastest for nobody | 2 | 1 |

Against a simple "striking recording": no female wins with everyone. Males 8
and 11 heard the same six stack files of females 8 and 11, each with the
other's mate as his familiar female, and each put his own mate first in both
trials.

For a recording effect: female5's calls were the slowest of three for all four
of her listeners in trial 1, her mate included. In trial 2 the same files
ranked 2, 1, 3 and 3. Female1's were never first.
Their mates are the two males whose mate lost in B05. Males 1 and 5 also heard
each other's mates, and neither put his own first in either trial.

## A fixed order of recordings

Added after the table was seen. Take one order of the six females and predict
that every male answers faster to whichever of his three stands higher. The
pair bond plays no part. Fit the order on one trial, read the other with it.

| | Fitted on trial 1, read on trial 2 | Fitted on trial 2, read on trial 1 |
| --- | --- | --- |
| Pairwise orders reproduced where fitted | 17 of 18, one order | 15 of 18, three orders |
| Random rankings that fit as well | 6.7% | 48% |
| Pairwise orders reproduced in the other trial | 13 of 18 | 11 to 15 of 18 |
| Fastest female predicted in the other trial | 4 of 6 males | 4 or 5 of 6 |
| The mate rule on the same males, from B05 | 4 of 6 | 4 of 6 |
| Males for whom order and mate rule name the same fastest female | 3 of 6 | 3 of 6 |
| Pairs with the mate reproduced in the other trial, by the order | 8 of 12 | 7 to 9 of 12 |
| The same pairs, by the mate rule | 10 of 12 | 9 of 12 |
| Pairs where the order puts another female before the mate | 4 | 4 to 5 |
| Of those, mate faster in the other trial | 3 | 2 to 3 |

The order fitted on trial 1 is female11, female2, female9, female8, female1,
female5. Its top four are the mates of the four males whose mate won in B05,
and its bottom two are the mates of the other two. The order and the mate rule
name the same fastest female for 3 of the 6 males (`male2`, `male9`,
`male11`) and a different one for the other three; each gets 4 of 6 right in
trial 2. On the 12 pairs that include the mate they agree on 8 and disagree on
4. There the mate was faster in three in the trial the order was not fitted
on. Three of four is not evidence.

The 17 of 18 is the score of an order with six free positions in the trial it
was fitted on. It has no counterpart for the mate rule, which does not order
the two other females. The like-for-like rows are the two on pairs with the mate.
Those two and the row on the same fastest female were added on 2027-01-02
after a review.

The chance reference shuffles each male's three females independently in each
trial, 2,000 times, seed 20270102.

## What this changes

- **B05 stays inconclusive, and for a second reason.** Besides chance, an
  order of recordings fitted after the fact predicts the fastest female as
  often as the pair bond does. It does somewhat worse on the pairs that include
  the mate; six males cannot weigh that difference.
- **The card's check is now possible in principle.** The names give what the
  tables lacked. Six males are too few for it: each female has one mate
  listener and at most three others.
- **The recordings may differ.** Female5's calls ranked last for all four
  listeners in trial 1 and 2, 1, 3, 3 in trial 2. That fits a property of those
  three files or of that bird's voice, and it fits chance. If each male ranked
  his three females at random, some female with three or more listeners would
  be last for all of them in 72 of 729 cases (9.9%) in one trial. That count
  was made by hand for this report and is not in `cross.py`. The cause stays
  open.
- **Not separated by this design.** A male's mate is always the same three
  files. Knowing the bird and knowing the files cannot be told apart.

## Limits

- Post hoc throughout. The frozen verdict is "not recovered"; the plan did not
  foresee nested archives, and the rank column and the fixed-order rival were
  added after the table was seen.
- The fixed order has six free positions fitted to six males. Its fit in the
  trial it was fitted on is not a test. Its reading of the other trial is not
  independent either: a male who ranks his three females the same way on both
  days supports any account.
- Ranks are from mean latencies over answers inside 1.5 s. Unanswered calls are
  not in the tables.
- The female listeners were not scored. Their folders give the same key.
- Same version caveat as A09: the Zenodo copy matches the Dryad file list by
  name, size and MD5.

## Checks

- 4 tests for the listing and 15 for the cross table on invented names and
  scores ([test_stimulus_names.py](../../tests/test_stimulus_names.py),
  [test_stimulus_cross.py](../../tests/test_stimulus_cross.py)), and 3 for the
  nested listing on an invented archive
  ([test_stimulus_nested.py](../../tests/test_stimulus_nested.py)): only short
  `.txt` members may reach the output. One test rebuilds
  [cross.json](cross.json) from the two committed inputs without the chance
  reference; `python3 scripts/reproduce.py` rebuilds all of it, chance shares
  included, on every run. The tests caught 15 of 15 deliberate faults in the
  first version of `cross.py`.
- `cross.py` was revised on 2027-01-02 after a review: the mate rule is scored
  on the same pairs as the order, and condition 3 is reported as written and
  for the male folders. No earlier number changed.
- `names.py` is unchanged since the frozen commit.

## Reproduce

```sh
python3 -I experiments/h01_stimulus_names/names.py PATH_TO_FOLDER    # frozen listing
python3 -I experiments/h01_stimulus_names/nested.py PATH_TO_FOLDER   # nested names
python3 -I experiments/h01_stimulus_names/cross.py                   # needs no archive
```

Data: D'Amelio, Klumb, Adreani, Gahr and ter Maat (2017), *Scientific Reports*,
[10.1038/s41598-017-05982-x](https://doi.org/10.1038/s41598-017-05982-x), data
[10.5061/dryad.4g8b7](https://doi.org/10.5061/dryad.4g8b7), CC0. See
[SOURCES.md](../../SOURCES.md).
