# A05 · Can the frames, poses and call labels of S10 carry a test of H07?

Written on 2026-12-27 before any row of S10 was read in this run. This plan
stays as committed. Later changes go under "After the audit".

- **Status and date.** Data audit, 2026-12-27, for
  [#7](https://github.com/lari4/birds2human/issues/7). No orientation
  feature is computed and no next-caller model is fitted. Viewed so far,
  all public and without sign-in:
  - Both dataset cards and the three `metadata.json` files of the releases.
  - The file listings of both Hugging Face repositories and of the code
    repository: names, sizes, folder counts per experiment, recording stems
    and the names of three clip files.
  - The Parquet footers of the 100-event sample and of one shard per
    bucket: column names, types, row counts and compressed column sizes.
    No cell value was read.

  What these already show, and what the audit therefore cannot discover
  blind:
  - The cards put 3,784 overlapping calls in V33DA++ and say 152 further
    events were removed for reprojection error and 1,768 rejected in manual
    review. The 152 are in no released bucket.
  - `padded/metadata.json` states a context pad of 2.0 s but `pad_frames`
    of 1, and the padded pose column is about as small as the unpadded one.
    Pose may therefore not span the padded window.
  - `metadata.json` lists four bird names for juvExpBP05 and the card
    counts calls for three of them.
  - Recording stems end in a frame offset that steps by 20,000.

  The maintainer's earlier notes, made outside any logged run, report two
  things from the 100-event sample: for five events of one file the
  published frame boundaries equalled floor(47 × seconds), and BP05 had
  four pose positions but calls for three birds. A review of the papers and
  of the code text runs in parallel with this plan. Its report had not been
  read when this plan was committed.
- **Closest result.** The V33DA preprint (arXiv 2610.38109, Basha et al.)
  attributes a call that is already sounding. It makes no claim about what
  precedes a call. [H07](../../theories/current/h07.md) would use pose
  from 800 to 150 ms before call onset to predict the next caller and names
  three stop criteria: recording clocks, continuous call coverage and pose
  estimates that use only past frames. No earlier run in this repository
  opened S10. S11 (BirdPark) comes from the same aviary and is not opened
  here.
- **Claim and rival.** No claim about birds. The question is whether the
  public release lets a reader place every pose frame on the audio clock,
  see pose for every candidate bird in the window before a call, and trust
  that the call list of a recording is complete. The rival for each is a
  release that only looks sufficient: frame indices on a scale that is not
  the camera's, pose arrays that cover the call but not the time before it,
  smoothing that carries later frames backwards, and a call list from which
  known calls were filtered.
- **Data.** S10, CC BY 4.0, credit to Basha, Wang, Chen, Cheng, Yapura,
  Zai, Salzmann and Hahnloser.

  | Part | Pinned at | Read |
  | --- | --- | --- |
  | `songbirdini/v33da` | revision `d8c4d256864474d1d58810c25ac9c9c4b01d8db2` | 23 shards `v33da-*.parquet` |
  | `songbirdini/v33da_pp` | revision `bfbd233f0e83a1dbb7159f0b830f2e3bda16c3d7` | `overlap`, `padded` and `overlap_padded` shards |
  | Sample in `marisbasha/v33da` | commit `119b59088cba9b4b873a081152d7bb8bacb21f65` | `v33da_sample.parquet` (856,145 bytes, SHA-256 `03a76b19abae68dc4d17b7c1da73ea067ce908ca2681aa5c5b9dc750caab08f3`), plus the WAV headers and MP4 containers of its events |

  Columns read from the shards: `id`, `experiment`, `date`, `video_stem`,
  `bird_name`, `bird_color`, `vocalizer_idx`, `n_frames`, `keypoints_3d`,
  `audio_path`, `video_path`, the four `event_*` columns,
  `context_pad_sec` and the `overlap_*` columns. Not read: `audio`,
  `accelerometer`, the 2D keypoints and the 21 radio columns. The shards
  are read over HTTP by column, without an account token, so the audio
  bytes are never transferred. A revision hash pins the content. The
  SHA-256 of a multi-gigabyte shard is not recomputed, because that would
  need the whole file.

  From `keypoints_3d` only validity is kept: the array shape and, per frame
  and pose slot, whether all 15 coordinates are finite, whether all are
  exactly zero and whether they equal the previous frame. Coordinates are
  not stored and no angle is computed.

  From the sample media only containers are read: sample rate and length
  of each WAV, frame count and frame durations of each MP4. No audio sample
  or image is decoded. The accelerometer files are not opened. Nothing from
  either source is run, and no data file enters Git.
- **Prediction clock.** Not a prediction. For the pose check the anchor is
  the published onset of a call. The window is every frame from 800 to
  150 ms before it at the documented rate of 47.6837158203125 Hz, which is
  the 31 frames from 38 to 8 before the onset frame. A slot is valid in a
  frame when its 15 coordinates are finite and not all zero. Rows with a
  missing time, or an onset not before the offset, are excluded and counted
  by cause. A missing call label is never read as silence.
- **Split.** H07 trains on BP01 and tests on BP02. BP02 is therefore
  declared `sealed` in the recording register before this audit and is not
  read: every table is filtered on `experiment` as it is read, and no value
  from a juvExpBP02 row reaches a count, a printout or a file. The same
  filter applies to the sample and its media. juvExpBP01 and juvExpBP05 are
  read and registered as `development`. What is already known about BP02 is
  its file listing and the counts on the cards. A verdict for BP02 is
  outside this audit. If BP01 passes every criterion, opening BP02 needs
  its own reviewed plan.
- **Analysis.** Per group, with the recording file (`video_stem`) as the
  unit for spreads. Counts and shares only.
  1. *File structure.* From stems in the listing: the frame offsets within
     a session, and the frame rate implied by offset steps over timestamp
     steps.
  2. *Frame scale.* For each event in `padded` and `overlap`, test which
     constant rate maps published seconds to published frames. Candidates
     are 47 Hz and 47.6837158203125 Hz with floor, round and ceiling. A
     rule matches an event when both boundaries land within one frame. The
     share is reported for the first, middle and last third of the file,
     with thirds cut on published seconds over 419.43 s. A control rate of
     48 Hz is scored the same way.
  3. *Which scale is the camera's.* The largest published second and frame
     per file, against a file of 20,000 frames and 419.43 s.
  4. *Array length.* `n_frames` against the first axis of `keypoints_3d`,
     against the published frame span plus pad, and against duration times
     each candidate rate.
  5. *Sample media.* MP4 frame count and container rate against
     `n_frames`. WAV length against the published duration plus pad, where
     the sample row has one.
  6. *Pose before the call.* The share of events whose pose array reaches
     back over the whole window, and the share in which every slot is valid
     in every frame of it. Also the share of frames that are zero, not
     finite or equal to the previous frame.
  7. *Duplicates.* Match `padded` to `v33da` and `overlap_padded` to
     `overlap` by `id`. Key every call by file, bird and frame boundaries,
     including the calls in the overlap lists, and count unique calls and
     the calls listed in more than one place.
  8. *Caller labels.* Pose slots per group against the bird names in the
     metadata and the birds with at least one labelled call. For a slot
     with no labelled call, the share of frames with valid pose.
  9. *Call coverage.* Files and dates with released events, the gaps in
     frame offsets inside a session, and the events the cards say were
     removed.
  10. *S11.* From documents and file names only: reuse terms and whether
      S10 was cut from recordings that S11 holds.

  No interval is fitted and no seed is needed. Nothing is compared across
  birds.
- **Failure.** One verdict per criterion and group, each `verified` or
  `not verified`, with the reason.
  - *Recording clocks* are verified when all of these hold: the rate from
    file structure is within 0.2% of the documented rate; the best rule in
    step 2 uses the documented rate and matches at least 99.9% of events in
    each third; no event lies beyond its file; `n_frames` equals the pose
    array length for at least 99.9% of rows; and in the sample the MP4
    frame count equals `n_frames` for at least 95% of clips at a container
    rate within 1% of the documented one. If the best rule uses another
    rate, the published frames or the published seconds are not on the
    recording clock. The clocks then count as verified only if step 3
    shows which of the two is, and the public code or papers show how the
    video and pose windows were cut. Otherwise not verified.
  - *Pose before the call* is verified when at least 95% of events have
    every slot valid across the whole window, and the public code or
    papers describe the pose pipeline with no step that uses a later
    frame. A pipeline that is not public cannot be verified.
  - *Continuous call coverage* is verified when the documents state that
    every call in the processed recordings was annotated and no call known
    to the authors is missing from the released buckets. On the cards
    alone this cannot hold for the dataset, because of the 152 events
    removed for reprojection error. The audit reports what can be counted
    per group.

  Negative control: if the 48 Hz rule matches more than 5% of events that
  begin after the first 10 s of a file, the match share cannot tell rates
  apart and step 2 is void. The H07 card says to stop if any criterion
  cannot be verified. A `not verified` is a complete result. It does not
  say the data are wrong, only that this release does not show them right.
- **Reproduction.** `uv run experiments/h07_sync/extract.py OUT_DIR` reads
  the pinned shards and the sample and writes per-event facts outside Git.
  Its dependencies are listed in its header. Then
  `python3 -I experiments/h07_sync/audit.py OUT_DIR` writes the aggregate
  report, compared with `experiments/h07_sync/reference.json`. Tests on
  invented rows run without the dependencies.

## After the audit

Append the dated report, deviations and code revision here or link the
README. Keep the plan above intact.

2026-12-27 · None of the three criteria is verified in juvExpBP01 or
juvExpBP05. The report and the deviations are in [README.md](README.md).
The code is in the commit that adds this line.

2026-12-27 · Corrected after review, before merge. No verdict changed. See
"Corrections after review" in [README.md](README.md#corrections-after-review).
