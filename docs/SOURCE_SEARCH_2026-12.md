# Source search, 2026-12-28

Search for published datasets that could carry the open questions. This note records what was found in landing pages, metadata APIs, record descriptions and open-access article text. No dataset file, audio, video or archive was downloaded or read. No row was added to the [recording register](../tools/recording-register.md). Accepted leads are S15–S18 in [SOURCES.md](../SOURCES.md).

Checked again on 2026-12-29, by a second reader with separate requests: the Zenodo record fields and file lists for S15 and S16, the Crossref entries for S17 and S18, the Figshare record for S18, and the design sentences quoted for S17 and S18 from the Europe PMC full text. The fields and the quoted sentences matched. The rejected records were not fetched a second time. A review on 2026-12-30 found readings and criteria that were wrong although the quotes were right. They are fixed in the text and listed under [Corrections](#corrections).

S01–S14 were already listed and are not proposed again. S08 stays closed for a behavioural test of H05 by the frozen stop rule in [A02](../experiments/h05_mabi_coverage/README.md). S07, S12 and S13 stay the other H05 leads. S10 and S11 stay the H07 leads; [A05](../experiments/h07_sync/README.md) says what they lack. S06 and S14 stay the H04 leads; [B04](../experiments/h04_transfer/README.md) has already read every S06 outcome. S09 stays the H06 lead.

Update, 2026-12-30: by their record descriptions S12 has four sites and S13 seven, under the 8 supporting sites of the A02 rule, so neither can carry a test of H05 alone. S07 stays an open lead: its description gives no site count. See the [source requirements](H05_SOURCE_REQUIREMENTS.md).

Update, 2027-01-02: S07 has four recordings, so it cannot reach eight sites either. A [second search for H05](SOURCE_SEARCH_2027-01.md) answers the AVISNet and microphone-array items left open below and confirms the rejection of Weldy et al. WABAD stays open: its sites per study area, whether `MABI.zip` and `HAK.zip` are the S08 and S12 recordings, and which licence sentence governs.

## What would beat the last failures

H05. A02 on DatasetMABI found 24 sites and 24 dates. The best pair still left only 19 out-of-band potential pairs, eight sites with a pair in both band conditions, and two sites with five in each. The stop rule reads thin.

The bar is the one A02 [froze](../experiments/h05_mabi_coverage/PLAN.md), not MABI's 24 sites. A supporting site has at least five potential pairs in each band condition. Fewer than 8 supporting sites, or fewer than 100 potential pairs in either condition, is thin. Adequate takes at least 12 supporting sites and 400 potential pairs in each condition, still true without the site that holds the most pairs, and no site may hold more than 25% of the pairs in either condition. Anything between is marginal. MABI's 24 sites held 2 supporting ones. So a raw count below 8 sites of one community rules a source out alone, and a higher count only permits a coverage audit.

A02 ties part of the scarcity to padded boxes: the bands taken from them are 2.5 to 6.5 kHz wide, and the out-of-band condition allows 10% overlap. Long boxes are a separate limit. 2,923 kept boxes exceed 30 s, 2,665 of them REVI, which is in neither role of the best pair. Such a box does not show sound in a given 200 ms. A02 did not measure how many endings rest on them. A missing box is not silence.

A later test needs species A to stop, often, with a third species C annotated in the last 200 ms before that ending, inside B's band in one condition and outside it in the other, at many independent sites of one community. C continuing after the ending is a descriptive variant only, because it selects episodes by their future ([methodology](METHODOLOGY.md)). A useful table has short time-frequency boxes or onsets and offsets, no merge rule at the 0.5–1.5 s scale of the test, and enough sites that the same pair can be held out whole. Issue #8 also asks for simultaneous recordings of one chorus from several points. That was not a criterion of this search.

H07. A05 could not verify a clock in camera frames, pose in the 800–150 ms window before onset, or a complete call list. A candidate needs per-individual call attribution, complete coverage over a continuous window, and head or body orientation before call onset on a documented clock.

H04. S06 is a two-by-two of order and speaker count, and every outcome has been read. The open question needs call combinations with a graded factor, or more than a two-by-two (a varied gap, source separation, or artificial sequences), plus a per-trial table and a stimulus-set key that can be held out whole.

H06. Repeated timed gaps and a per-vocalization onset, preferably not on Dryad. S09 is already listed. Issue #8 names a narrower gap, playback with unpredictable gap timing, which is what separates anticipation from a reaction to silence. That was not a criterion of this search.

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

Crossref works records were read for the papers cited in the shortlist and the rejected list. Europe PMC full text was read for the papers whose methods or data statements are quoted below. It was not read for Engesser et al. or AVISNet, and Walters et al. is cited from its abstract. OpenAlex returned HTTP 429 for `10.1098/rspb.2024.0922` (Engesser et al.) and `10.1038/s41598-023-47052-5` (Ha et al.). Their Crossref and Europe PMC records were used instead, with the full text for Ha et al. only. They were not requested from OpenAlex again.

Figshare articles `31989753` and `31989756` were fetched by id from the links in the Kumar paper. The public OSF node `3dmg7` returned HTTP 401. The `view_only` parameter in the paper's OSF link was not used.

## H05 shortlist

### S15. Western Ghats — open this first

Ramesh, Vijay; Kahl, Stefan; Joshi, Viral; Srivathsa, Meghana; Anand, Akshay; Arvind, Chiti; CP, Harikrishnan; Sawant, Suyash; V, Robin V; Klinck, Holger. 2025. "A collection of fully-annotated soundscape recordings from the Western Ghats in India." Zenodo record 16881041, DOI `10.5281/zenodo.16881041`, concept `10.5281/zenodo.16881040`. Version index 0, `is_last` true, parent recid 16881040. `publication_date` 2025-08-15. `access_right` open. Licence field: `{'id': 'cc-by-4.0'}`.

The description says 1,115 recordings, more than 79 hours, 30,324 bounding boxes, 116 species, July 2018 to January 2021. Two projects: AudioMoth units at various forest sites in the Anamalai Hills (sample rate 48 kHz, gain 40 dB, short segments every 5 minutes; the annotated subset is March 2020 to January 2021, excluding April 2020), and eleven ARUs in the Palani hills (nine Song Meter 4, two Song Meter 2), July 2018 to July 2019. The Palani schedule is written as "44000 kHz". That figure is quoted as written and is to verify. All audio was converted to FLAC and resampled to 32 kHz. Files are 4–5 minutes. The description also says 4,800 further recordings from the same deployment are unannotated.

Annotation. Each soundscape was segmented into 10-second clips. Vocalizations in each clip were boxed in time and frequency and given an eBird code (2021 Clements). "All faint, ambiguous, or overlapping calls that could not be reliably identified were excluded." No merge interval is stated. The file list has `annotation.csv` (1,900,854 bytes), not the `annotations.csv` name used in the description. Columns, as described: filename, start and end time in seconds, low and high frequency in kilohertz, eBird code. `species.csv` is 5,499 bytes. `description.pdf` (142,512 bytes) was not read. A missing box can be silence, a missed call or an excluded call, and the table alone does not tell them apart. MABI has the same limit.

Why it might beat MABI on the count A02 failed. If the low and high frequencies are call edges, the bands are narrower than MABI's padded ones, and an out-of-band case should be more common. Separately, the boxes are drawn on vocalizations inside a 10-second review, and the description states no rule that joins calls across seconds. If they are short, a box is better evidence of sound in a 200 ms slice. This is a description, not a measurement. It does not fix the site side by itself: only the Palani deployment states a count (eleven ARUs). The Anamalai sites are "various", and the two projects are not one community.

Files that can be had without audio: `annotation.csv` and `species.csv`. Do not download `soundscape_data.zip` (9,492,839,299 bytes) or `unlabeled_soundscape_data.zip` (40,334,255,538 bytes).

Units that could be held out. A site, if the filename really carries a site id, and a day. The description's own example does not match its gloss: it says `WGH_0106_001_20181201_072000.flac` "has sequential ID 0160 and was recorded at site S01". To verify.

Overlap. Not S12 or S13. Parts of the collection were the hidden test set of BirdCLEF 2024. Shared editors with other BirdCLEF soundscape deposits (Kahl, Klinck) are not the same recordings.

Verify first. Open `annotation.csv` only. Count distinct site ids, measure box durations, and see whether low and high look like call edges or padded bands. Do not score a response. Fewer than 8 sites in one project rules that project out alone. A higher count only permits a coverage audit against the A02 thresholds. The two projects are counted apart. Measuring the boxes exposes those sites: as A02 says of MABI, a later test on inspected sites is exploratory. Name any sites to be held back before the table is opened.

Sensitive. The description says `recording_location.csv` holds UTM coordinates. The file list has `recording_location.txt` (205 bytes), not a csv. Do not download it for this check. The description also names field observers who are not all dataset authors, and a permit number. Neither is copied here. Threatened species are mentioned as present.

### S16. El Silencio — H05 background, too few sites alone

Cañas, Juan Sebastián; Toro Gómez, Maria Paula; Benavides-Lopez, Jose Luis; Rodriguez-Buritica, Susana; Ulloa, Juan Sebastian; Caycedo-Rosales, Paula. "El Silencio Multi-Taxonomic: A passive acoustic monitoring dataset for multi-taxonomic identification in the Middle Magdalena, Colombia." Zenodo record 17064353, DOI `10.5281/zenodo.17064353`, concept `10.5281/zenodo.17064351`. Version index 0, `is_last` true, parent recid 17064351. `publication_date` 2025-09-05. Metadata `created` 2026-09-04 and `modified` 2026-11-10. Those three timestamps are reported as the API gave them. `access_right` open. Licence field: `{'id': 'cc-by-4.0'}`.

The description says 770 one-minute files, 12.8 hours, seven sites, March–August 2023, dawn and dusk, AudioMoth, and "~15k" strongly labelled bounding boxes in four taxonomic groups. Seven zip files (`H75`, `H80`, `H82`, `H87`, `H96`, `H23`, `H64`; 474,723,361 to 569,363,796 bytes) and, separately, `strong_labels.csv` (2,409,164 bytes) and `taxonomy_dict.csv` (4,432 bytes). The description says each zip holds one site folder of 110 files. No coordinate file is in the file list.

Annotation. `strong_labels.csv` is described as bounding boxes of species-specific calls and sonotypes. The description says: "This file utilises robust measurements (e.g., 5% and 95% frequency bounds)". The "e.g." means those percentiles are not established as the columns. `group` is the broad class. `label` is a 6-character species or sonotype code. The record says the `UNKNOWN` label "is not a stable class" and "represents mostly several birds that were not identified." Coverage of faint or missed sound is not stated. A missing row versus silence is to verify.

Why it might beat MABI on the band count, and why it still fails alone. If the frequency columns are percentile edges of the call, they are tighter than MABI's padded bands, so an out-of-band case should be more common. The site side cannot pass. Seven sites in total is below the 8 supporting sites of A02's thin line, whatever the boxes look like. S16 is kept as background for box and band quality. It cannot carry a test of H05 alone, and pooling it with another community would need its own reviewed plan.

Overlap. Not the coffee-farm deposit and not S13. The record says it was a test set for BirdCLEF+ 2025. The citation in the record is the CLEF overview paper in CEUR-WS volume 4038, pages 2909–2919, 2025, linked from the record as `https://ceur-ws.org/Vol-4038/paper_232.pdf`. That PDF was not opened. No DOI for it was resolved.

Verify first. Nothing, unless a reviewed plan needs a seven-site source. Then open `strong_labels.csv` only, read the header, and check box durations and whether the frequency columns are call edges. A coverage audit under the A02 rule would return thin by the site count.

Sensitive. No location file in the list. The description asks readers to write to the authors about corrections and gives an address. That request was not followed. The address is not copied here.

## H07

No candidate found.

A usable record would publish, for a group, a complete call list with caller identity and head or body orientation on the frames before call onset. The searches above returned motion-capture methods, gaze studies and arena code. None published that table. The near misses are in the rejected list so the search is not repeated. S10 and S11 remain the listed leads, with the limits A05 already recorded.

## H04 shortlist

### S17. Magpie-lark duets — closest design match

Ręk, Paweł; Magrath, Robert D. 2023. "The quality of avian vocal duets can be assessed independently of the spatial separation of signallers." Scientific Reports, issued 2023-09-30. DOI `10.1038/s41598-023-43508-w`. Europe PMC `PMC10543378`. Crossref licence, both `tdm` and `vor`: `https://creativecommons.org/licenses/by/4.0`.

Design, from the open-access full text. One speaker, "to test specifically for the effects of acoustic timing, independently of their interactions with visual cues and direct spatial effects." Six treatments on 144 mated pairs, 24 pairs each. The treatments differ in the temporal pattern of male and female notes: regular tempo at 1 note/s; regular tempo with each note delayed 59 ms (described as 20 m at 340 m/s); regular notes offset by 59 ms, 12 pairs initiated by the closer bird and 12 by the further bird; one caller irregular; both irregular, with copying, 12 pairs without lag and 12 with lag; fully irregular, with overlap. Each playback used eight notes. "Each playback was different." "Playbacks originated from high-quality recordings of duets from 144 local pairs, so that each pair received a unique exemplar from unfamiliar birds (> 2 km)." This is more than a two-by-two, and the sequences are constructed. The only delay length stated is 59 ms. It is not a series of gap lengths.

Data. "The data reported in this paper are available in electronic supplementary material, Dataset S1." No Dryad, Figshare, OSF or Zenodo record is named in the text that was read. Dataset S1 was not opened. The full text points at supplementary material "at `10.1038/s41598-023-43508-w`", which is the article DOI, not a file URL. The Europe PMC full text lists two supplementary files: `41598_2023_43508_MOESM1_ESM.xlsx` (16,919 bytes, "Supplementary Information 1") and `41598_2023_43508_MOESM2_ESM.pdf` (130,143 bytes, "Supplementary Table 1"). The workbook is the likely Dataset S1. Neither file was opened.

Units. 144 pairs, 24 per treatment. "Each pair of birds received only one playback." With a unique exemplar for each pair, the exemplar and the listening pair are the same unit, and the comparison between treatments is between pairs. No pair is heard under several treatments, so a sound set cannot be withheld across all treatments, as B04 did on S06, unless Dataset S1 shows source duets shared between treatments. The text does not state such sharing. To verify.

Overlap. Not S06 or S14.

Verify first. Open `41598_2023_43508_MOESM1_ESM.xlsx` only, by the [key-check procedure](#checking-a-key-without-reading-outcomes). Check that it has one row per pair, a treatment code, and a source-recording id, and whether one source duet serves more than one treatment. If duets are shared and the id is absent, linked rows cannot be held out together. The responses to playback, such as song and duet counts, are outcomes and stay unread.

Sensitive. Pairs are local to the study and exemplars came from birds more than 2 km away. No coordinates were copied. The article's data sentence does not name a person to contact.

### S18. Kumar et al. — H04 background, graded richness and not call order

Kumar, Agnishikhe; Wu, Jiahao; Ding, Ping; Bro-Jørgensen, Jakob; Dutour, Mylène; Martínez, Ari E.; Si, Xingfeng; Zhang, Qiang; Goodale, Eben. "Species diversity increases information flow about predation in bird communities." PLOS Biology, issued 2026-11-24. DOI `10.1371/journal.pbio.3003805`. Europe PMC `PMC13795681`. Crossref licence URL for the version of record: `http://creativecommons.org/licenses/by/4.0/`.

The graded factor is mobbing-call richness of 1, 2, 4 or 8 species, crossed with two ways of building the playback. Standardized exemplars hold the rate at 104 calls per minute. Non-standardized exemplars let the rate rise with richness. The text says 406 trials of this manipulative experiment, plus seven cricket-control trials "which elicited no response." Outcomes are heterospecific mobbing: individuals, species, call rate, latency, and frequency range.

Exemplars, from the methods. 29 sub-treatments, two construction methods, and three exemplars for each of those, "with each exemplar made from a different set of recordings. Each set contained eight clean recordings per species recorded from different clusters of islands". One of the three was chosen at random at each site, and all seven sites heard every sub-treatment under both methods. Calls within an exemplar were "arranged together in a randomized order". Each exemplar lasts 5 min, 40 s of playback and 20 s of silence repeated five times, and calls were counted in the silent periods. Whether the same recordings serve several sub-treatments or both methods is not stated.

What it does not answer. H04 is open on whether the response needs a combined percept or two independent requirements. The [agenda](RESEARCH_AGENDA.md) asks for a graded factor "such as several distances between the speakers or several delays between the calls". Richness varies neither, nor call order, so S18 cannot separate those two readings. It is listed as background on mixtures of calls. A plan about call order, gap length or source separation should not start here.

The 30 s sound and 30 s silence, repeated seven times, is a different experiment. The methods place a Collared Owlet model and one of four playback files, "chosen randomly (of the three models and four playback sound files)", on one speaker at 90 dB at 1 m, and score approach within 30 m during that period. Those files are owl calls built from xeno-canto recordings. The graded richness exemplars were built from mobbing calls of eight prey species, and the methods say the recordings made during the owl trials supplied enough of them.

Where. The figure caption places the manipulative experiment on the largest island of the fragmentation gradient (7 sites) at Thousand Island Lake. The methods say the same experiment was conducted at seven sites on the largest island. The two other gradients (latitude, 10 nature reserves; fragmentation, 59 transects on 41 islands) are predation presentations, not the graded factor.

Data. The article points at `10.6084/m9.figshare.31989753` and `10.6084/m9.figshare.31989756`. The Figshare API for those ids returned version 1, both published 2026-10-12:

- `10.6084/m9.figshare.31989753.v1`, dataset, 11,338,659 bytes. Files: `species diversity on public information data - latitudinal gradient, 10.12.2026.zip` (11,115,243 bytes); `species diversity on public information data - fragmentation gradient, 4.13.26.xlsx` (79,618 bytes); `species diversity on information flow data, 4.13.26.xlsx` (143,798 bytes).
- `10.6084/m9.figshare.31989756.v1`, the code record. Not run. Not read.

The Figshare author field is the string "Data and code", with ORCID `0000-0003-3259-3843`. It is not a personal name. Licence on both records, as returned: `{"value": null, "name": null, "url": null}`. Reuse terms are not stated. Same pattern as S06. Do not copy a file into Git. The article is CC BY 4.0. That is the article, not the Figshare files.

The information-flow workbook is the likely per-trial table. It was not opened, so a stimulus-set key is not established. Seven sites could be held out whole if the sheet has a site column. To verify.

Overlap. Eben Goodale is also a creator on the WABAD Zenodo record below. No shared recording is stated. Not S06 or S14.

Verify first, and only if a plan needs graded richness. Open only `species diversity on information flow data, 4.13.26.xlsx`, by the [key-check procedure](#checking-a-key-without-reading-outcomes). Check one row per trial, columns for richness and construction method, an exemplar id, and the recording set behind each exemplar. An exemplar id alone is not enough: two exemplars built from the same recordings must be held out together. Group linked exemplars and count the independent groups. If the sheet has no exemplar id, or the links cannot be reconstructed, the 406 trials cannot be split by stimulus set. The mobbing measures are outcomes and stay unread.

Sensitive. The methods state an island area and a minimum spacing. No point coordinate was copied.

## H06

No non-Dryad repeated-gap onset table found. S09 remains the listed source.

Both Kumar experiments have repeated gaps. The owl elicitation runs 30 s of sound and 30 s of silence seven times, and scores approach and mobbing during the playback period. The graded playback of S18 runs 40 s of sound and 20 s of silence five times, and scores calls in the silent periods. Its latency is "the silence interval at which the participants first called", a number from one to six, because time in seconds "was difficult to detect". Reject for H06: no onset time within a gap is given. The other noise deposits that were opened are in the rejected list. They publish song-rate or song-structure tables, or scripts for continuous natural noise, not a vocalization onset inside a repeated gap.

## H03

No candidate found that separates an object's movement from its location. The papers opened for this question move a model at the nest, or play alarm calls, and do not cross movement with location. They are in the rejected list. S04 and S05 remain the listed playback counts, and they tie the motion to one location.

## What to open first

### Checking a key without reading outcomes

S17 and S18 are per-trial tables, so outcomes probably sit beside the key. Not scoring them is not enough. Outcomes that anyone, human or agent, has seen are exposed, and a later split of those rows stays exploratory. Follow the reading order of the [A04 plan](../experiments/h04_set_key/PLAN.md):

1. List the sheet names and the header row of each sheet. Print no data row.
2. Sort the columns into design, covariate and outcome from their names and the article, before any value is read. Treat an unclear column as an outcome.
3. Load only the design and key columns, by name. Do not display, count by treatment or summarize an outcome column.
4. Record which columns were read.

### Order

Done since this search: [A07](../experiments/h05_ghats_coverage/README.md) opened S15 on 2026-12-29 and counted both projects as thin, with 0 supporting sites in each. Do not plan a behavioral test of H05 on S15. Item 1 is kept as written before that count.

1. S15 `annotation.csv` only. Not the audio, not `recording_location.txt`, not `description.pdf`. Count site ids, measure box durations, and judge whether low and high are call edges. A missing row can be silence, a missed call or an excluded call. Name any sites to be held back first, since a later test on inspected sites is exploratory. Do not score a response. This is the one H05 check worth doing before any new plan.
2. S17 `41598_2023_43508_MOESM1_ESM.xlsx` only, by the procedure above. It is the closest match to call timing in H04. Confirm one row per pair, the treatment code and a source-recording id. Do not start a plan on S17 until that key is checked.

   Done since this search: [A08](../experiments/h04_duet_key/README.md) opened `41598_2023_43508_MOESM1_ESM.xlsx` on 2026-12-30 (design columns only; outcomes unread) and returned **no-go** under its frozen rule. `DatasetS1` has 288 data rows (two per pair, one per sex) across six treatments of 24 pairs, running pair numbers `1..144` in row order, and no variant, source-recording, date or site column. Item 2 is kept as written before that audit.

S16 and S18 are background and have no place in this order. S16 has too few sites for the A02 rule. S18 does not vary order, delay or source separation. If a plan ever needs its workbook, use the same procedure. Its reuse terms are unstated, so do not copy the file into Git.

## Rejected, and why

### H05

Northeastern United States (Sapsucker Woods). Kahl, Stefan; Charif, Russell; Klinck, Holger. Zenodo record 7079380, DOI `10.5281/zenodo.7079380`, concept `10.5281/zenodo.7018483`, version index 1, `is_last` true, parent recid 7018483, `publication_date` 2022-08-24. Licence id `cc-by-4.0`. `access_right` open. 285 hour-long recordings, 50,760 boxes, 81 species, 2017, 30 SWIFT recorders. Protocol: one 1-hour file from one of the 30 units for each hour of one day per week, February–August 2017, excluding files shorter than one hour or with no bird vocalization. "Annotators were allowed to combine multiple consecutive calls of one species into one bounding box label if pauses between calls were shorter than five seconds." Version 2 adds unidentifiable calls as `????`. `annotations.csv` is 3,179,389 bytes. `recording_location.txt` is 78 bytes and the description says it holds longitude and latitude. Not downloaded. Reject: the five-second merge sits on the 0.5–1.5 s scale of the H05 test. More recorders do not offset that. Laurel Symes is named in the acknowledgements and is an S08 author. The place and year differ (Ithaca, 2017). Not shown to be the same recordings. Not S07.

Weldy et al. dawn chorus. Paper DOI `10.3897/BDJ.12.e118315`, Europe PMC `PMC11077265`. Dataset Zenodo record 10895837, DOI `10.5281/zenodo.10895837`, concept `10.5281/zenodo.8047849`, `publication_date` 2024-03-29, version index 6, `is_last` true. Licence id `cc-by-4.0`. `access_right` open. 1,575 five-minute recordings from 525 sites in 2022 on federally managed land in western California, Oregon and Washington. The Zenodo description says 141 recordings (11.75 hours) fully labeled with 39,717 annotations for 118 sound types, plus 215 recordings partially annotated with 1,466 annotations. The paper disagrees and is quoted rather than averaged: the abstract says "141 being fully annotated (n = 32,994 annotations)"; the results say "We fully annotated 11.75 hours of audio with 32,994 labels for 115 sonotypes. An additional 216 files were partially annotated with 5,278 labels" and "20,737 auditing labels". Method, from the paper: "Two trained annotators labelled each 2-second window with labels from the set of potential sound types. Unknown signals were labelled ‘unknown,’ and clips with no biotic signals ... were labelled ‘empty.’ Windows were labelled ‘complete’ and considered fully annotated when every signal was assigned an annotation." The annotation tables use the start and end of the 2-second clip. Exact sites are reduced to township and range. Separate tables exist (`acoustic_annotations.tsv` 2,380,053 bytes, `partial_annotations.tsv` 290,181, `annotation_metadata.tsv` 30,355, and others). None was downloaded. Reject: a 2-second presence tag cannot support a 0.5–1.5 s window or a 200 ms band test. Possible geographic overlap with the Sierra Nevada and Western United States deposits below was not shown.

Sierra Nevada. Clapp, Mary; Kahl, Stefan; Meyer, Erik; McKenna, Megan; Klinck, Holger; Patricelli, Gail. Zenodo record 7525805, DOI `10.5281/zenodo.7525805`, concept `10.5281/zenodo.7525804`, `publication_date` 2023-01-11, version index 0, `is_last` true. Licence id `cc-by-4.0`. 100 recordings of 10 minutes, 10,296 boxes, 21 species, 10 lakes in Sequoia and Kings Canyon, morning hours on 9–12 July 2015. Boxes of calls in time and frequency (hertz). Unidentifiable sounds marked `????`. No "combine" or pause rule was found in the description. `annotations.csv` is 631,187 bytes. `recording_location.txt` is 105 bytes. The description says the lakes are "above 3,000 km in elevation". Quoted as written; the unit is to verify. Reject: the filename is described as a sequential id, a date and a time (`HSN_001_20150708_061805.flac`), and no site field is described in the annotation table, so the lakes cannot be held out from the files described. Ten sites is above the 8-site line and is not the reason. If a site key turns up, the record deserves a coverage audit before S16, although ten sites cannot reach the 12 of an adequate reading.

Western United States. Kahl, Stefan; Wood, Connor M.; Chaon, Philip; Peery, M. Zachariah; Klinck, Holger. Zenodo record 7050014, DOI `10.5281/zenodo.7050014`, concept `10.5281/zenodo.7050013`, `publication_date` 2022-09-05. Licence id `cc-by-4.0`. 33 hour-long files, 20,147 boxes, 56 species, Lassen and Plumas National Forests, May–August 2018. Same five-second merge sentence as Sapsucker Woods. The example filename `SNE_001_20180509_050002.flac` has no site id. `recording_location.txt` is 100 bytes. The description gives an elevational and latitudinal span of the study area. Those spans are not site coordinates and are not copied here. Reject: five-second merge, and 33 files with no site id in the filename example.

Coffee farms. Vega-Hidalgo, Álvaro; Kahl, Stefan; Symes, Laurel B.; Ruiz-Gutiérrez, Viviana; Molina-Mora, Ingrid; Cediel, Fernando; Sandoval, Luis; Klinck, Holger. Zenodo record 7525349, DOI `10.5281/zenodo.7525349`, concept `10.5281/zenodo.7525348`, `publication_date` 2023-01-11. Licence id `cc-by-4.0`. 34 hour-long files, 6,952 boxes, 89 species, Jardín, Colombia and San Ramon, Costa Rica, 2019. Five-second merge. Overlapping selections were allowed. The example filename includes a site id. The description says region coordinates are in `recording_location.txt` (177 bytes) and "Recording location coordinates are not included due to data privacy." Site count is not stated. Reject: the five-second merge. Laurel B. Symes is an author and an S08 author. That is a person, not a demonstrated shared recording.

Kenya. Kahl, Stefan; Reers, Hendrik; Cherutich, Francis; Jacot, Alain; Klinck, Holger. Zenodo record 10943500, DOI `10.5281/zenodo.10943500`, concept `10.5281/zenodo.10943499`, `publication_date` 2024-04-08. Licence id `cc-by-4.0`. 35 recordings, 32 hours, 10,294 labels, 176 species, west and southwest of Lake Baringo, written as "Dezember 2021" to February 2022. "Provided labels mark the center of each bird call." `annotations.csv` columns, as described: filename, start and end time in seconds, eBird code. No frequency column. Files were converted to MP3 and then published as FLAC. `recording_location.txt` is 142 bytes. Reject: no frequency edge, so the two band conditions cannot be defined. BirdCLEF 2023 test data, in part.

Annotated subset of the Australian Acoustic Observatory. Doohan, Brendan; Roe, Paul; denton, tom. Zenodo record 23108062, DOI `10.5281/zenodo.23108062`, concept `10.5281/zenodo.23108061`, `publication_date` 2026-10-02. Licence id `cc-by-4.0`. 13 hours, 22,828 boxes, 173 species, Eastern Australia, 2019–2024, 10 sites with four sensors each, "selected ... to maximise the geographic spread". Whether the four sensors recorded one chorus at the same time was not checked. Five-minute chunks chosen for overlap. Merge rule: consecutive vocalisations of one species may be one box "if pauses between vocalisations were shorter in duration than the previous vocalisation". One zip, `doohan_a2o.zip`, 973,349,954 bytes, so the annotation table is not a separate file. The description says `recording_location.txt` holds longitude and latitude. Reject: sites were spread so that one community does not repeat, the merge rule can hide a short gap, and the table cannot be fetched without the archive.

WABAD. Pérez-Granados, Cristian, and 101 further creators on the Zenodo record, including Pooja Panwar, Aaron S. Weed, Patrick J. Hart, Amanda K. Navine and Eben Goodale. Paper: Ecology, DOI `10.1002/ecy.70317`, Europe PMC `PMC12881925`. Dataset concept `10.5281/zenodo.14191523`. The paper's data-availability statement points at `10.5281/zenodo.17293588` (record 17293588, `publication_date` 2025-10-08, version index 2, `is_last` false). A later version was fetched: record 20513304, DOI `10.5281/zenodo.20513304`, `publication_date` 2026-06-02, version index 3, `is_last` true. Both list `access_right` open and licence id `cc-by-4.0`. Both descriptions say: "The dataset is published under a Creative Commons Attribution Non Commercial 4.0 International copyright." The paper abstract says: "The dataset is published under a Creative Commons Attribution 4.0 International license". The paper's own licence, in the Europe PMC text, is `http://creativecommons.org/licenses/by-nc-nd/4.0/`. These four statements are quoted, not reconciled. Counts, from the paper and the matching Zenodo description: 5,047 minutes, 91,931 vocalizations, 1,192 species, 72 sites, 29 locations, 13 biomes, with start and end time and upper and lower frequency. `Pooled annotations.csv` is 8,717,789 bytes on both opened versions. `Metadata.csv` is 13,681 bytes on the paper-cited version and 13,680 bytes on the 2026-06-02 version. `README.txt` (972 bytes) was not downloaded. Both versions include files named `MABI.zip` (137,713,901 bytes) and `HAK.zip` (254,370,552 bytes). S08 uses the park code MABI. S12's deposit is from Hawai‘i, and the S12 description names Hakalau. Whether these zips are those recordings was not established. Reject: the overlap with S08 and S12 is unresolved. How the 72 sites are spread over the 29 locations, and whether one species pair repeats at enough of them, was not established. The average of two to three sites per location does not settle it. Do not treat the versions as the same file set.

Walters et al. "Multiscale acoustic temporal niche partitioning of pineland birds across a species richness gradient." Scientific Reports, issued 2026-07-28. DOI `10.1038/s41598-026-62575-3`. Crossref licence URLs are `https://creativecommons.org/licenses/by/4.0` for text-and-data mining from 2026-07-28 and for the version of record from 2026-11-24. The abstract describes five pineland species in Florida at a 1-minute scale and a 3-hour dawn-chorus scale. Reject: those scales are coarser than the H05 window. The data-availability sentence was not read.

BirdSet, BioDCASE 2026 Task 4. Rauch, Lukas; Herde, Marek; McEwen, Ben. Zenodo record 19340660, DOI `10.5281/zenodo.19340660`, concept `10.5281/zenodo.19191602`. `publication_date` 2026-03-31, version index 1, `is_last` true. Licence id `cc-by-4.0`. `BirdSet_BASEAL.zip`, 225,207,567 bytes. Embeddings only (Perch v2, 1,536 dimensions) for subsets named `HSN_BASEAL`, `POW_BASEAL` and `UHH_BASEAL`. The `POW` and `UHH` names match S07 and S12. Treat as overlap, not as a new annotation source. The zip was not downloaded.

AVISNet. "AVISNet: An edge-computing model for acoustic identification of species from the Doñana bird community." DOI `10.1371/journal.pone.0360378`. A search hit. The full text was not read, so a many-site box table was not established. Not accepted.

### H07

Fujibayashi and Abe. "A behavioral analysis system MCFBM enables objective inference of songbirds’ attention during social interactions." Cell Reports Methods, issued 2024-09. DOI `10.1016/j.crmeth.2024.100844`. Europe PMC `PMC11440064`. Crossref version-of-record licence URL: `http://creativecommons.org/licenses/by-nc/4.0/`. Marker-based capture of several freely moving zebra finches, including head direction. Data statement: "Data generated in this study are available from the lead contact without restriction." The code is described as deposited, and the DOI in the key-resources table was not copied because the markup did not include it. On request. No statement that calls are exhaustively labeled or that pose extends before call onset. The request to contact the authors was not followed.

SMART-BARN. Nagy, Máté; Naik, Hemal; Kano, Fumihiro; Carlson, Nora; Koblitz, Jens C.; Wikelski, Martin; Couzin, Iain D. Science Advances, DOI `10.1126/sciadv.adf8068`, Europe PMC `PMC10854427`. The paper describes an arena tracking at 300 Hz and says the data needed to evaluate the conclusions are in the paper and the supplementary materials. Code record: Zenodo `10.5281/zenodo.7890292`, Hemal Naik, `publication_date` 2023-05-03, licence id `apgl-v3`, one zip of 652,948 bytes. That description points at a data record, which was fetched: Zenodo record 7892951, DOI `10.5281/zenodo.7892951`, `publication_date` 2023-05-03, licence id `cc-by-4.0`, `access_right` open, file `SMART_BARN_Dataset.zip` of 6,032,174,477 bytes. The description says the zip holds case studies for reproducing results and sample data to run the code, and it links audio-processing code, "Head eye calibration for pigeon Gaze", and motion-capture code. The archive was not opened. Not shown to be a bird-group call dataset with pose before call onset.

Crow gaze. Itahara and Kano. Journal of Experimental Biology, DOI `10.1242/jeb.246514`, Europe PMC `PMC11007591`. Article licence `https://creativecommons.org/licenses/by/4.0/`. Motion capture of head and gaze in large-billed crows. Processed data are described as being on OSF. The public node `3dmg7` returned HTTP 401. The paper's link includes a `view_only` parameter. That parameter was not used. Not a multi-bird call sequence.

### H04

Zhou et al. Ecology and Evolution, DOI `10.1002/ece3.72338`, Europe PMC `PMC12611347`. Oriental reed warbler alarm calls of graded urgency, not ordered call combinations. S18 shares that limit. The difference is that each playback here is a single syllable type, where most S18 playbacks mix the calls of two to eight species. "The data related to this study have been submitted simultaneously as Supporting Information and are also available from the corresponding author upon reasonable request." The supplement was not opened. The request was not followed.

Engesser et al. "Seeds of language-like generativity in bird call combinations." DOI `10.1098/rspb.2024.0922`. The full text was not read, so a public per-trial table was not established. Not accepted.

### H06

Swainson's thrush. Mathews et al. "Swainson's thrushes vary singing behaviour across ambient noise gradients and rapidly adjust songs in response to experimental traffic noise." Royal Society Open Science, DOI `10.1098/rsos.252553`, Europe PMC `PMC13714393`. Article licence `http://creativecommons.org/licenses/by/4.0/`. Data: Zenodo record 21679111, DOI `10.5281/zenodo.21679111`, concept `10.5281/zenodo.21679110`, `publication_date` 2026-07-29, licence id `cc-by-4.0`. Files: `SWTH_song rate data.xlsx` (13,305 bytes), `SWTH_song structure data.xlsx` (119,269 bytes), and two R scripts. The tables and scripts were not downloaded. The scripts were not run. Reject: song rate and song structure under traffic noise, not an onset inside a repeated gap.

Natural noise. Reed, Veronica; Toth, Cory; Wardle, Ryan; Gomes, Dylan; Barber, Jesse; Francis, Clinton. Zenodo record 4780628, DOI `10.5281/zenodo.4780628`, `publication_date` 2021-10-26, version index 0, `is_last` true. Licence id `mit-license`. `access_right` open. Landscape playback of rivers, surf and cicada noise to lazuli buntings and spotted towhees. Files are three R scripts only (19,464, 4,958 and 12,381 bytes). Not downloaded and not run. Reject: continuous natural noise, and no onset table. A Dryad record with the same title appeared in the same search and was not opened.

### H03

Ha et al. "Unlearned adaptive responses to heterospecific referential alarm calls in two bird species from separate evolutionary lineages." Scientific Reports, issued 2023-11-20. DOI `10.1038/s41598-023-47052-5`, Europe PMC `PMC10662011`. Crossref licence, both `tdm` and `vor`: `https://creativecommons.org/licenses/by/4.0`. Heterospecific referential alarm calls. Models (a snake body, a cat's tail, a jay's head) were moved at the nest. Each pair received one of three predator treatments. Playback of snake-alarm calls used a speaker at the nest box. Movement is not separated from location. Data "are available from the authors ... upon request." The sentence names an address. The address was not copied and the authors were not contacted. The methods print point coordinates. Those were not copied.

Zhou, Radford and Magrath. "To flee or wait and see? Response of incubating white-browed scrubwrens to information about danger." Behavioral Ecology, DOI `10.1093/beheco/arag006`, Europe PMC `PMC13017106`. Incubating females, playback of aerial alarms, mobbing alarms, footstep sounds and rosella calls. Looking and flight, not a moving object crossed with a location. The reference list gives the data DOI `10.17632/xzwp62vny3.1`. That record was not opened. Reject on the design.

## Not established

- Box durations, site counts and frequency-edge definitions for S15 and S16. The descriptions suggest them. The tables were not opened.
- Whether S17 Dataset S1 has a source-recording id, and whether any source duet serves more than one treatment.
- Whether the S18 workbook has one row per trial, an exemplar id and the recording set behind each exemplar. Whether recordings are shared across richness levels and construction methods.
- Whether published data exist for two gaps named in issue #8: simultaneous recordings of one chorus from several points (H05) and playback with unpredictable gap timing (H06). Neither was in the search criteria or the queries listed above, so the "none found" above does not cover them.
- Whether WABAD's `MABI.zip` and `HAK.zip` are the S08 and S12 recordings.
- Which of the four WABAD licence sentences governs the files.
- The Walters data-availability sentence.
- The Engesser and AVISNet data statements. The papers were not read in full.
- File-download behaviour in a browser. Metadata said `open` or returned a public API response. No file was requested.

## Corrections

2026-12-30, after review. The S17 and S18 articles and the Sierra Nevada and Western Ghats record descriptions were read again. No data file was opened.

- **Site bar.** The first version compared site counts with MABI's 24. It now uses the A02 thresholds. S16 moved from second H05 lead to background, and Sierra Nevada is rejected for its missing site key instead of its count.
- **Outcome exposure.** The first version said not to score outcomes while checking S17 and S18. It now says how to leave them unread.
- **S17.** One playback per pair was listed as not established, and the supplementary workbook as not seen. Both are in the full text. S17 now comes before S18.
- **S17 variants (added 2026-12-30).** The Methods give the single-caller-irregular treatment two variants of 12 pairs each (three split treatments in total, not two); the S17 summary above omits that split.
- **S18.** The owl files were called the raw material of the graded exemplars, and the gaps of the graded playback were missed. S18 moved to background.
- **Smaller readings.** What a missing box means in S15, the state of C in H05, the cause of MABI's scarcity, the reason against WABAD, which papers were read in full, and two gaps from issue #8 that were not searched.
