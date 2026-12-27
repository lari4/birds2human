# A05 · Can the frames, poses and call labels of S10 carry a test of H07?

Data audit for [#7](https://github.com/lari4/birds2human/issues/7), 2026-12-27.
[H07](../../theories/current/h07.md) would predict the next zebra finch
caller from head orientation 800 to 150 ms before a call. Its card says to
stop if recording clocks, continuous call coverage or pose estimates from
past frames cannot be verified. This audit asks those three questions of the
public V33DA and V33DA++ releases. No orientation feature was computed and no
model was fitted.

**Result.** None of the three is verified, in either group that was read.
The H07 test cannot be run on this release.

| Criterion | juvExpBP01 | juvExpBP05 | Why |
| --- | --- | --- | --- |
| Recording clocks | not verified | not verified | Published frame indices are floor(47 × seconds), not camera frames. No public code shows how video and pose windows were cut. |
| Pose before the call | not verified | not verified | Padded pose arrays are at most 4 frames longer than the call. The window needs 38 before the onset. Bird identity is assigned with later frames. |
| Continuous call coverage | not verified | not verified | The authors removed known calls, and the preprint says detection misses reduce coverage. |

juvExpBP02 is the test group of H07. It was declared `sealed` in the
[recording register](../../tools/recording-register.md) before the audit and
was not read. `not verified` does not say the data are wrong. It says this
release does not show them right for a question about the time before a call.
The releases were built for attributing a call that is already sounding.

The [plan](PLAN.md) was frozen in
[`c5f818a`](https://github.com/lari4/birds2human/blob/c5f818a50904d4334263f5879af2ec4c395bddde/experiments/h07_sync/PLAN.md)
and pushed before any row was read.

## Run it

```sh
uv run experiments/h07_sync/extract.py OUT_DIR --sample-dir SAMPLE_DIR
python3 -I experiments/h07_sync/audit.py OUT_DIR | diff - experiments/h07_sync/reference.json
```

`extract.py` needs `pyarrow`, `numpy` and `huggingface_hub`, listed in its
header. It reads the pinned shards over HTTP by column, without an account
token, so the audio bytes are never transferred. `SAMPLE_DIR` is
`data/v33da_sample` of the code repository at the pinned commit. The
extractor checks the SHA-256 of its table, not of its media files. Keep both
folders outside Git. `audit.py` and the tests use the standard library only.
`python3 scripts/reproduce.py --s10-extract OUT_DIR` runs the same comparison.

## What was read

| Part | Pinned at | Rows in shards | Rows read |
| --- | --- | ---: | ---: |
| `songbirdini/v33da` | `d8c4d256864474d1d58810c25ac9c9c4b01d8db2` | 33,625 | 22,048 |
| `songbirdini/v33da_pp`, `padded` | `bfbd233f0e83a1dbb7159f0b830f2e3bda16c3d7` | 33,625 | 22,048 |
| `songbirdini/v33da_pp`, `overlap` | same | 3,784 | 2,117 |
| `songbirdini/v33da_pp`, `overlap_padded` | same | 3,784 | 2,117 |
| 100-event sample in `marisbasha/v33da` | `119b59088cba9b4b873a081152d7bb8bacb21f65` | 100 | 67 |

The rows not read are juvExpBP02. Per group: 16,219 single-caller events and
2,084 overlap rows in juvExpBP01, 5,829 and 33 in juvExpBP05. No row was
excluded for a missing or reversed time. Pose coordinates were reduced to one
validity letter per frame and slot as they were read. From the sample media
only the WAV headers and MP4 containers were read.

S10 is CC BY 4.0. Credit: Basha, Wang, Chen, Cheng, Yapura, Zai, Salzmann and
Hahnloser, V33DA (arXiv 2610.38109).

## Recording clocks

**The recordings run at the documented rate.** Recording stems end in a frame
offset that steps by 20,000. Offset steps over timestamp steps give the frame
rate of each recording day:

| Group | Days | Files with events | Rate, median (range), Hz |
| --- | ---: | ---: | --- |
| juvExpBP01 | 10 | 571 | 47.68358 (47.68351 to 47.68436) |
| juvExpBP05 | 3 | 221 | 47.68392 (47.68309 to 47.68425) |

The documented rate is 47.6837158203125 Hz, 512 audio samples per frame. A
file is 20,000 frames and 419.43 s.

**The published frame indices do not.** For every event with published
seconds and frames (`padded` and `overlap` rows), both boundaries equal
floor(47 × seconds) exactly.

| Group | Third of file | Events | floor(47 × s), exact | Documented rate, within 1 frame | 48 Hz control |
| --- | --- | ---: | ---: | ---: | ---: |
| juvExpBP01 | first | 6,966 | 100% | 2.1% | |
| | middle | 5,001 | 100% | 0% | |
| | last | 6,336 | 100% | 0% | |
| | all, after 10 s | 17,618 | | | 0% |
| juvExpBP05 | first | 1,766 | 100% | 1.2% | |
| | middle | 2,097 | 100% | 0% | |
| | last | 1,999 | 100% | 0% | |
| | all, after 10 s | 5,785 | | | 0% |

A least-squares line through onset frames against onset seconds has a slope
of 47.00002 frames per second in both groups. The `mid_frame` in every row
`id`, which is also the clip file name, is the midpoint of the same indices.

**Seconds are on the recording clock.** Published seconds stay inside the
file: the latest offset is 419.425 s in juvExpBP01 and 419.323 s in
juvExpBP05, with 507 and 65 events in the last 2% of the file. The largest
frame index is 19,712 and 19,708, just under floor(47 × 419.43) = 19,713 and
far from 20,000. So the seconds follow the audio clock and the frame indices
are a relabelling at 47 per second. At the end of a file the two scales
differ by 287 frames, which is 6.0 s.

**Array lengths agree with the index, not with time.** `n_frames` equals the
first axis of `keypoints_3d` in every row. It equals the published frame span
plus 2 in `v33da` and `overlap`, and plus 4 in 98.1% and 97.1% of padded rows
(plus 2 in the rest). In the sample, all 67 clips hold exactly `n_frames` frames and
play at 47.684 frames per second, and each WAV is the published duration plus
0.020 s. An event of 150 ms spans about 7 frames on either scale, so these
lengths cannot tell the scales apart.

**What stays open.** A relabelled index is harmless if the video and pose
windows were cut by time. If the same index was used to fetch camera frames,
the pose shown with a call would come from before the call. It would lag the
audio by 1.43% of the time elapsed in the file, up to 6.0 s. Nothing public settles this: the code repository has the
benchmark loader, models and training scripts, and no file that computes a
frame index or cuts a window. Under the frozen rule the clocks are therefore
not verified. Every other check of the rule passes.

One file could settle it. S11 holds the raw audio and video of
`BP_2021-08-02_09-57-43_339267_0680000`, and S10 has one released event from
that file, with clip name 3892. Index 3892 is 82.8 s at 47 per second and
81.6 s as a camera frame. Comparing that clip with the raw video at both
places would show which was cut. It needs S11, decoded images and its own
plan.

## Pose before the call

**The pose arrays add at most 4 frames to the call.** The padded buckets
state a context of 2.0 s for audio. Their pose arrays are 4 frames longer
than the call, or 2 frames longer in 312 juvExpBP01 and 168 juvExpBP05
events. If the call sits in the middle of the array, pose starts 2 frames
before the onset, or 1 in those events. Array lengths cannot show where the
call sits, but no split of 4 frames reaches 38.

| Group | Padded events | Pose reaches 38 frames back | Every slot valid from 38 to 8 frames back |
| --- | ---: | ---: | ---: |
| juvExpBP01 | 16,219 | 0 | 0 |
| juvExpBP05 | 5,829 | 0 | 0 |

Inside the short arrays the pose is clean: no zero, non-finite or repeated
frame among 691,604 slot-frames in juvExpBP01 and 242,860 in juvExpBP05. In
`overlap_padded`, 141 of 79,268 slot-frames are all zero in juvExpBP01 and 3
of 1,136 in juvExpBP05, which fits the card's note on lenient extraction.

**Identity is not assigned from past frames.** Appendix B of the preprint
describes per-frame keypoint detection and per-frame triangulation, with no
smoothing of coordinates. Which bird a track belongs to is decided
differently: a colour classifier followed by a centred 1 s smoothing window,
a minimum run of 3 s and the dominant colour of the whole track. The pairing
of detections across the two views is chosen once per event. Each of these
uses frames later than the one being labelled. The extraction code is not
public, so none of it can be rerun on past frames only.

The window H07 needs would have to be extracted from continuous video, which
S10 does not release.

## Continuous call coverage

- The cards count 39,329 reviewed candidates across all three groups: 1,768
  rejected, 3,784 moved to the overlap bucket, 152 removed for reprojection
  error and 33,625 released. The 152 are in no bucket.
- The overlap lists name calls by bird and frame boundaries. 165 such calls
  in juvExpBP01 and 8 in juvExpBP05 are no row of any bucket. Another 1,510
  and 27 are released single-caller events.
- The preprint says that proposals missed upstream reduce coverage, and that
  the raw continuous recordings are not released. No document claims every
  call was annotated, and none gives a miss rate for the proposal stage.
- Released events sit in 571 files of juvExpBP01 and 221 of juvExpBP05.
  Inside the recording days, 537 and 119 further files have no released
  event. Nothing shows whether those were silent, unprocessed or filtered.
- Events per file: median 3, maximum 917 in juvExpBP01; median 16, maximum
  244 in juvExpBP05.

A missing label is not silence. The next released call after A need not be
the next call.

## Duplicates

| | juvExpBP01 | juvExpBP05 |
| --- | ---: | ---: |
| Rows across the four buckets | 36,606 | 11,724 |
| Unique calls, by file, bird and frame boundaries | 18,468 | 5,870 |
| Padded rows that repeat a `v33da` row | 16,219 of 16,219 | 5,829 of 5,829 |
| `overlap_padded` rows that repeat an `overlap` row | 2,084 of 2,084 | 33 of 33 |
| Calls named in overlap lists | 3,759 | 68 |
| of these, overlap rows | 2,084 | 33 |
| of these, single-caller events | 1,510 | 27 |
| of these, no row | 165 | 8 |
| Padded windows that share time with another in the same file | 15,256 (94.1%) | 5,120 (87.8%) |

No call is both a single-caller event and an overlap row. Every overlap row
lists its own call. The four buckets hold two views of each call, and most
padded windows are not separate observations.

## Caller labels

| | juvExpBP01 | juvExpBP05 |
| --- | --- | --- |
| Pose slots in every row | 4 | 4 |
| Bird names in `metadata.json` | red, peach, white, blue | purple, red, yellow, brown |
| Birds with a labelled call | all four | purple, yellow, brown |
| `vocalizer_idx` to colour | 0 red, 1 peach, 2 white, 3 blue | 0 purple, 2 yellow, 3 brown |

Slot 1 of juvExpBP05, named red, has no labelled call in any bucket and is
not named in any overlap list. The 8 listed calls without a row belong to
brown (6) and purple (2). Its pose is valid in 99.998% of frames, so it is a tracked bird and not an empty
slot. No document explains why it has no calls. It is not confirmed silent.
The rows follow the order in `metadata.json`. The preprint's per-bird tables
number the juvExpBP05 birds differently.

## S11

From the Zenodo record and file names only. Nothing of S11 was downloaded.

- Record 13144875, published 2024-08-08, licence `gpl-2.0-or-later`. Files:
  `Data.zip` (12.3 GB), `segments.h5`, `Attachments.zip`, `README.pdf`.
- It holds 16 seven-minute files from four experiments. Seven are from
  juvExpBP01. One of them is an S10 source file, named above. Another falls
  on an S10 recording day with no S10 event. The other five predate S10.
- S11 has nothing from juvExpBP02 or juvExpBP05.
- Neither source says S10 was cut from S11. Both come from the same aviary.
  S10 and S11 stay one alias group in the register.

## Limits

- Two of three groups were read. Nothing here is a verdict for juvExpBP02.
- The clock finding rests on published metadata. No image or audio sample
  was decoded, so no physical event was matched between video and audio.
- The statements about how clips were cut, how pose and identity were made
  and which calls were annotated come from the preprint, the cards and the
  code listing. They are the `DOCUMENTS` flags of `audit.py`. A parallel review collected them. The passages on identity
  smoothing, missed proposals and unreleased recordings, the Zenodo record
  and the list of code files were checked again for this report.
- Media containers were read for the 67 sample events only.
- The card gives about 46 and 14 raw hours for the two groups. Files with a
  released event alone add up to 66.5 and 25.8 hours. Unresolved.

## Deviations from the plan

- The plan's wording for pose was "public code or papers describe the pose
  pipeline". The preprint describes it and the code is not public. The check
  is recorded as described, with the later-frame steps failing it.
- Added counts the plan did not name: calls in overlap lists that are no
  row, padded windows that share time and the least-squares slope.
- Conditions added to the clock verdict after the freeze. The plan says that
  step 3 must show which scale is physical and gives no number. The code
  calls seconds physical when no event leaves the file, no frame index
  passes the 47 Hz limit by more than 1 and at least 20 events start in the
  last 2% of a file. It calls frames physical when at least 20 events end
  after the file in seconds and none in frames. On the real data the counts
  in the last 2% are 507 and 65, and no event leaves its file.
- When the best rule uses another rate, the code waives two checks of the
  first list: the documented rate, and events inside the file on both
  scales. The second is judged on the physical scale instead. The plan does
  not spell this out.
- File structure uses the clip listing plus the files of the `v33da` and
  `overlap` rows. The plan names the listing only, which misses one
  juvExpBP01 file with an overlap row and no single-caller event.
- The pose window assumes the array is centred on the call. This is not
  tested. The verdict does not depend on it, since 4 extra frames cannot
  reach 38 under any split.
- The plan's command for `extract.py` has no `--sample-dir`. The flag is
  required, because `audit.py` reads the sample.
- Step 10 was done by the parallel document review, from file names.

## Corrections after review

2026-12-27, before merge. No verdict changed.

- Files absent inside the juvExpBP01 recording days: 537, not 538. The file
  with only an overlap row had been counted as absent. Files with events are
  571 in every table, and their hours 66.5, not 66.4.
- A 47 Hz index used to fetch camera frames would make pose lag the audio.
  The first report said it would run ahead.
- "2 frames on each side" was an assumption stated as a measurement, and it
  left out the padded events with 2 extra frames.
- The route from another rate to a `verified` clock skipped three checks of
  the frozen rule: rate from file structure, array length and sample clips.
  An event could also end 0.5 s after its file or start before it. The code
  now follows the plan on these points. The route is closed on the current
  data in any case, because no public material shows how windows were cut.
- `reference.json` gained events that start before the file, calls in
  overlap lists by bird and a count per WAV rate.

## Next step

No test of H07 on the S10 release. Three things would reopen it, each with
its own plan: the one-file check of how clips were cut, pose extracted from
continuous video with past frames only, and a call list whose completeness is
measured. S11 has 16 raw files with video, and manual segments for the first
minute of each juvExpBP01 file.
