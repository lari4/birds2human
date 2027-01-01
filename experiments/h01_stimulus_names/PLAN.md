# A10 · Do the S02 playback file names identify the source females?

Written on 2027-01-02 before `wav_files_playback.tar` was downloaded. Frozen by
the commit that adds it. Later notes go under "After the listing".

- **Status and date.** Audit of file names. The outcomes of S02 for male
  listeners were read in [B05](../h01_mate_test/) and are stored in its
  `reference.json`. Anything this audit leads to is therefore exploratory.
  Nobody in this project has listed or opened the playback archive.
- **Closest result.** B05 left one rival open: one female's recorded calls are
  answered fast by anyone, or a male knows the recording and not the bird.
  [A09](../h01_mate_audit/) found no column that names the source female.
- **Claim and rival.** Question: can each stack-call stimulus be tied to the
  female that produced it, and to the males that heard it? No claim about
  birds.
- **Data.** S02, Dryad `10.5061/dryad.4g8b7` version 1, CC0, read from the
  open Zenodo copy (record 4952970). One file: `wav_files_playback.tar`,
  21,430,784 bytes, MD5 `b4b48f2ce97c7b6976094f124f6b812d` in both the Zenodo
  record and the Dryad file list. Fetched without sign-in into an empty
  directory outside Git.
- **What is read.** The tar headers: member path, byte size and type. The
  archive bytes are hashed to check the pin. No member is extracted. No audio
  is decoded, played or measured. The archive stays out of Git; member names,
  sizes and counts go into the report.
- **Verdict, fixed here.**
  - **Key recovered** if all of these hold:
    1. The archive matches the pin.
    2. One token rule, stated in a sentence, parses every audio member. System
       files do not count.
    3. The rule gives a source-bird label for every stack-call file.
    4. For each of the six male listeners the source female of the mate, the
       familiar and the unfamiliar series is identified, from the names alone
       or from the names and the `couple` and `id` columns A09 read.
    5. The number of files per source bird and call type is constant. The
       Methods describe three exemplars.
  - **Sources named, assignment unknown** if 2 and 3 hold and 4 does not.
  - **Not recovered** otherwise.
  No guessing: a label that could be a bird or something else counts as not
  identified. The rule is not changed after the names are seen.
- **If the key is recovered.** One exploratory table, from the per-male means
  already stored by B05 and nothing else. For each female who was a stimulus
  for two or more males: per trial, her role for each listener and whether she
  was his fastest. The rival "a striking recording" predicts that a female is
  fastest for her listeners whatever her role. The claim predicts that she is
  fastest for her mate and not for the others. Counts only, no test: the
  outcomes were seen before this plan.
- **If it is not recovered.** Record what the names do carry and stop. The
  rival stays open on S02.
- **Failure.** An archive that does not match the pin, is not a plain tar or
  holds more than 5,000 members stops the audit.
- **Reproduction.**

  ```sh
  python3 -I experiments/h01_stimulus_names/names.py PATH_TO_FOLDER
  ```

  Tests on an invented archive: `python3 -m unittest tests.test_stimulus_names`.

## After the listing

2027-01-01 22:06 UTC. The plan, script and tests were on GitHub as `2b1e7e2` by 22:05:59 UTC. The archive was downloaded at 22:06:31 UTC; bytes and MD5 equal the pin. SHA-256 `8241003d05b68aef89c8d3ca1f9b32079084a1eb85511f62e55797e8c7b253d3`. Output of the frozen listing: [reference.json](reference.json).

**Verdict under the frozen rule: not recovered.** The archive holds one folder with seven files: six nested tars, `couple1.tar`, `couple2.tar`, `couple5.tar`, `couple8.tar`, `couple9.tar` and `couple11.tar`, and `help.txt` (141 bytes). There is no audio member at this level, so conditions 2 and 3 have nothing to parse. The top-level names carry the pair label and nothing about source females.

**Deviation, after the verdict.** The plan read "the tar headers" and did not foresee nested archives. [nested.py](nested.py) goes one level down: it holds each nested tar in memory, lists its headers, and prints the text of `help.txt`. No audio member is extracted, decoded or played. The script is committed before it runs. What it finds is read against the same five conditions, as a post hoc reading that does not replace the verdict.

**After the nested listing.** `nested.py` was committed in `082b504` and then run; output [nested.json](nested.json). `help.txt` states the name code, and the nested names follow it. Read against the five conditions, post hoc and for the male listener folders:

- Condition 2 fails as written: 22 of 598 audio members, all in the `female1` folder of `couple1.tar`, are working files outside the code. It holds for all 264 members of the male folders.
- Conditions 3, 4 and 5 hold for the six males: every stack file names its source female, each male has one source female per category with his partner as the mate, and every listener, role, source and call type has three files.

The frozen verdict stays **not recovered**. The table this plan described was built anyway by [cross.py](cross.py), as the plan allows only under "key recovered", so it is a second deviation. Two things were added after the table was seen: the rank column, and the comparison with one fixed order of the six females' recordings. Report: [README.md](README.md).

**Corrections, 2027-01-02, after a review.** The frozen text, `names.py` and [reference.json](reference.json) are unchanged.

- Condition 3 also fails as written: three of the 22 working files in `female1` are named `stack.wav` and get no source. It holds for the male folders, as stated above. [cross.json](cross.json) now reports both.
- The order of recordings was fitted on the same males it is compared on. Its 17 of 18 in `trial1` is an in-sample score. `cross.py` now also scores the mate rule on the 12 pairs that include the mate: 9 in `trial1` and 10 in `trial2`, against 8 for the order fitted on `trial1` and read on `trial2`. The order and the mate rule name the same fastest female for 3 of 6 males.
- Female5's calls, last for all four listeners in `trial1`, ranked 2, 1, 3, 3 in `trial2`.
