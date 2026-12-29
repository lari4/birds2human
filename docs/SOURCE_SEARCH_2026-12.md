# Source search, 2026-12-28

Search for published datasets that could carry the open questions. This note records what was found in landing pages, metadata APIs, record descriptions and open-access article text. No dataset file, audio, video or archive was downloaded or read. No row was added to the [recording register](../tools/recording-register.md). Accepted leads are S15–S18 in [SOURCES.md](../SOURCES.md).

Checked again on 2026-12-29, by a second reader with separate requests: the Zenodo record fields and file lists for S15 and S16, the Crossref entries for S17 and S18, the Figshare record for S18, and the design sentences quoted for S17 and S18 from the Europe PMC full text. All matched this note. The rejected records were not fetched a second time.

S01–S14 were already listed and are not proposed again. S08 stays closed for a behavioural test of H05 by the frozen stop rule in [A02](../experiments/h05_mabi_coverage/README.md). S07, S12 and S13 stay the other H05 leads. S10 and S11 stay the H07 leads; [A05](../experiments/h07_sync/README.md) says what they lack. S06 and S14 stay the H04 leads; [B04](../experiments/h04_transfer/README.md) has already read every S06 outcome. S09 stays the H06 lead.

## What would beat the last failures

H05. A02 on DatasetMABI found 24 sites and 24 dates. The best pair still left only 19 out-of-band potential pairs, eight sites with a pair in both band conditions, and two sites with five in each. The stop rule reads thin. Part of that scarcity is the boxes: 2,923 kept boxes exceed 30 s, so a box does not show sound in a given 200 ms, and bands taken from padded boxes are wide. A missing box is not silence. A later test needs species A to stop while species C keeps singing, often, in two frequency-band conditions, at many independent sites of one community. A useful table has short time-frequency boxes or onsets and offsets, no merge rule at the 0.5–1.5 s scale of the test, and enough sites that the same pair can be held out whole.

H07. A05 could not verify a clock in camera frames, pose in the 800–150 ms window before onset, or a complete call list. A candidate needs per-individual call attribution, complete coverage over a continuous window, and head or body orientation before call onset on a documented clock.

H04. S06 is a two-by-two of order and speaker count, and every outcome has been read. The open question needs call combinations with a graded factor, or more than a two-by-two (a varied gap, source separation, or artificial sequences), plus a per-trial table and a stimulus-set key that can be held out whole.

H06. Repeated timed gaps and a per-vocalization onset, preferably not on Dryad. S09 is already listed.

H03. Playback that separates an object's movement from its location. Nothing found.

## Services and queries

User-Agent `research-client/1.0`. No sign-in, no API key, no Dryad file download. Every DOI named below returned `responseCode` 1 from `https://doi.org/api/handles/`.

Europe PMC (hit count as returned):

- `(TITLE:"soundscape" OR ABSTRACT:"soundscape") AND (bird OR avian) AND (annotation OR annotated) AND (bounding OR frequency) AND (dataset OR recordings)` — 30
- `("Western Ghats" OR "Sierra Nevada" OR "coffee" OR Borneo OR "dawn chorus") AND bird AND (annotated OR annotation) AND (soundscape OR acoustic)` — 107
- `"strongly labeled" OR "strongly labelled" OR "strong labels" AND bird AND (soundscape OR chorus)` — 5
- `(playback) AND (bird OR tit OR chickadee OR babbler) AND ("call combination" OR "call sequence" OR "note order" OR "artificial sequence") AND (gap OR delay OR interval OR distance)` — 65
- `(playback) AND (songbird OR "song bird" OR warbler OR finch OR tit) AND (masking OR "temporal avoidance" OR overlap) AND (gap OR silence OR duty)` — 332. The first hit was the paper that cites S09.
- `(playback) AND (alarm OR mobbing) AND (bird OR tit) AND (moving OR movement OR snake OR stick) AND (location OR object)` — 218
- `("zebra finch" OR "Taeniopygia") AND (pose OR keypoints OR "head orientation" OR "head turn") AND (dataset OR recordings OR video)` — 238
- `BirdSet AND (bird OR avian) AND (dataset OR benchmark)` — 5
- `BEANS AND bioacoustic AND dataset` — 5

Further Europe PMC queries were run for playback with a data-availability flag, species-richness playback, intermittent noise, motion capture, and moving-object playback. The records opened from those queries are the ones named in this note. Four of those result files were not retained, so their hit counts are not restated here.

DataCite dataset queries, totals as returned:

- `types.resourceTypeGeneral:Dataset AND (titles.title:soundscape) AND (bird OR avian) AND (annotation OR annotated)` — 23. Mostly S08 versions, the Ghats record, Sierra Nevada, and S13. One title, "Data and code for: Ecological specificity of acoustic indices...", was not opened.
- `types.resourceTypeGeneral:Dataset AND ("strongly labeled" OR "strongly labelled" OR "bounding box") AND bird` — 75. El Silencio was in the first page. The rest of the first page was not bird-soundscape boxes.
- `types.resourceTypeGeneral:Dataset AND ("zebra finch" OR Taeniopygia) AND (pose OR keypoints OR "motion capture" OR video)` — 20. Physiology, incubation and song-learning deposits. Not a pose-before-call table. Not opened further.
- `types.resourceTypeGeneral:Dataset AND playback AND (bird OR tit OR songbird) AND (gap OR interval OR masking OR overlap)` — 40. The first page was not a repeated-gap onset table.
- `titles.title:WABAD OR titles.title:"World Annotated Bird"` — 8. The versions opened are below. A "WABAD-Europe and ESC50" formatting record was not opened.

A DataCite request for the WABAD article DOI `10.1002/ecy.70317` returned HTTP 404. Crossref returned the work. The DOI handle resolved.

Zenodo record API, plus the search `fully-annotated soundscape recordings` (9 hits): BirdSet `10.5281/zenodo.19340660`, Western United States `10.5281/zenodo.7050014`, Northeastern United States `10.5281/zenodo.7079380`, Hawai‘i `10.5281/zenodo.7078499` (S12), Southwestern Amazon `10.5281/zenodo.7079124` (S13), Western Ghats `10.5281/zenodo.16881041`, Sierra Nevada `10.5281/zenodo.7525805`, coffee farms `10.5281/zenodo.7525349`, and the dawn-chorus paper DOI `10.3897/BDJ.12.e118315`. Other Zenodo searches covered zebra finch pose, playback sequences, and songbird noise. The records opened from them are named below.

Crossref works and Europe PMC full text were read for the papers cited in the shortlist and the rejected list. OpenAlex returned HTTP 429 for `10.1098/rspb.2024.0922` and `10.1038/s41598-023-47052-5`. Those two were then read from Crossref and Europe PMC. They were not requested from OpenAlex again.

Figshare articles `31989753` and `31989756` were fetched by id from the links in the Kumar paper. The public OSF node `3dmg7` returned HTTP 401. The `view_only` parameter in the paper's OSF link was not used.

## H05 shortlist

### S15. Western Ghats — open this first

Ramesh, Vijay; Kahl, Stefan; Joshi, Viral; Srivathsa, Meghana; Anand, Akshay; Arvind, Chiti; CP, Harikrishnan; Sawant, Suyash; V, Robin V; Klinck, Holger. 2025. "A collection of fully-annotated soundscape recordings from the Western Ghats in India." Zenodo record 16881041, DOI `10.5281/zenodo.16881041`, concept `10.5281/zenodo.16881040`. Version index 0, `is_last` true, parent recid 16881040. `publication_date` 2025-08-15. `access_right` open. Licence field: `{'id': 'cc-by-4.0'}`.

The description says 1,115 recordings, more than 79 hours, 30,324 bounding boxes, 116 species, July 2018 to January 2021. Two projects: AudioMoth units at various forest sites in the Anamalai Hills (sample rate 48 kHz, gain 40 dB, short segments every 5 minutes; the annotated subset is March 2020 to January 2021, excluding April 2020), and eleven ARUs in the Palani hills (nine Song Meter 4, two Song Meter 2), July 2018 to July 2019. The Palani schedule is written as "44000 kHz". That figure is quoted as written and is to verify. All audio was converted to FLAC and resampled to 32 kHz. Files are 4–5 minutes. The description also says 4,800 further recordings from the same deployment are unannotated.

Annotation. Each soundscape was segmented into 10-second clips. Vocalizations in each clip were boxed in time and frequency and given an eBird code (2021 Clements). "All faint, ambiguous, or overlapping calls that could not be reliably identified were excluded." No merge interval is stated. The file list has `annotation.csv` (1,900,854 bytes), not the `annotations.csv` name used in the description. Columns, as described: filename, start and end time in seconds, low and high frequency in kilohertz, eBird code. `species.csv` is 5,499 bytes. `description.pdf` (142,512 bytes) was not read. A missing box is an excluded call, not silence. That limit is the same kind as MABI.

Why it might beat MABI on the count A02 failed. The boxes are drawn on vocalizations inside a 10-second review, and the description states no rule that joins calls across seconds. If the boxes are short and the low and high frequencies are call edges, a 200 ms slice can mean sound, and an out-of-band case can occur. MABI's long padded boxes made both of those rare. This is a description, not a measurement. It does not fix the site side by itself: only the Palani deployment states a count (eleven ARUs). The Anamalai sites are "various", and the two projects are not one community.

Files that can be had without audio: `annotation.csv` and `species.csv`. Do not download `soundscape_data.zip` (9,492,839,299 bytes) or `unlabeled_soundscape_data.zip` (40,334,255,538 bytes).

Units that could be held out. A site, if the filename really carries a site id, and a day. The description's own example does not match its gloss: it says `WGH_0106_001_20181201_072000.flac` "has sequential ID 0160 and was recorded at site S01". To verify.

Overlap. Not S12 or S13. Parts of the collection were the hidden test set of BirdCLEF 2024. Shared editors with other BirdCLEF soundscape deposits (Kahl, Klinck) are not the same recordings.

Verify first. Open `annotation.csv` only. Count distinct site ids, measure box durations, and see whether low and high look like call edges or padded bands. Do not score a response. If there are fewer sites of one community than MABI's 24, this record does not fix the site side of the stop rule.

Sensitive. The description says `recording_location.csv` holds UTM coordinates. The file list has `recording_location.txt` (205 bytes), not a csv. Do not download it for this check. The description also names field observers who are not all dataset authors, and a permit number. Neither is copied here. Threatened species are mentioned as present.

### S16. El Silencio — second H05 lead

Cañas, Juan Sebastián; Toro Gómez, Maria Paula; Benavides-Lopez, Jose Luis; Rodriguez-Buritica, Susana; Ulloa, Juan Sebastian; Caycedo-Rosales, Paula. "El Silencio Multi-Taxonomic: A passive acoustic monitoring dataset for multi-taxonomic identification in the Middle Magdalena, Colombia." Zenodo record 17064353, DOI `10.5281/zenodo.17064353`, concept `10.5281/zenodo.17064351`. Version index 0, `is_last` true, parent recid 17064351. `publication_date` 2025-09-05. Metadata `created` 2026-09-04 and `modified` 2026-11-10. Those three timestamps are reported as the API gave them. `access_right` open. Licence field: `{'id': 'cc-by-4.0'}`.

The description says 770 one-minute files, 12.8 hours, seven sites, March–August 2023, dawn and dusk, AudioMoth, and "~15k" strongly labelled bounding boxes in four taxonomic groups. Seven zip files (`H75`, `H80`, `H82`, `H87`, `H96`, `H23`, `H64`; 474,723,361 to 569,363,796 bytes) and, separately, `strong_labels.csv` (2,409,164 bytes) and `taxonomy_dict.csv` (4,432 bytes). The description says each zip holds one site folder of 110 files. No coordinate file is in the file list.

Annotation. `strong_labels.csv` is described as bounding boxes of species-specific calls and sonotypes. The description says: "This file utilises robust measurements (e.g., 5% and 95% frequency bounds)". The "e.g." means those percentiles are not established as the columns. `group` is the broad class. `label` is a 6-character species or sonotype code. The record says the `UNKNOWN` label "is not a stable class" and "represents mostly several birds that were not identified." Coverage of faint or missed sound is not stated. A missing row versus silence is to verify.

Why it might beat MABI on the band count, and why it may still fail. If the frequency columns are percentile edges of the call, they are tighter than MABI's padded bands, so an out-of-band case should be more common. Seven sites of one deployment can be held out whole, but seven is fewer than MABI's 24, and one-minute files do not by themselves create more sites. Ranked under S15 for that reason.

Overlap. Not the coffee-farm deposit and not S13. The record says it was a test set for BirdCLEF+ 2025. The citation in the record is the CLEF overview paper in CEUR-WS volume 4038, pages 2909–2919, 2025, linked from the record as `https://ceur-ws.org/Vol-4038/paper_232.pdf`. That PDF was not opened. No DOI for it was resolved.

Verify first. Open `strong_labels.csv` only. Read the header, then the same site-count and box-duration checks as S15. If the frequency columns are not call edges, or if fewer than a handful of sites repeat one species pair, stop.

Sensitive. No location file in the list. The description asks readers to write to the authors about corrections and gives an address. That request was not followed. The address is not copied here.

## H07

No candidate found.

A usable record would publish, for a group, a complete call list with caller identity and head or body orientation on the frames before call onset. The searches above returned motion-capture methods, gaze studies and arena code. None published that table. The near misses are in the rejected list so the search is not repeated. S10 and S11 remain the listed leads, with the limits A05 already recorded.

## H04 shortlist

### S17. Magpie-lark duets — closest design match

Ręk, Paweł; Magrath, Robert D. 2023. "The quality of avian vocal duets can be assessed independently of the spatial separation of signallers." Scientific Reports, issued 2023-09-30. DOI `10.1038/s41598-023-43508-w`. Europe PMC `PMC10543378`. Crossref licence, both `tdm` and `vor`: `https://creativecommons.org/licenses/by/4.0`.

Design, from the open-access full text. One speaker, "to test specifically for the effects of acoustic timing, independently of their interactions with visual cues and direct spatial effects." Six treatments on 144 mated pairs, 24 pairs each. The treatments differ in the temporal pattern of male and female notes: regular tempo at 1 note/s; regular tempo with each note delayed 59 ms (described as 20 m at 340 m/s); regular notes offset by 59 ms, 12 pairs initiated by the closer bird and 12 by the further bird; one caller irregular; both irregular, with copying, 12 pairs without lag and 12 with lag; fully irregular, with overlap. Each playback used eight notes. "Each playback was different." "Playbacks originated from high-quality recordings of duets from 144 local pairs, so that each pair received a unique exemplar from unfamiliar birds (> 2 km)." This is more than a two-by-two, and the sequences are constructed. The only delay length stated is 59 ms. It is not a series of gap lengths.

Data. "The data reported in this paper are available in electronic supplementary material, Dataset S1." No Dryad, Figshare, OSF or Zenodo record is named in the text that was read. Dataset S1 was not opened. The full text points at supplementary material "at `10.1038/s41598-023-43508-w`", which is the article DOI, not a file URL. A file listing was not seen.

Units. 144 pairs, 24 per treatment, and 144 source recordings if the sentence above means one exemplar per subject pair. Whether one source duet was edited into more than one treatment is not stated. To verify.

Overlap. Not S06 or S14.

Verify first. Open Dataset S1 only. Check that it has one row per pair, a treatment code, and a source-recording id that can be held out whole. If one duet was edited into every treatment and the id is absent, there is no stimulus set to hold out. Do not score approach or duet efficacy while checking the key.

Sensitive. Pairs are local to the study and exemplars came from birds more than 2 km away. No coordinates were copied. The article's data sentence does not name a person to contact.

### S18. Kumar et al. — graded factor, not call order

Kumar, Agnishikhe; Wu, Jiahao; Ding, Ping; Bro-Jørgensen, Jakob; Dutour, Mylène; Martínez, Ari E.; Si, Xingfeng; Zhang, Qiang; Goodale, Eben. "Species diversity increases information flow about predation in bird communities." PLOS Biology, issued 2026-11-24. DOI `10.1371/journal.pbio.3003805`. Europe PMC `PMC13795681`. Crossref licence URL for the version of record: `http://creativecommons.org/licenses/by/4.0/`.

The graded factor is mobbing-call richness of 1, 2, 4 or 8 species, crossed with two ways of building the playback. Standardized exemplars hold the rate at 104 calls per minute. Non-standardized exemplars let the rate rise with richness. The text says 406 trials of this manipulative experiment, plus seven cricket-control trials "which elicited no response." Outcomes are heterospecific mobbing: individuals, species, call rate, latency, and frequency range. That is not an ABC–D order test. It is listed because the open H04 note asks for a graded factor, and this design has one. A plan about call order, gap length or source separation should not start here.

The 30 s sound and 30 s silence, repeated seven times, is a different experiment. The methods place a Collared Owlet model and one of four playback files, "chosen randomly (of the three models and four playback sound files)", on one speaker at 90 dB at 1 m, and score approach within 30 m during that period. Those files were the raw material for later exemplars. They are not the graded richness playback.

Where. The figure caption places the manipulative experiment on the largest island of the fragmentation gradient (7 sites) at Thousand Island Lake. The methods say the same experiment was conducted at seven sites on the largest island. The two other gradients (latitude, 10 nature reserves; fragmentation, 59 transects on 41 islands) are predation presentations, not the graded factor.

Data. The article points at `10.6084/m9.figshare.31989753` and `10.6084/m9.figshare.31989756`. The Figshare API for those ids returned version 1, both published 2026-10-12:

- `10.6084/m9.figshare.31989753.v1`, dataset, 11,338,659 bytes. Files: `species diversity on public information data - latitudinal gradient, 10.12.2026.zip` (11,115,243 bytes); `species diversity on public information data - fragmentation gradient, 4.13.26.xlsx` (79,618 bytes); `species diversity on information flow data, 4.13.26.xlsx` (143,798 bytes).
- `10.6084/m9.figshare.31989756.v1`, the code record. Not run. Not read.

The Figshare author field is the string "Data and code", with ORCID `0000-0003-3259-3843`. It is not a personal name. Licence on both records, as returned: `{"value": null, "name": null, "url": null}`. Reuse terms are not stated. Same pattern as S06. Do not copy a file into Git. The article is CC BY 4.0. That is the article, not the Figshare files.

The information-flow workbook is the likely per-trial table. It was not opened, so a stimulus-set key is not established. Seven sites could be held out whole if the sheet has a site column. To verify.

Overlap. Eben Goodale is also a creator on the WABAD Zenodo record below. No shared recording is stated. Not S06 or S14.

Verify first. Open only `species diversity on information flow data, 4.13.26.xlsx`. Check one row per trial, columns for richness and construction method, and an exemplar or file id that can be held out whole. Do not score mobbing while checking the key. If the sheet has no exemplar id, the 406 trials cannot be split by stimulus set.

Sensitive. The methods state an island area and a minimum spacing. No point coordinate was copied.

## H06

No non-Dryad repeated-gap onset table found. S09 remains the listed source.

The Kumar 30 s / 30 s cycle is the owl elicitation above. The stated outcome is approach and mobbing during the playback period, not an onset in each quiet interval. The other noise deposits that were opened are in the rejected list. They publish song-rate or song-structure tables, or scripts for continuous natural noise, not a vocalization onset inside a repeated gap.

## H03

No candidate found that separates an object's movement from its location. The papers opened for this question move a model at the nest, or play alarm calls, and do not cross movement with location. They are in the rejected list. S04 and S05 remain the listed playback counts, and they tie the motion to one location.

## What to open first

1. S15 `annotation.csv` only. Not the audio, not `recording_location.txt`, not `description.pdf`. Count site ids, measure box durations, and judge whether low and high are call edges. A missing row is an excluded call until the sheet shows otherwise. Do not score a response. This is the one H05 check worth doing before any new plan.
2. S18 `species diversity on information flow data, 4.13.26.xlsx` only, if a graded playback is the next H04 question. Confirm one row per trial, the richness and construction columns, and an exemplar id. Reuse terms are unstated, so do not copy the file into Git.

S17 is the better match to call order, but Dataset S1 had no file listing in the text that was read. Opening Dataset S1, when the journal page serves it, is the same stimulus-key audit. Do not start a plan on S17 until that sheet is seen.

## Rejected, and why

### H05

Northeastern United States (Sapsucker Woods). Kahl, Stefan; Charif, Russell; Klinck, Holger. Zenodo record 7079380, DOI `10.5281/zenodo.7079380`, concept `10.5281/zenodo.7018483`, version index 1, `is_last` true, parent recid 7018483, `publication_date` 2022-08-24. Licence id `cc-by-4.0`. `access_right` open. 285 hour-long recordings, 50,760 boxes, 81 species, 2017, 30 SWIFT recorders. Protocol: one 1-hour file from one of the 30 units for each hour of one day per week, February–August 2017, excluding files shorter than one hour or with no bird vocalization. "Annotators were allowed to combine multiple consecutive calls of one species into one bounding box label if pauses between calls were shorter than five seconds." Version 2 adds unidentifiable calls as `????`. `annotations.csv` is 3,179,389 bytes. `recording_location.txt` is 78 bytes and the description says it holds longitude and latitude. Not downloaded. Reject: the five-second merge sits on the 0.5–1.5 s scale of the H05 test. More recorders do not offset that. Laurel Symes is named in the acknowledgements and is an S08 author. The place and year differ (Ithaca, 2017). Not shown to be the same recordings. Not S07.

Weldy et al. dawn chorus. Paper DOI `10.3897/BDJ.12.e118315`, Europe PMC `PMC11077265`. Dataset Zenodo record 10895837, DOI `10.5281/zenodo.10895837`, concept `10.5281/zenodo.8047849`, `publication_date` 2024-03-29, version index 6, `is_last` true. Licence id `cc-by-4.0`. `access_right` open. 1,575 five-minute recordings from 525 sites in 2022 on federally managed land in western California, Oregon and Washington. The Zenodo description says 141 recordings (11.75 hours) fully labeled with 39,717 annotations for 118 sound types, plus 215 recordings partially annotated with 1,466 annotations. The paper disagrees and is quoted rather than averaged: the abstract says "141 being fully annotated (n = 32,994 annotations)"; the results say "We fully annotated 11.75 hours of audio with 32,994 labels for 115 sonotypes. An additional 216 files were partially annotated with 5,278 labels" and "20,737 auditing labels". Method, from the paper: "Two trained annotators labelled each 2-second window with labels from the set of potential sound types. Unknown signals were labelled ‘unknown,’ and clips with no biotic signals ... were labelled ‘empty.’ Windows were labelled ‘complete’ and considered fully annotated when every signal was assigned an annotation." The annotation tables use the start and end of the 2-second clip. Exact sites are reduced to township and range. Separate tables exist (`acoustic_annotations.tsv` 2,380,053 bytes, `partial_annotations.tsv` 290,181, `annotation_metadata.tsv` 30,355, and others). None was downloaded. Reject: a 2-second presence tag cannot support a 0.5–1.5 s window or a 200 ms band test. Possible geographic overlap with the Sierra Nevada and Western United States deposits below was not shown.

Sierra Nevada. Clapp, Mary; Kahl, Stefan; Meyer, Erik; McKenna, Megan; Klinck, Holger; Patricelli, Gail. Zenodo record 7525805, DOI `10.5281/zenodo.7525805`, concept `10.5281/zenodo.7525804`, `publication_date` 2023-01-11, version index 0, `is_last` true. Licence id `cc-by-4.0`. 100 recordings of 10 minutes, 10,296 boxes, 21 species, 10 lakes in Sequoia and Kings Canyon, morning hours on 9–12 July 2015. Boxes of calls in time and frequency (hertz). Unidentifiable sounds marked `????`. No "combine" or pause rule was found in the description. `annotations.csv` is 631,187 bytes. `recording_location.txt` is 105 bytes. The description says the lakes are "above 3,000 km in elevation". Quoted as written; the unit is to verify. Reject: 10 sites and four days, fewer sites than MABI, so it does not repair the site side.

Western United States. Kahl, Stefan; Wood, Connor M.; Chaon, Philip; Peery, M. Zachariah; Klinck, Holger. Zenodo record 7050014, DOI `10.5281/zenodo.7050014`, concept `10.5281/zenodo.7050013`, `publication_date` 2022-09-05. Licence id `cc-by-4.0`. 33 hour-long files, 20,147 boxes, 56 species, Lassen and Plumas National Forests, May–August 2018. Same five-second merge sentence as Sapsucker Woods. The example filename `SNE_001_20180509_050002.flac` has no site id. `recording_location.txt` is 100 bytes. The description gives an elevational and latitudinal span of the study area. Those spans are not site coordinates and are not copied here. Reject: five-second merge, and 33 files with no site id in the filename example.

Coffee farms. Vega-Hidalgo, Álvaro; Kahl, Stefan; Symes, Laurel B.; Ruiz-Gutiérrez, Viviana; Molina-Mora, Ingrid; Cediel, Fernando; Sandoval, Luis; Klinck, Holger. Zenodo record 7525349, DOI `10.5281/zenodo.7525349`, concept `10.5281/zenodo.7525348`, `publication_date` 2023-01-11. Licence id `cc-by-4.0`. 34 hour-long files, 6,952 boxes, 89 species, Jardín, Colombia and San Ramon, Costa Rica, 2019. Five-second merge. Overlapping selections were allowed. The example filename includes a site id. The description says region coordinates are in `recording_location.txt` (177 bytes) and "Recording location coordinates are not included due to data privacy." Site count is not stated. Reject: the five-second merge. Laurel B. Symes is an author and an S08 author. That is a person, not a demonstrated shared recording.

Kenya. Kahl, Stefan; Reers, Hendrik; Cherutich, Francis; Jacot, Alain; Klinck, Holger. Zenodo record 10943500, DOI `10.5281/zenodo.10943500`, concept `10.5281/zenodo.10943499`, `publication_date` 2024-04-08. Licence id `cc-by-4.0`. 35 recordings, 32 hours, 10,294 labels, 176 species, west and southwest of Lake Baringo, written as "Dezember 2021" to February 2022. "Provided labels mark the center of each bird call." `annotations.csv` columns, as described: filename, start and end time in seconds, eBird code. No frequency column. Files were converted to MP3 and then published as FLAC. `recording_location.txt` is 142 bytes. Reject: no frequency edge, so the two band conditions cannot be defined. BirdCLEF 2023 test data, in part.

Annotated subset of the Australian Acoustic Observatory. Doohan, Brendan; Roe, Paul; denton, tom. Zenodo record 23108062, DOI `10.5281/zenodo.23108062`, concept `10.5281/zenodo.23108061`, `publication_date` 2026-10-02. Licence id `cc-by-4.0`. 13 hours, 22,828 boxes, 173 species, Eastern Australia, 2019–2024, 10 sites with four sensors each, "selected ... to maximise the geographic spread". Five-minute chunks chosen for overlap. Merge rule: consecutive vocalisations of one species may be one box "if pauses between vocalisations were shorter in duration than the previous vocalisation". One zip, `doohan_a2o.zip`, 973,349,954 bytes, so the annotation table is not a separate file. The description says `recording_location.txt` holds longitude and latitude. Reject: sites were spread so that one community does not repeat, the merge rule can hide a short gap, and the table cannot be fetched without the archive.

WABAD. Pérez-Granados, Cristian, and 101 further creators on the Zenodo record, including Pooja Panwar, Aaron S. Weed, Patrick J. Hart, Amanda K. Navine and Eben Goodale. Paper: Ecology, DOI `10.1002/ecy.70317`, Europe PMC `PMC12881925`. Dataset concept `10.5281/zenodo.14191523`. The paper's data-availability statement points at `10.5281/zenodo.17293588` (record 17293588, `publication_date` 2025-10-08, version index 2, `is_last` false). A later version was fetched: record 20513304, DOI `10.5281/zenodo.20513304`, `publication_date` 2026-06-02, version index 3, `is_last` true. Both list `access_right` open and licence id `cc-by-4.0`. Both descriptions say: "The dataset is published under a Creative Commons Attribution Non Commercial 4.0 International copyright." The paper abstract says: "The dataset is published under a Creative Commons Attribution 4.0 International license". The paper's own licence, in the Europe PMC text, is `http://creativecommons.org/licenses/by-nc-nd/4.0/`. These four statements are quoted, not reconciled. Counts, from the paper and the matching Zenodo description: 5,047 minutes, 91,931 vocalizations, 1,192 species, 72 sites, 29 locations, 13 biomes, with start and end time and upper and lower frequency. `Pooled annotations.csv` is 8,717,789 bytes on both opened versions. `Metadata.csv` is 13,681 bytes on the paper-cited version and 13,680 bytes on the 2026-06-02 version. `README.txt` (972 bytes) was not downloaded. Both versions include files named `MABI.zip` (137,713,901 bytes) and `HAK.zip` (254,370,552 bytes). S08 uses the park code MABI. S12's deposit is from Hawai‘i, and the S12 description names Hakalau. Whether these zips are those recordings was not established. Reject: about two or three sites per location across 13 biomes cannot repeat one species pair at many sites the way MABI's 24 sites of one avifauna could, and the overlap with S08 and S12 is unresolved. Do not treat the versions as the same file set.

Walters et al. "Multiscale acoustic temporal niche partitioning of pineland birds across a species richness gradient." Scientific Reports, issued 2026-07-28. DOI `10.1038/s41598-026-62575-3`. Crossref licence URLs are `https://creativecommons.org/licenses/by/4.0` for text-and-data mining from 2026-07-28 and for the version of record from 2026-11-24. The abstract describes five pineland species in Florida at a 1-minute scale and a 3-hour dawn-chorus scale. Reject: those scales are coarser than the H05 window. The data-availability sentence was not read.

BirdSet, BioDCASE 2026 Task 4. Rauch, Lukas; Herde, Marek; McEwen, Ben. Zenodo record 19340660, DOI `10.5281/zenodo.19340660`, concept `10.5281/zenodo.19191602`. `publication_date` 2026-03-31, version index 1, `is_last` true. Licence id `cc-by-4.0`. `BirdSet_BASEAL.zip`, 225,207,567 bytes. Embeddings only (Perch v2, 1,536 dimensions) for subsets named `HSN_BASEAL`, `POW_BASEAL` and `UHH_BASEAL`. The `POW` and `UHH` names match S07 and S12. Treat as overlap, not as a new annotation source. The zip was not downloaded.

AVISNet. "AVISNet: An edge-computing model for acoustic identification of species from the Doñana bird community." DOI `10.1371/journal.pone.0360378`. A search hit. The full text was not read, so a many-site box table was not established. Not accepted.

### H07

Fujibayashi and Abe. "A behavioral analysis system MCFBM enables objective inference of songbirds’ attention during social interactions." Cell Reports Methods, issued 2024-09. DOI `10.1016/j.crmeth.2024.100844`. Europe PMC `PMC11440064`. Crossref version-of-record licence URL: `http://creativecommons.org/licenses/by-nc/4.0/`. Marker-based capture of several freely moving zebra finches, including head direction. Data statement: "Data generated in this study are available from the lead contact without restriction." The code is described as deposited, and the DOI in the key-resources table was not copied because the markup did not include it. On request. No statement that calls are exhaustively labeled or that pose extends before call onset. The request to contact the authors was not followed.

SMART-BARN. Nagy, Máté; Naik, Hemal; Kano, Fumihiro; Carlson, Nora; Koblitz, Jens C.; Wikelski, Martin; Couzin, Iain D. Science Advances, DOI `10.1126/sciadv.adf8068`, Europe PMC `PMC10854427`. The paper describes an arena tracking at 300 Hz and says the data needed to evaluate the conclusions are in the paper and the supplementary materials. Code record: Zenodo `10.5281/zenodo.7890292`, Hemal Naik, `publication_date` 2023-05-03, licence id `apgl-v3`, one zip of 652,948 bytes. That description points at a data record, which was fetched: Zenodo record 7892951, DOI `10.5281/zenodo.7892951`, `publication_date` 2023-05-03, licence id `cc-by-4.0`, `access_right` open, file `SMART_BARN_Dataset.zip` of 6,032,174,477 bytes. The description says the zip holds case studies for reproducing results and sample data to run the code, and it links audio-processing code, "Head eye calibration for pigeon Gaze", and motion-capture code. The archive was not opened. Not shown to be a bird-group call dataset with pose before call onset.

Crow gaze. Itahara and Kano. Journal of Experimental Biology, DOI `10.1242/jeb.246514`, Europe PMC `PMC11007591`. Article licence `https://creativecommons.org/licenses/by/4.0/`. Motion capture of head and gaze in large-billed crows. Processed data are described as being on OSF. The public node `3dmg7` returned HTTP 401. The paper's link includes a `view_only` parameter. That parameter was not used. Not a multi-bird call sequence.

### H04

Zhou et al. Ecology and Evolution, DOI `10.1002/ece3.72338`, Europe PMC `PMC12611347`. Oriental reed warbler alarm syllables of graded urgency, not ordered call combinations. "The data related to this study have been submitted simultaneously as Supporting Information and are also available from the corresponding author upon reasonable request." The supplement was not opened. The request was not followed.

Engesser et al. "Seeds of language-like generativity in bird call combinations." DOI `10.1098/rspb.2024.0922`. The full text was not read, so a public per-trial table was not established. Not accepted.

### H06

Swainson's thrush. Mathews et al. "Swainson's thrushes vary singing behaviour across ambient noise gradients and rapidly adjust songs in response to experimental traffic noise." Royal Society Open Science, DOI `10.1098/rsos.252553`, Europe PMC `PMC13714393`. Article licence `http://creativecommons.org/licenses/by/4.0/`. Data: Zenodo record 21679111, DOI `10.5281/zenodo.21679111`, concept `10.5281/zenodo.21679110`, `publication_date` 2026-07-29, licence id `cc-by-4.0`. Files: `SWTH_song rate data.xlsx` (13,305 bytes), `SWTH_song structure data.xlsx` (119,269 bytes), and two R scripts. The tables and scripts were not downloaded. The scripts were not run. Reject: song rate and song structure under traffic noise, not an onset inside a repeated gap.

Natural noise. Reed, Veronica; Toth, Cory; Wardle, Ryan; Gomes, Dylan; Barber, Jesse; Francis, Clinton. Zenodo record 4780628, DOI `10.5281/zenodo.4780628`, `publication_date` 2021-10-26, version index 0, `is_last` true. Licence id `mit-license`. `access_right` open. Landscape playback of rivers, surf and cicada noise to lazuli buntings and spotted towhees. Files are three R scripts only (19,464, 4,958 and 12,381 bytes). Not downloaded and not run. Reject: continuous natural noise, and no onset table. A Dryad record with the same title appeared in the same search and was not opened.

### H03

Ha et al. "Unlearned adaptive responses to heterospecific referential alarm calls in two bird species from separate evolutionary lineages." Scientific Reports, issued 2023-11-20. DOI `10.1038/s41598-023-47052-5`, Europe PMC `PMC10662011`. Crossref licence, both `tdm` and `vor`: `https://creativecommons.org/licenses/by/4.0`. Heterospecific referential alarm calls. Models (a snake body, a cat's tail, a jay's head) were moved at the nest. Each pair received one of three predator treatments. Playback of snake-alarm calls used a speaker at the nest box. Movement is not separated from location. Data "are available from the authors ... upon request." The sentence names an address. The address was not copied and the authors were not contacted. The methods print point coordinates. Those were not copied.

Zhou, Radford and Magrath. "To flee or wait and see? Response of incubating white-browed scrubwrens to information about danger." Behavioral Ecology, DOI `10.1093/beheco/arag006`, Europe PMC `PMC13017106`. Incubating females, playback of aerial alarms, mobbing alarms, footstep sounds and rosella calls. Looking and flight, not a moving object crossed with a location. The reference list gives the data DOI `10.17632/xzwp62vny3.1`. That record was not opened. Reject on the design.

## Not established

- Box durations, site counts and frequency-edge definitions for S15 and S16. The descriptions suggest them. The tables were not opened.
- Whether S17 Dataset S1 has a source-recording id, and whether each pair heard one treatment or several. The arithmetic 6 × 24 = 144 is the count in the text. The phrase "in randomised order" was not resolved beyond that.
- Whether the S18 workbook has one row per trial and an exemplar id.
- Whether WABAD's `MABI.zip` and `HAK.zip` are the S08 and S12 recordings.
- Which of the four WABAD licence sentences governs the files.
- The Walters data-availability sentence.
- The Engesser and AVISNet data statements. The papers were not read in full.
- File-download behaviour in a browser. Metadata said `open` or returned a public API response. No file was requested.
