# Source search for H05, 2027-01-02

A second search for a published dataset that could carry a test of [H05](../theories/current/h05.md). The [first search](SOURCE_SEARCH_2026-12.md) ran before the [source requirements](H05_SOURCE_REQUIREMENTS.md) existed. This one was aimed at those eight requirements, and first of all at requirement 1: eight or more independent sites in one bird community.

**Result.** No published source passes the requirements by its own description. Three new records are listed as leads, S19–S21 in [SOURCES.md](../SOURCES.md). None is expected to pass. For S20 one small check can rule the source out; none of the checks listed below can clear a source. S19 is thin on volume by its paper, and S21 already fails two requirements by description. S07 is settled: it has four recordings, so it cannot reach eight sites.

## How it was done

Two agents ran the same brief independently on 2027-01-01 and 2027-01-02.

- **Claude** searched and read records through public APIs and open-access article text. It read documentation files of records (`README`, `schema.json`, dataset cards) and no data file.
- **agy (Gemini)** ran 114 web searches and could not open a page. Everything it reported comes from search summaries. Its leads were used as pointers only.

A second reader then fetched the record fields again with separate requests: the Zenodo records for S20 (both versions), S21, its audio deposit, the Zenodo copies of S07, S02 and the Hart et al. record, and the Hugging Face API entry for S19. Identifiers, dates, licence ids, file names and byte sizes matched the Claude report. The sentences quoted below for S07, S19, S20 and S21 were found in the texts that run saved. The rejected records were not fetched a second time, so each line under [Rejected](#rejected) rests on one reading.

No annotation table, audio file, coordinate file or archive was downloaded or opened. One exception in kind: the S19 dataset card and `DarwinCoreStandard.md`, read as documentation, print the coordinates of the nine recorders. They were not copied into this repository. No sign-in, API key or contact with authors. User-Agent `research-client/1.0`. No row was added to the [recording register](../tools/recording-register.md).

"Met by description" means the public text says so and nothing was checked.

## Services and queries

Zenodo records API, `type=dataset`; total hits as returned:

| Query | Hits |
| --- | ---: |
| `bird AND soundscape AND (annotated OR annotations) AND ("bounding box" OR "bounding boxes" OR "strong labels" OR "time-frequency")` | 11 |
| `"microphone array" AND bird AND (localization OR localisation OR localized)` | 1 |
| `"dawn chorus" AND (annotated OR annotations OR labelled OR labeled)` | 5 |
| `(bird OR birdsong) AND ("acoustic niche" OR "temporal partitioning" OR "overlap avoidance" OR "signal overlap")` | 11 |
| `(bird OR avian) AND (soundscape OR "passive acoustic") AND ("strongly labeled" OR "strongly labelled" OR "strongly-labeled" OR "strong annotations" OR "sound event detection")` | 4 |
| `(bird OR birds OR avian) AND ("selection tables" OR "Raven selection" OR "selection table") AND (soundscape OR "point count" OR "acoustic recorder" OR ARU OR AudioMoth)` | 0 |
| `("acoustic localization" OR "acoustic localisation" OR "sound localization" OR "time difference of arrival" OR TDOA) AND (bird OR birds OR songbird)` | 2 |
| `title:(annotated OR annotations OR labelled OR labeled) AND title:(bird OR birds OR avian OR birdsong) AND title:(soundscape OR soundscapes OR recordings OR acoustic OR audio)` | 7 |
| soundscape + annotated + bird + one of 15 country or region names outside Europe and North America | 5 |
| `doi:"<Dryad DOI>"` for S02, S07 and S09 | 1, 1, 0 |

DataCite, datasets only; totals as returned:

| Query | Total |
| --- | ---: |
| bird + (soundscape or "dawn chorus") + annotated, publisher not Zenodo | 17 |
| ("microphone array" or "acoustic localization") + bird | 34 |
| bird + ("acoustic niche", "temporal partitioning", "song overlap", "overlap avoidance", "acoustic partitioning" or "acoustic space") | 45 |
| bird + recorder terms + ("every vocalization", "each song" and variants) | 18 |
| bird + ("bounding boxes", "selection tables", "strong labels" and variants) + monitoring terms, publisher not Zenodo | 12 |
| localization + songbird + array terms | 21 |
| bird + acoustic + annotated, restricted to Mendeley Data, PANGAEA, NERC EIDC, Edmond, DANS, CSIRO, TERN, Cornell eCommons, EDI, KNB, Harvard Dataverse, Borealis, Science Data Bank, Arctic Data Center and Research Data Australia | 4 |
| bird + ("point count", "dawn chorus" or soundscape) + per-event terms ("onset time", "song events" and variants) | 55 |

Also: Europe PMC search (four queries, 41 hits) and full text for `10.1093/beheco/arad075`, `10.1002/ecy.70317`, `10.3897/BDJ.12.e118315` and `10.1371/journal.pone.0360378`; the Dryad metadata API for three datasets; the Hugging Face datasets API (13 name searches); the OSF nodes API (five title searches); the public list `bioacoustic-ai/bioacoustics-datasets` (99 entries); 13 web searches by Claude and 114 by agy, the latter covering each repository and data journal named in the brief, challenge data (BirdCLEF, DCASE, BioDCASE), regions outside Europe and North America, four non-English phrasings and microphone arrays.

Weak spots. Figshare free-text search returned unrelated records and is in effect unsearched. Mendeley Data, PANGAEA, EIDC, Edmond, DANS, CSIRO, TERN, eCommons, EDI and Dataverse were covered only through DataCite and web search. Kaggle, WildTrax, Arbimon and Ecosounds need an account and were not searched. Non-English coverage is thin.

## Leads

### S19. BIRDeep Audio Annotations, Doñana — nine sites, very little audio

Márquez-Rodríguez, Mohedano-Muñoz, Marín-Jiménez, Santamaría-García, Bastianelli, Jordano and Mendoza. Hugging Face dataset [`GrunCrow/BIRDeep_AudioAnnotations`](https://huggingface.co/datasets/GrunCrow/BIRDeep_AudioAnnotations), commit `4168dcc5e6c3ac421c24dc83cf72191e8d26f935`, last modified 2025-11-11, not gated. Paper: arXiv `2503.15576`.

- **Licence.** The card says `license: mit`. `DarwinCoreStandard.md` in the same repository says "not-for-profit use only". Not reconciled.
- **Files.** `dataset.csv` 827,648 bytes; `train_file.csv` 636,047; `validation_file.csv` 93,206; `test_file.csv` 99,206. `RecordersMetadata.txt` (715 bytes) maps recorder codes to locations and was not opened. The dataset card and `DarwinCoreStandard.md` print latitude and longitude for the nine recorders all the same, so anyone who reads the documentation sees them. Do not copy them.
- **Sites.** "nine AudioMoth recorders ... distributed among three of these habitats: two in the marshland, three in the ecotone and four in the scrubland" (arXiv, section 2.1.1). The tables carry a `recorder` code. No habitat has eight recorders.
- **Annotation.** "Each annotation consisted of bounding boxes with the minimum and maximum frequency, as well as the start and end time of each bird vocalization in the spectrogram." Two annotators, in Audacity. Merge, overlap and faint-call rules are not stated. Frequency unit is not stated. Unidentified sounds are kept as a general `Bird` class, and so are identified species with fewer than 10 annotations: `DarwinCoreStandard.md` lists "Class generalizations for minority classes (<10 annotations = Birds)". A `Bird` row is therefore not always an unknown singer.
- **Volume.** One-minute files, one every ten minutes. "From the total of audios, we selected 461 minutes" and "a total of 3749 annotations were created". The card says "Approximately 500 minutes". Files were chosen from "periods of high bird activity".
- **Synthetic rows.** The tables include rows for augmented audio and ESC-50 backgrounds. They must be dropped by path before any count.

Against the requirements: 1 met on the count and not established on "one community"; 5 met by description; 7 not established, because the two licence statements conflict, though access without sign-in and standalone tables are met; 8 met for the CSV tables only, by the card's column list, while the card and `DarwinCoreStandard.md` print the recorder coordinates; 2, 3, 4 and 6 not established.

Expect **thin**. 461 minutes is 7.7 hours over nine sites, and the requirements note puts a typical MABI site at 20.9 hours to reach five pairs. One-minute files also leave little room for the same-file control of the A01 rule. Five WABAD archive names match BIRDeep place names and the authors are WABAD creators, so the recordings may also sit in WABAD; not established.

A check, if a plan wants one: the header and box durations of `test_file.csv`. It tests box timing and the frequency unit only. It cannot clear the source, and the thin volume is already known from the paper.

### S20. CEB, Central European Birds — tight boxes, no site key

Martin, Reers, Abraham, Brauns, Haupt, Heinrich, Kahl, Raabe, Rauch, Schäfermeier, Scholz, Schwinger, Sick, Tomforde, Vali Zadeh and Wirth. [Zenodo 21821133](https://doi.org/10.5281/zenodo.21821133), version 1.1, published 2026-08-06, concept `10.5281/zenodo.20762098`. Licence id `cc-by-4.0` for soundscape audio and all annotations. Version 1 is record 20762099.

- **Files.** `test_soundscape.csv` 2,401,049 bytes (MD5 `f572155ae41714e17b218e95d97b1ce9`); `schema.json` 10,237. Audio is separate: `test_soundscape.tar.gz`, 489,812,822 bytes.
- **Annotation.** Only the `test_soundscape` subset is of interest: "147 audio files, 15,064 annotations, 59 species" and "Every sound event is annotated with a time-frequency bounding box (start/end time, low/high frequency) and a vocalization type." `schema.json` calls these "tight time-frequency bounding boxes", seconds and hertz. One annotator. The larger `train_soundscape` subset has a centre point with a fixed ±2.5 s window and is of no use here.
- **Sites.** Not stated. "Published file paths and coordinates are anonymized", paths have the form `<subset>_project_<NNN>/audio_<NNNNNN>.flac`, and coordinates are "rounded to whole degrees". The schema has no site, recorder or date column. What a "project" is, and how many there are, is not stated.
- **Not stated:** merge rule, faint-call rule, recording length. `schema.json` says that only `train_soundscape` has multi-species rows.

Against the requirements: 7 met by description; 8 met by description through coarsening, since the `lat` and `long` columns of the annotation table are rounded to whole degrees; 4 met on tight edges and the hertz unit, with sample rate and Nyquist limit not stated; 2 not established, because every sound event is said to be annotated but the faint-call rule is not stated, the same gap as for S16; 1, 3, 5 and 6 not established.

The risk is requirement 1. Without a site key no site can be held out, and projects spread over Germany and Greece are not one community.

First check, if a plan wants one: count distinct `project` tokens in the `filepath` column of `test_soundscape.csv`. Fewer than eight ends it. Eight or more clears nothing: what a project is is not stated, and the projects may not form one community.

### S21. Białowieża Forest, Staniewicz et al. 2023 — 84 points, probably a species list

Staniewicz, Sokołowska, Muszyńska and Budka, "Competition for acoustic space in a temperate-forest bird community". Dryad [`10.5061/dryad.73n5tb339`](https://doi.org/10.5061/dryad.73n5tb339), version 4, published 2023-09-11, CC0. The same record is open on Zenodo as record 8335684. Paper: *Behavioral Ecology*, [10.1093/beheco/arad075](https://doi.org/10.1093/beheco/arad075), PMC10636732. The audio is a separate deposit, `10.5061/dryad.zcrjdfnhc` (Zenodo 7662457, `Soundscape_Recordings.zip`, 26,233,909,661 bytes, CC0).

- **Files.** `Bialowieza_final.csv` 5,212,523 bytes (MD5 `c6163fc6f79b3550e5a7cd05bbf8102c`); `pairs-index-values.csv` 167,519; `bird-taxonomy.csv` 12,817; `README.md` 9,780; `songs-dirs.zip` 3,665,713,420, not opened. The README describes `songs-dirs` as 55 species folders of reference song recordings with selection tables, used for the song dissimilarity index. They are not clips from the 84-point soundscapes.
- **Sites.** "We randomly selected 84 recording points in Białowieża Forest District." The table has a `gpsPoint` key, "assigned to each of the 84 points".
- **Annotation.** "In each 1-min sound sample, we identified all singing species." The columns include `startTimeInSeconds`, `endTimeInSeconds`, `lowFreqInHz`, `highFreqInHz`, the 25% and 75% frequencies and a `quality` score. The README calls the file a "bird species list manually identified from each 1-minute sound sample". The paper says: "we did not analyze small-scale temporal partitioning within the 1-min recording samples".
- **Volume.** "6048 one-minute sound samples (36 one-minute samples × 84 recording points × 2 surveys per season)", with "4.7 ± 1.71 species on average" in a sample.
- **Coordinates.** `decimalLatitude` and `decimalLongitude` are columns of the same table. The README says no species in it is of conservation concern.

Against the requirements: 1, 5 and 7 (through the Zenodo copy) met by description; 2 and 8 not met; 3, 4 and 6 not established.

The likely reading is one row per species per sample, a presence list with one example song. Inference from the description, not from the table: 6,048 samples at 4.7 species is about 28,400 rows, and the file's 5.2 MB would then be about 180 bytes a row, which fits its column list. A table with every song would need several times more rows.

No first count is due. Requirements 2 and 8 are not met by description, and the requirements note says to proceed to a count only if no item is ruled out. A new reviewed plan would have to justify one. It would read only `fileName`, `gpsPoint` and `scientificName` and count rows per species per sample; one row each means a presence list.

This is the only record found with many sites of one community and open audio. 100 hours of one-minute samples at 84 points are public under CC0. That matters only if the project decides to annotate audio itself, which this search does not propose.

## Timing only

No source with call-level timing, no frequency columns and eight or more sites of one community was found.

**ArcticBirdSounds.** Christin et al. 2023, *Ecology*, `10.1002/ecy.4047`; data on OSF node `b9trx`, CC BY 4.0, one 1.3 GB archive. "20 h of annotated recordings ... taken from 15 distinct plots within six locations across the Arctic, from Alaska to Greenland" and "12,933 temporal annotations in 49 classes of sounds". Fifteen plots over six far-apart locations cannot give eight sites of one community unless one location holds eight, which the abstract does not say.

## Rejected

One line each. Identifiers are as reported by the Claude run unless marked "(agy)", which means a search summary only.

- **Hart et al. 2021**, "Timing is everything". Dryad `10.5061/dryad.w6m905qkp`, Zenodo 5559171, CC0, one 436,113-byte workbook. "six recording locations in Costa Rica and Hawai‘i (10-15-min recording period)". Below eight sites. The method shifts "the beginning of each vocalization" at random, which is the closest published analogue of the H05 null model.
- **PteroSet**. Zenodo `10.5281/zenodo.18563039`, arXiv `2605.20578`. Ten-second clips every 30 minutes, and "systematically excluding faint or ambiguous vocalizations".
- **Dong and Ovaskainen 2026**, "Order in the dawn chorus". Zenodo `10.5281/zenodo.18715561`, restricted. Machine labels at one-second resolution, 34 locations in three countries.
- **Darby et al. 2026**, Amazon. Dryad `10.5061/dryad.pvmcvdp1q`. Counts of overlapping calls per 15-second file.
- **HawkEars test data**, western Canada. Zenodo `10.5281/zenodo.15083769`. Species codes per minute, or one species per folder.
- **Doñana2425 and AVISNet**. Zenodo `10.5281/zenodo.17732103`, paper `10.1371/journal.pone.0360378`. Twelve sites, but "the list of species detected within its 5-minute duration". This closes the AVISNet item left open by the first search.
- **BiVA, Chernobyl**. NERC EIDC `10.5285/be5639e9-75e9-4aa3-afdd-65ba80352591`. One recorder.
- **Diepstraten et al.**, Cameroon. Dryad `10.5061/dryad.866t1g1rh`. Species lists per one-minute file.
- **Han et al. 2026**, Thousand Island Lake. Dryad `10.5061/dryad.z8w9ghxqs`. Twelve islands, one row per species per one-minute window.
- **Robert et al. 2019** (`10.5061/dryad.3rf15cg`), **García-Navas et al. 2023** (`10.5061/dryad.bg79cnpgb`), **Cheng et al. 2026** (`10.5061/dryad.h9w0vt4zx`), **Sblendorio 2024** (`10.5061/dryad.2jm63xswx`). Derived overlap tables, acoustic indices, chorus onset times or trait means.
- **Kleyn et al. 2020** (`10.5061/dryad.n02v6wwv3`), **Krishnan 2019** (`10.5061/dryad.n500p94`), **Morgan** (`10.5281/zenodo.6456604`). One or two sites.
- **Cole et al. 2022** (`10.5061/dryad.x95x69pkr`). Occupancy inputs inside a 5.9 GB archive.
- **Xeno-canto collections** (`10.5281/zenodo.15420487`, GBIF `10.15468/9u3zaq`). Recordist uploads with no site design, non-commercial licences.
- **Voxaboxen Data** (`10.5281/zenodo.15507508`). Repackages S07 and S12.
- **NIPS4Bplus**, **BirdVox**, **DCASE Task 5**, **BioDCASE Task 3 and Task 6**. Short clips, nocturnal flight calls, one target class per file, or a counting task.
- **BirdCLEF+ 2026**, Pantanal (agy). Five-second presence windows, Kaggle sign-in.
- **Rainforest Connection**, Puerto Rico (agy). Sparse boxes for 24 target species, Kaggle sign-in.
- **Gothenburg urban birds**, `10.5281/zenodo.15490818` (agy). Thirty sites, but BirdNET detections.
- **SILIC**, Yushan (agy). Detector output trained on a small manual set.
- **Fukushima monitoring**, JaLTER `ERDP-2017-05`. More than 50 sites, presence per one-minute segment. From a search summary.
- **Staniewicz et al. 2025**, Sweden. This is S09, a playback study for H06.

## Open items from the first search

**S07, Powdermill: not met on sites.** The record's `README.txt` says: "Four continuous recordings were selected and split into five-minute segments". They were made on four days in 2018 and contribute 36, 14, 1 and 26 annotated segments. The README does not give the number of recorder positions; four recordings mean four at most. The same file says "All vocalizations that were not short "chips" and could be identified were annotated", and defines the frequency columns as "the highest frequency of a sound" and "the lowest frequency of a sound".

**WABAD: not established, and unlikely.** The Zenodo record has 72 archives for "72 recording sites in 29 recording locations (mainly countries)", so a location is mostly a country, with 2.5 sites on average. Which location has how many sites is in `Metadata.csv`, which also holds coordinates and contact addresses and was not opened. 5,047 annotated minutes over 72 sites is about 70 minutes a site. The merge rule was not found in the text that could be read. Two items of the first search were not looked at again: whether `MABI.zip` and `HAK.zip` are the S08 and S12 recordings, and which licence sentence governs.

**Weldy et al.: cannot serve, as the first search found.** "Two trained annotators labelled each 2-second window", and the table's `start` and `end` are the edges of that window. Requirement 3 excludes fixed-window tags. The 141 fully annotated five-minute files were drawn at random over 525 hexagons in three states.

**Microphone arrays: nothing usable.** The only multi-species array record found is one array on one morning with classifier detections (EDI `10.6073/pasta/a0e8761a36bd1dd19663d995e0d2acb2`). The multi-array records are single-species: Suzuki et al. 2018 (`10.5061/dryad.n378d`, three arrays) and, from a search summary, an ovenbird set with 13 arrays (`edi.2049.1`). Hennigar, Ethier and Wilson 2019 (`10.5061/dryad.9gs1t9b`) has arrays at 89 sites but shares only the time of the first vocalization of each species.

## Dryad records that are also on Zenodo

A side finding. Zenodo serves copies of some Dryad records under the Dryad DOI, with `access_right` open and licence id `cc-zero`:

| Source | Dryad DOI | Zenodo record | Files listed |
| --- | --- | --- | --- |
| S02 | `10.5061/dryad.4g8b7` | 4952970 | five tar files, 2,560 to 21,430,784 bytes |
| S07 | `10.5061/dryad.d2547d81z` | 4656848 | `annotation_Files.zip` 434,265 bytes, `README.txt`, two audio archives |
| S21 | `10.5061/dryad.73n5tb339` | 8335684 | see above |
| S09 | `10.5061/dryad.rn8pk0pqs` | none found | |

Only documentation files were requested from these records. Whether a copy matches the current Dryad version was not checked: compare the version, dates and checksums before relying on one. S09, the file H06 waits for, has no copy.

## Not established

- Every table property of S19, S20 and S21. No table was opened.
- Which licence statement governs S19.
- WABAD sites per study area and the annotation rule of each contributor. The paper's metadata supplement could not be read at four addresses (HTTP 403, a browser check, an empty page, access denied). None was worked around.
- ArcticBirdSounds plots per location.
- Whether a paper describes the CEB deployment. None was found.
- Tobias et al. 2014 (`10.1073/pnas.1314337111`) and Walters et al. (`10.1038/s41598-026-62575-3`): no data statement was read.

Claims that appeared only in agy's search summaries and were not confirmed against a record or paper. Do not cite them:

- that S07 used four AudioMoth recorders;
- that WABAD lets calls less than one second apart share a box;
- that PteroSet merges calls less than one second apart;
- that BIRDeep has a five-second merge rule. The summary came from a third-party catalogue and repeats the wording of the Cornell records.

[Source requirements](H05_SOURCE_REQUIREMENTS.md) · [First search](SOURCE_SEARCH_2026-12.md) · [Sources](../SOURCES.md) · [Experiment log](../LOG.md)
