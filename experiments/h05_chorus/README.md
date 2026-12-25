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
All three pairs come from just one synthetic site on one day.

## Read the coverage

Sites are the independent unit. Ten days at one site and one day at ten
sites both give ten site-days, so the report counts each unit separately.

| Key | Content |
| --- | --- |
| `input_units` | Unique sites, days and site-days across all supplied recordings. |
| `eligible_ends`, `potential_pairs` | Totals per condition, as before. |
| `eligible_units`, `paired_units` | Unique sites, days and site-days holding at least one eligible ending or pair, per condition. |
| `both_bands` | Sites, days and site-days holding `in_band` and `out_of_band` opportunities, for endings and for pairs. A site can qualify through two different days and a day through two different sites. A site-day needs both at one site on one date. |
| `per_site` | Days, recordings, eligible endings and pairs for every input site, sorted by site. Look here for one dominant site. |

A day is the `day` label alone. The same label at two sites is one day,
because a date brings shared weather and season. Use one calendar-date
format for the whole input. Site and day labels are compared as exact text.

Until 2026-12-25 the report held only `paired_site_days` and
`site_days_with_both_bands`. Both counted pairs of site and day, which hid the
difference between repeated days and separate sites. They are now
`paired_units.<condition>.site_days` and `both_bands.paired.site_days`, with
unchanged values.

## Development data

Use [Panwar et al., version 2](https://zenodo.org/records/20038954) MABI only.
Keep ACAD separate for confirmation. Reserve HBEF and KAWW for later work.
The script accepts a normalized UTF-8 CSV with this exact header.
[The S08 importer](../h05_mabi_coverage/) writes it from the MABI tables.
Run A02 counted those tables with this audit on 2026-12-25. Its frozen stop
rule read thin: "Do not plan a behavioral test of H05 on S08."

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
sites, days and site-days alongside pairs. Judge whether the data can support
a test by the number of sites with both band conditions. Many days at one
site supply little independent evidence.
