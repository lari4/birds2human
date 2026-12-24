# H5 · Does the chorus leave space for B?

When species A stops, does species B start less often if a third species C
was occupying B's frequency band? First check whether the recordings contain
suitable comparisons. This audit counts opportunities without scoring B's
response. It makes no claim about bird behavior.

## Run the synthetic example

From the repository root with Python 3.9+ and the standard library, run

```sh
python3 experiments/h05_chorus/audit.py experiments/h05_chorus/example.csv --a A --b B --band 2000 3000
python3 -m unittest discover -s tests -p test_chorus.py -v
```

The example has six eligible endings and three potential pairs, one per
condition. In the first pair A ends at 6 s. The control time is 11 s, two
seconds into another A bout, with C covering 50% of B's band at both anchors.
All three pairs come from just one synthetic site-day.

## Development data

Use [Panwar et al., version 2](https://zenodo.org/records/20038954) MABI only.
Keep ACAD separate for confirmation. Reserve HBEF and KAWW for later work.
The script accepts a normalized UTF-8 CSV with this exact header.

```csv
park,site,day,file_id,duration_s,species,start_s,end_s,low_hz,high_hz
```

- Supply either MABI or SYNTHETIC in the park column. The guard checks labels.
  Verify provenance before export. Exclude all holdout annotations upstream.
- Give each uninterrupted, fully annotated recording a unique file ID and a
  consistent site, day and duration. Use seconds from file start and Hz.
  Intervals include the start and exclude the end.
- Supply all species. For the chosen A use a single box per bout, combining
  overlapping boxes and gaps shorter than two seconds. Record how its band
  was calculated. Preserve the individual B and C boxes.
- Fix B's lower and upper limits from separate development material, for
  example the median lower and upper edges of isolated B bouts. Never use
  held-out data to select these values.

## Matching rule

1. Consider each A bout covering at least 50% of B's band. Require at least
   2 s before its end and 1.5 s after within the file. B must have no box
   overlapping the preceding 2 s.
2. Count boxes of any other species touching the last 200 ms before the
   anchor. Zero gives `none`. For exactly one, divide the frequency
   intersection by B's bandwidth. At least 50% gives `in_band`, at most 10%
   gives `out_of_band`. Skip intermediate and multiple boxes. A C box need
   not persist beyond the anchor.
3. At the same elapsed time in a different A bout of that file, require
   at least 1.5 s of remaining A. Match the C species and condition. The
   times since B last ended must agree within 5 s or both be unknown.
4. Process endings in chronological order and take the nearest available
   control time. Each A bout enters at most one pair in either role.
   Eligible counts precede this greedy assignment. They include endings of
   control bouts. Pair counts depend on the assignment rule.

A box can hide internal silence and its frequency edges can summarize the
entire bout. These are retrospective eligibility checks. Additional controls
for chorus activity, detectability and recording conditions, blinded audio
review and a frozen analysis plan are needed before testing behavior. Report
site-day coverage alongside pairs. One shared site-day supplies little
independent evidence.
