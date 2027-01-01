# Data access and credit

Credit the original researchers alongside the Birds2Human run you cite. The project license covers our own contributions. Each source retains its own terms. Public access alone does not establish permission to redistribute a file.

## Inputs used in runs

| ID | Original work and input | Use and limits |
| --- | --- | --- |
| S01 | Gomez-Guzman, Vallentin & Benichov (2026), [paper](https://doi.org/10.1371/journal.pcbi.1014024), [workbook](https://github.com/vallentinlab/SocialContext_calls_HVC/blob/302813b411c1b21c70683baf10226caf873730c0/Manucript_Data.xlsx) | B01 reads `Fig1_d,e,f`. Verified workbook. Data redistribution license unconfirmed. Download from the authors. |
| S03 | Yu et al. (2020), [paper](https://doi.org/10.1126/sciadv.abe0440), [TrialData.csv](https://github.com/theunissenlab/zebra-finch-memory/blob/68a52c100898ca7f932064d59a1c3b75a0fcc023/TrialData.csv) | B02 reads all 129,153 trials. The authors' repository lists MIT. External audio is separate and unused. |
| S04 | Suzuki (2018), [Japanese tits, Fig. 3](https://pmc.ncbi.nlm.nih.gov/articles/PMC5816198/) | B03 transcribes seven approach counts and sample sizes from the article. |
| S05 | Suzuki (2020), [coal tits, Fig. 2](https://doi.org/10.1016/j.cub.2020.04.062), [Mendeley Data v2](https://data.mendeley.com/datasets/ym2p8x7hr5/2) | B03 uses the seven published counts and denominators. A06 read the separate dataset, marked CC BY 4.0: 56 trials with keys for stimulus, stick and year. |
| S06 | Suzuki & Matsumoto (2022), [paper](https://doi.org/10.1038/s41467-022-33360-3), [Figshare v1](https://doi.org/10.6084/m9.figshare.18007046.v1) | A04 reads the design columns of `merge_binary.txt` and `merge_proportion.txt` and the text of two R scripts, and no outcome. B04 reads the outcomes `2m` and `wing` of both tables. Reuse terms are unstated: the licence fields of the Figshare API are null. The article is CC BY 4.0. Only names, sizes, checksums, column names, counts and scores over all 16 sets are in Git. Download from Figshare. |
| S08 | Panwar, Cummings, Martinson, Lutz, ter Hofstede, Weed, Ayres & Symes, [paper](https://doi.org/10.1038/s41597-026-08226-8), [Zenodo v2](https://zenodo.org/records/20038954) | A02 reads the DatasetMABI annotation tables and the MABI rows of two metadata tables. CC BY 4.0. Only counts are in Git. A missing box is not silence, and box edges include padding. See the limits below. |
| S10 | Basha, Wang, Chen, Cheng, Yapura, Zai, Salzmann & Hahnloser, [V33DA](https://huggingface.co/datasets/songbirdini/v33da), [V33DA++](https://huggingface.co/datasets/songbirdini/v33da_pp), [preprint](https://arxiv.org/abs/2610.38109), [sample and code](https://github.com/marisbasha/v33da) | A05 reads timing, labels and pose validity of juvExpBP01 and juvExpBP05, and the containers of 67 sample clips. CC BY 4.0. juvExpBP02 is sealed and unread. Only counts are in Git. Published frame indices are floor(47 × seconds) and are not camera frames. |
| S15 | Ramesh, Kahl, Joshi, Srivathsa, Anand, Arvind, CP, Sawant, V & Klinck (2025), [Western Ghats soundscapes, Zenodo 16881041](https://doi.org/10.5281/zenodo.16881041) | A07 reads `annotation.csv` and `species.csv` only, audited separately for Anamalai (44 sites, 755 kept recordings) and Palani (1 site, 283 kept recordings). CC BY 4.0. Only counts are in Git. Faint, ambiguous and overlapping calls were excluded, so a missing box is not silence. See the limits below. |
| S17 | Ręk & Magrath (2023), [Scientific Reports](https://doi.org/10.1038/s41598-023-43508-w), Dataset S1 (`41598_2023_43508_MOESM1_ESM.xlsx`) | A08 reads the design columns (`treatment`, `pair`, `sex`) of `DatasetS1` only, and no outcome value (`duet/pair`, `song/individual` checked for empty cells only). The article page states CC BY 4.0 for the article and material included in it unless a credit line says otherwise; the workbook has no separate licence line. Only the filename, byte size, SHA-256, column names and design counts are in Git. Download from the article page. |

### Pinned downloads

`python3 scripts/reproduce.py --download` requests only the original S01 and S03 files from GitHub. It refuses to overwrite a different local file. For offline use, place both unmodified files in one directory and pass `--data-dir PATH`. The first filename is spelled as upstream.

| File | SHA-256 |
| --- | --- |
| `Manucript_Data.xlsx` | `9e727f72c6542047ca7254c8af812f5acab9e7d588b7028e9dc62e86ac30ccbd` |
| `TrialData.csv` | `622f62a4ef60dacc0d41c4a3a7cfa3af756280529fb8b246a41725efdb44fb92` |

### S08 files for A02

No script downloads S08. Fetch these three files from [Zenodo record 20038954](https://zenodo.org/records/20038954), version 2 of concept 18041380, into one directory outside Git. Then run `python3 scripts/reproduce.py --s08-dir PATH`. The run stops if a checksum differs.

| File | SHA-256 |
| --- | --- |
| `DatasetMABI_Annotations.zip` | `0ee28c734691f3db8fac01e7affcd6f316822d03e6afb62a5477ff7e2391dcc7` |
| `recording_metadata.csv` | `805b890cf43956e0cbbc83e02c8c51c718b4fc314c49157d8bc8ee3f89a46c37` |
| `species_metadata.csv` | `0c2f5e5d2943da387bea343d15c300f822851b771e8a221a5619089da13de999` |

Limits and open checks for S08:

- ACAD is sealed for confirmation. HBEF and KAWW are reserved. `DatasetSIMR` mixes all four parks, so an archive name is not a park guard. Filter on the dataset, park and site fields. Do not open `DatasetACAD_*` or `DatasetSIMR_*` in development work.
- `recording_metadata.csv` and `species_metadata.csv` cover every park. A02 keeps DatasetMABI rows and the `N_DatasetMABI` column and discards the rest without counting or storing it.
- `site_metadata.csv` holds coordinates and was not downloaded.
- Sites, checked 2027-01-01 and still open. The record description and the paper both print 104 sites and per-park counts that sum to 100 (ACAD 31, HBEF 24, KAWW 20, MABI 25). Both print 24 sites for DatasetMABI, and A02 finds 24 site labels. No printed sentence says where a 25th MABI site appears or which four sites the per-park counts leave out. Closing this needs `site_metadata.csv` or the DatasetSIMR rows of `recording_metadata.csv`, which are out of bounds for development. Quotes and locations are in the [count check](experiments/h05_mabi_coverage/README.md#count-discrepancies-traced-2027-01-01-post-a02).
- BCCH, checked 2027-01-01 and still open. The DatasetMABI tables hold 2,539 BCCH boxes and `species_metadata.csv` lists 2,535. The other 81 labels match when every row is counted and `Species` is trimmed and uppercased. Table 2 of the paper prints 95,205 MABI annotations after round 3, which is the row count of the tables; the `N_DatasetMABI` column sums to 95,201. No row rule inside DatasetMABI gives 2,535 for BCCH and leaves the other labels matching: view, channel, duplicates, label trimming, invalid bounds, the recording A02 excludes and the `Background` column were tried. So the four boxes are missing from the metadata column, not extra in the tables. Why is not established; it needs the authors' code or the authors.
- Species, checked 2027-01-01. In DatasetMABI the 82 labels are 77 birds, four mammal codes and one unknown code, in both the tables and `species_metadata.csv`. That settles 82 against 77. For the whole collection `ReadMe.txt` and the paper print 88 bird species and the record description prints 96. Neither text says what the other eight are. Closing this needs the rows and columns of `species_metadata.csv` for other datasets, which are out of bounds for development.

### S15 files for A07

No script downloads S15. Fetch only these two files from [Zenodo record 16881041](https://doi.org/10.5281/zenodo.16881041), version index 0 of concept `10.5281/zenodo.16881040`, into an empty directory outside Git. Then run `python3 scripts/reproduce.py --s15-dir PATH`. The script checks both MD5s and refuses to run if any other file is present in the directory.

| File | Bytes | MD5 | SHA-256 |
| --- | ---: | --- | --- |
| `annotation.csv` | 1,900,854 | `182546495037a4d4fe4c88323a15c32b` | `32b69e28270bad267ac35af6f11e2cb41c464677e5277b7f8790b5d517e1845b` |
| `species.csv` | 5,499 | `36ee4fc9fea4c32dc11be987d7b6c030` | `88384c9a4bda39a10e1d73ac526c865e684946c00e9c47c1cde0a459fd4ea5db` |

Limits and open checks for S15:

- `recording_location.txt` (UTM coordinates), `description.pdf`, `soundscape_data.zip` and `unlabeled_soundscape_data.zip` (4,800 unlabeled recordings) were not downloaded or opened.
- The Zenodo description states frequencies in kilohertz, whereas `annotation.csv` headers (`Low Freq (Hz)`, `High Freq (Hz)`) and values are in hertz.
- A07 excluded 77 of 1,115 recordings (4,792 rows: 761 with `end <= start` and 3 with `high <= low`) as malformed before project assignment and collapsed 22 exact duplicate boxes, leaving 1,038 recordings and 25,510 boxes.
- Site tokens in kept filenames are bare three-digit numbers (`002`–`045` in Anamalai, `001` in Palani), matching the example filename rather than the prose gloss (`S01`). Palani shows 1 site token (`001`) across 7 days despite 11 ARUs in the description.
- Faint, ambiguous and overlapping calls were excluded by the S15 protocol, so a missing box is not silence. Recordings shorter than 240 s cannot be detected without audio. Both projects returned **thin** under the frozen A07 stop rule.

### S17 file for A08

No script downloads S17. Fetch `41598_2023_43508_MOESM1_ESM.xlsx` from the link on the [Scientific Reports article page](https://doi.org/10.1038/s41598-023-43508-w) (`static-content.springer.com`), without sign-in, into an empty directory outside Git. Then run `python3 scripts/reproduce.py --s17-file PATH`. The script checks byte size and SHA-256 against `experiments/h04_duet_key/columns.json` and stops if either differs. Keep the original file name: the report records it, so a renamed copy does not match `reference.json`.

| File | Bytes | SHA-256 |
| --- | ---: | --- |
| `41598_2023_43508_MOESM1_ESM.xlsx` | 16,919 | `5fa2b0d6edf00bcf722523b9346757669e4f7217c81b283ccb29013865cd07d0` |

Limits and open checks for S17:

- Downloaded on 2026-12-30 at 10:12 UTC without sign-in after the frozen plan (`7319b13`) was pushed at 10:11 UTC. The article page states CC BY 4.0 for the article and material included in it unless a credit line says otherwise; the workbook has no separate licence line. The workbook is not in Git.
- The supplementary PDF (`41598_2023_43508_MOESM2_ESM.pdf`) was not downloaded or opened.
- `DatasetS1` holds 288 data rows (two per pair, one for `female` and one for `male`) across six treatments of 24 pairs each, with running pair numbers `1..144` in row order and no variant, source-recording, starting-sex, starting-note, date, site or territory column. A08 returned **no-go** under the frozen rule. Outcomes (`duet/pair`, `song/individual`) stay unread.

## Candidates for further work

These are leads for specific checks. No full dataset listed below is bundled or treated as a completed independent test. [Dryad reuse terms](https://datadryad.org/help/guides/reuse) describe CC0. File downloads can require sign-in. Review permissions and cite the exact record version before reuse.

The search on 2026-12-28 is written up in [docs/SOURCE_SEARCH_2026-12.md](docs/SOURCE_SEARCH_2026-12.md). S15–S18 are the leads it accepted. No file from those records was read during that search; A07 has since read `annotation.csv` and `species.csv` from S15, and A08 has since read the design columns of `41598_2023_43508_MOESM1_ESM.xlsx` from S17.

| ID | Resource | What to verify first |
| --- | --- | --- |
| S02 | D'Amelio et al., [Dryad](https://datadryad.org/dataset/doi:10.5061/dryad.4g8b7) | H01. Link both trials, female familiarity categories, latency and nonresponses. |
| S06 | Suzuki & Matsumoto, [Figshare](https://doi.org/10.6084/m9.figshare.18007046.v1) | H04. [A04](experiments/h04_set_key/) found the key: `caller_ID` names 16 sets of four flocks. [B04](experiments/h04_transfer/) scored each set as withheld. Every outcome has now been read, so no set can serve a later test as unseen. Sets share test days. No reuse terms are stated, so do not redistribute. |
| S07 | [Powdermill, Dryad](https://datadryad.org/dataset/doi:10.5061/dryad.d2547d81z) | H05. Annotation tables span four recording days. Reconstruct segment boundaries. The record description gives 385 minutes in five-minute segments and no site count. |
| S08 | Panwar et al., [code](https://github.com/ppanwar11/annotated-data-paper-code) and the MABI audio in the record above | H05. The code repository and the audio are unread. The stop rule frozen for A02 excludes planning a behavioral test of H05 on S08, so reading them toward such a test needs a new reviewed plan and the maintainer's approval. |
| S09 | Staniewicz et al., [Dryad](https://datadryad.org/dataset/doi:10.5061/dryad.rn8pk0pqs) | H06. Verify clocks, exposure and observation periods in `dataset.csv`. |
| S10 | [V33DA](https://huggingface.co/datasets/songbirdini/v33da), [V33DA++](https://huggingface.co/datasets/songbirdini/v33da_pp), [sample and code](https://github.com/marisbasha/v33da) | H07. [A05](experiments/h07_sync/) found the stop criteria of H07 not verified on this release. Padded and overlap rows repeat calls, so count calls by file, bird and boundaries. Padded pose arrays are at most 4 frames longer than the call. juvExpBP02 is sealed. |
| S11 | Rüttimann et al., [BirdPark](https://zenodo.org/records/13144875) and [paper](https://doi.org/10.7717/peerj.20203) | H07. Unopened. The record lists `gpl-2.0-or-later` and 16 seven-minute files with video. One juvExpBP01 file is an S10 source file, so the two stay one alias group. Manual segments cover the first minute of each juvExpBP01 file. |
| S12 | [Hawai‘i soundscapes](https://zenodo.org/records/7078499) | H05 extension. Some annotations can combine calls less than 0.5 s apart. Four sites by the record description, under the 8 supporting sites of the A02 rule. Faint and unidentifiable calls were left unboxed. |
| S13 | [Southwestern Amazon soundscapes](https://zenodo.org/records/7079124) | H05 extension. A five-second grouping rule complicates comparison with S08 and S12. Seven annotated sites by the record description, under the 8 supporting sites of the A02 rule. |
| S14 | Suzuki et al., [Mendeley Data](https://data.mendeley.com/datasets/r7v96zf5pp/1) | H04 background. Check the stimuli shared across order treatments. CC BY 4.0. |
| S15 | Ramesh et al., [Western Ghats soundscapes](https://doi.org/10.5281/zenodo.16881041) | H05. [A07](experiments/h05_ghats_coverage/) read `annotation.csv` and `species.csv`: frequencies are in Hz (not kHz as described), boxes are short (median 0.5 s Anamalai, 0.8 s Palani), 77 of 1,115 recordings were malformed (761 rows `end <= start`, 3 `high <= low`), Anamalai has 44 sites (`002`–`045`) and Palani has 1 (`001`). Both projects returned **thin** (0 supporting sites), so the frozen stop rule excludes planning a behavioral test of H05 on either project. Audio (`soundscape_data.zip`, `unlabeled_soundscape_data.zip`), `description.pdf` and `recording_location.txt` stay unread. Zenodo licence id `cc-by-4.0`. |
| S16 | Cañas et al., [El Silencio](https://doi.org/10.5281/zenodo.17064353) | H05 background. Seven sites, under the 8 supporting sites of the A02 rule, so it cannot carry a test alone. The record says "~15k" boxes. Whether the frequency columns are call edges is not established. Zenodo licence id `cc-by-4.0`. |
| S17 | Ręk and Magrath, [Scientific Reports](https://doi.org/10.1038/s41598-023-43508-w) | H04. [A08](experiments/h04_duet_key/) read the design columns (`treatment`, `pair`, `sex`) of `41598_2023_43508_MOESM1_ESM.xlsx` (`DatasetS1`, 288 data rows, two per pair) and returned **no-go** under the frozen rule; outcomes (`duet/pair`, `song/individual`) stay unread. Post hoc on design columns: 144 pair numbers, 24 per treatment, running `1..144` in row order (that they are distinct pairs rests on the Methods), and no variant, source-recording, starting-sex, starting-note, date, site or territory column. No held-out test is planned under A08; S17 has only one delay length (59 ms) from one speaker. The supplementary PDF was not downloaded. The article page states CC BY 4.0 for the article and material included in it unless a credit line says otherwise; the file has no separate licence line. |
| S18 | Kumar et al., [Figshare v1](https://doi.org/10.6084/m9.figshare.31989753.v1), [paper](https://doi.org/10.1371/journal.pbio.3003805) | H04 background. Graded species richness, not call order, delay or source separation. The information-flow workbook was not opened. If a plan needs it, check the exemplar id and shared recordings, and [leave outcomes unread](docs/SOURCE_SEARCH_2026-12.md#checking-a-key-without-reading-outcomes). Figshare reuse terms are unstated. |

## Use log

2026-12-25 · B01 used S01, B02 used S03, B03 used the numerical results of S04 and S05. A01 used no animal data. Other records informed hypotheses only.

2026-12-25 · A02 used S08 version 2 (Zenodo 20038954, Panwar, Cummings, Martinson, Lutz, ter Hofstede, Weed, Ayres & Symes): the 477 DatasetMABI annotation tables and the MABI rows of `recording_metadata.csv` and `species_metadata.csv`, for opportunity counts at 24 sites. No B response was scored. No ACAD, HBEF or KAWW annotation was opened, and no audio or coordinates were downloaded.

2026-12-25 · [docs/RESEARCH_AGENDA.md](docs/RESEARCH_AGENDA.md) used S03 (Yu et al., `TrialData.csv` at the pinned revision) for a recount of the design, not for a run. Columns read: `Subject`, `Stimulus Call Type`, `Test Context`, `Stimulus Vocalizer` and `Stimulus Class`, over the 84,495 trials of the initial ladders. No response or outcome column was read. Result: 20 listeners, 16 song voices and 12 distance-call voices, each voice rewarded for ten listeners and nonrewarded for ten. Six callers have both call types. For all 20 listeners four of them switch class between call types and two keep it. The recount was repeated for this entry with the same counts. It has no row in the recording register because it is not a logged run. B02 had already inspected every listener and voice.

2026-12-25 · A04 used S06 version 1 (Figshare record 18007046, Toshitaka Suzuki and Yui Matsumoto, published 2022-09-04, the only version listed) to look for a sound-set key. Files, with bytes and SHA-256: `merge_binary.txt`, 2,058, `102565780d1d48ed9c7e2060f7c0c9bc118e05312c312b0009002cb953896979`; `merge_proportion.txt`, 2,058, `bafc9d74b5e636e86b1eb4c3e8c56eb52ca6d5e53eae4850a9df7aeeb10235c2`; `merge_binary.R`, 1,382, `ca570e68a9c4e4bc7a91598fbfa0b7700f3d0bbaf504d9e29a11509af68fdebe`; `merge_proportion.R`, 1,566, `24447591963ad717dec76273b584c389a331148593a13ba240764b4b12c7799a`. Each matched the MD5 that Figshare lists. Columns read: `date`, `caller_ID`, `trt`, `shrike` and `call_source`. `2m`, `wing` and `flock_size` were checked for empty cells only. The R scripts were read as text and not run. Reuse terms as found: the API gives `"license": {"value": null, "name": null, "url": null}` and the description says nothing on reuse, so the terms are unstated and no file is redistributed. Supplementary Table 3 of the article, read from Europe PMC, lists the source birds per set.

2026-12-27 · B04 used S06 version 1 (Figshare record 18007046, Toshitaka Suzuki and Yui Matsumoto), the files `merge_binary.txt` and `merge_proportion.txt` as pinned by A04, to score each of the 16 call sets as withheld. Columns read: `caller_ID`, `trt`, `date`, `call_source`, `2m` and `wing`. `flock_size` and `shrike` enter no model. The article's Supplementary Fig. 1 was used to check the totals per treatment. The R scripts were not run. No file, no row and no outcome of a named set is in Git.

2026-12-27 · A05 used S10 (Maris Basha, Yuhang Wang, Xiaoran Chen, Longbiao Cheng, Luca Yapura, Anja T. Zai, Mathieu Salzmann and Richard Hahnloser; CC BY 4.0) to audit clocks, pose and call coverage for H07. Pinned: `songbirdini/v33da` at revision `d8c4d256864474d1d58810c25ac9c9c4b01d8db2`, `songbirdini/v33da_pp` at `bfbd233f0e83a1dbb7159f0b830f2e3bda16c3d7`, and the 100-event sample of `marisbasha/v33da` at commit `119b59088cba9b4b873a081152d7bb8bacb21f65` (`v33da_sample.parquet`, 856,145 bytes, SHA-256 `03a76b19abae68dc4d17b7c1da73ea067ce908ca2681aa5c5b9dc750caab08f3`). Columns read from 66 shards over HTTP: `id`, `experiment`, `date`, `video_stem`, `bird_name`, `bird_color`, `vocalizer_idx`, `n_frames`, `keypoints_3d`, `audio_path`, `video_path`, the four `event_*` columns, `context_pad_sec` and the `overlap_*` columns. `keypoints_3d` was reduced to validity per frame and slot. Audio, accelerometer, 2D keypoints and radio columns were not read. Rows of juvExpBP02 were dropped as each table was read. From the sample, WAV headers and MP4 containers of 67 events. The shards are pinned by revision; their SHA-256 was not recomputed. The preprint, both cards, the metadata files and the code listing were read for how frames, pose and events were made. For S11 only the Zenodo record and its file names were read.

2026-12-28 · B02, same run, read S03 again (Yu et al., `TrialData.csv` at commit `68a52c100898ca7f932064d59a1c3b75a0fcc023`, SHA-256 as pinned above) to reconstruct which two females were left out of the published song and distance-call analyses, which the paper text, its supplement and the repository do not say, and to rerun the rendition contrast with that pair. Columns read: `Subject`, `Subject Sex`, `Time`, `Condition`, `Interrupt`, `Stimulus File`, `Stimulus Vocalizer`, `Stimulus Call Type`, `Stimulus Class`, `Test Context`. The paper text is Europe PMC PMC7673746. The authors' `README.md`, `code/load_data.py`, `code/stats.py`, `code/plotting.py` and both notebooks at that commit were read as text and not run. The supplementary PDF was read from the Europe PMC `supplementaryFiles` archive for PMC7673746 (`supp_6_46_eabe0440__1.pdf`, 1,652,088 bytes, SHA-256 `fdaee101239d3db32bf2551b4eab02702e9be693575e92b247c6005e1731aeab`). The archive download broke off after this file, whose CRC matches. PMC's own file links returned a browser check. No new listeners. The 20 listeners and the vocalizer sets are already registered for B02, so this entry adds no register rows. The result stays exploratory.

2026-12-28 · Count check of B03 reread the published aggregates already listed for that run. S04 (Toshitaka N. Suzuki, 2018, PMC5816198): the seven approach fractions in the results text, and the Fig. 3 statement of 12 trials per treatment. S05 (Toshitaka N. Suzuki, 2020, [10.1016/j.cub.2020.04.062](https://doi.org/10.1016/j.cub.2020.04.062)): the trial counts printed on Fig. 2, the approach counts read from the bar heights, and Supplement Table S1 (n = 56 for snake versus general calls on the trunk versus the ground). A06 read Mendeley Data version 2 of S05 ([10.17632/ym2p8x7hr5.2](https://doi.org/10.17632/ym2p8x7hr5.2), CC BY 4.0): `Supplementary Data.zip` (4,247 bytes, SHA-256 `c3c808df693c3d208401550ce6449a2c72518d8663a0c67cdcdd1c5020e79ea2`), downloaded by hand. From it, the fractions printed in `eavesdropping_data_analysis.R` and all eight columns of `coal_tit.txt` (56 trials). No code from the zip was run and no file from it is in Git. The S05 results and methods text was not read. No individual, site or flock was identified, and no count in Git was changed.

2026-12-28 · A literature and repository search for published datasets that could carry H03–H07, recorded as S15–S18. Services queried: Europe PMC, OpenAlex, Crossref, DataCite, Zenodo, Figshare, and the DOI handle API. No dataset file, audio, video or archive was downloaded or read. The queries, the rejected records and the checks still to do are in [docs/SOURCE_SEARCH_2026-12.md](docs/SOURCE_SEARCH_2026-12.md). No row was added to the recording register.

2026-12-29 · A07 used S15 (Zenodo record 16881041, concept 16881040, version index 0, published 2025-08-15, CC BY 4.0; Vijay Ramesh, Stefan Kahl, Viral Joshi, Meghana Srivathsa, Akshay Anand, Chiti Arvind, Harikrishnan CP, Suyash Sawant, Robin V V and Holger Klinck, 2025) to count H05 opportunities separately in Anamalai and Palani. Files read, with bytes, MD5 and SHA-256: `annotation.csv`, 1,900,854 bytes, MD5 `182546495037a4d4fe4c88323a15c32b`, SHA-256 `32b69e28270bad267ac35af6f11e2cb41c464677e5277b7f8790b5d517e1845b`; `species.csv`, 5,499 bytes, MD5 `36ee4fc9fea4c32dc11be987d7b6c030`, SHA-256 `88384c9a4bda39a10e1d73ac526c865e684946c00e9c47c1cde0a459fd4ea5db`. Both files were downloaded without sign-in after the frozen plan (`4d16bdd`) was pushed and read only via the frozen `experiments/h05_ghats_coverage/coverage.py` script. Columns read from `annotation.csv`: `Filename`, `Start Time (s)`, `End Time (s)`, `Low Freq (Hz)`, `High Freq (Hz)` and `Species eBird Code`; from `species.csv`: `Species eBird Code`. 77 of 1,115 recordings (4,792 rows) were excluded as malformed and 22 exact duplicates collapsed, leaving 755 recordings across 44 sites in Anamalai and 283 recordings at 1 site (`001`) in Palani. No B response was scored. `recording_location.txt`, `description.pdf`, `soundscape_data.zip` and `unlabeled_soundscape_data.zip` were not downloaded or opened. Only counts are in Git. After the report the reviewer read `annotation.csv` again with separate code: a recount of rows, recordings, sites, days and candidates, the split of the 77 excluded recordings by project, and one rerun of the frozen script with the 763 malformed rows removed. These are post hoc and scored no B response.

2026-12-30 · A08 used S17 (Paweł Ręk and Robert D. Magrath, 2023, *Scientific Reports*, [10.1038/s41598-023-43508-w](https://doi.org/10.1038/s41598-023-43508-w), PMC10543378) to check whether Dataset S1 holds a recoverable unit key. File read, with bytes and SHA-256: `41598_2023_43508_MOESM1_ESM.xlsx`, 16,919 bytes, SHA-256 `5fa2b0d6edf00bcf722523b9346757669e4f7217c81b283ccb29013865cd07d0`, downloaded on 2026-12-30 at 10:12 UTC from `static-content.springer.com` without sign-in after the frozen plan (`7319b13`) was pushed at 10:11 UTC. The article page states CC BY 4.0 for the article and material included in it unless a credit line says otherwise; the workbook has no separate licence line and is not in Git. After pass 1 (`headers`), `columns.json` was committed in `dbc5f68` by 10:13 UTC. Columns read from `DatasetS1` (288 data rows): `treatment`, `pair` and `sex` (design columns only). `duet/pair` and `song/individual` were checked for cell type and empty cells only (144 and 0 empty). The reader parses their cells in memory and discards the values; none was kept, printed or summarized. Verdict under the frozen rule: **no-go**. After the verdict, `experiments/h04_duet_key/post_hoc.py` read the same three design columns via the frozen reader (`inventory._read_design_rows`) to summarize the two-rows-per-pair layout, and the reviewer recounted those three columns with a spreadsheet library asked for them only. `41598_2023_43508_MOESM2_ESM.pdf` was not downloaded or opened. Only metadata and design counts are in Git.

2027-01-01 · Count check of S08 version 2 (Zenodo 20038954, Panwar, Cummings, Martinson, Lutz, ter Hofstede, Weed, Ayres & Symes; paper [10.1038/s41597-026-08226-8](https://doi.org/10.1038/s41597-026-08226-8), PMC13889731) for issue #21, not a new run. Documents read: the Zenodo record description, `ReadMe.txt`, `data_dictionary.csv` and the data descriptor article. Data read: the pinned `DatasetMABI_Annotations.zip` (477 tables, 95,205 rows) and DatasetMABI-filtered copies of `recording_metadata.csv` (477 rows) and `species_metadata.csv` (82 positive `N_DatasetMABI` rows, `N_DatasetACAD` and `N_DatasetSIMR` dropped), using [experiments/h05_mabi_coverage/label_counts.py](experiments/h05_mabi_coverage/label_counts.py) to recount sites, species labels and BCCH boxes under candidate rules. No ACAD, HBEF, KAWW or DatasetSIMR row, no `site_metadata.csv`, no audio and no B response was read. No register row was added: this is not a logged run, and A02 already lists the 24 MABI sites as `development`. The counting script was drafted by an agent (agy, Gemini) in a sandbox and rerun in review on the original files.

Add date, study IDs, versions, original researchers and exact use here with each new analysis. List the units each run read in the [recording register](tools/recording-register.md).

## Project lineage

The public contribution model, journal and agent workflow were inspired by [Denis Shiryaev and the whales2human contributors](https://github.com/DenisSergeevitch/whales2human). Birds2Human's questions, analyses and software were developed separately. No affiliation or endorsement is implied.

## Website audio

The player uses two independent examples of Bengalese finch song from Kristen R. Secora,
Jennifer R. Peterson, Catherine M. Urbano, Boah Chung, Kazuo Okanoya and Brenton G. Cooper
(2012), [PLOS ONE 7, e34135](https://doi.org/10.1371/journal.pone.0034135).
The [Figshare record](https://api.figshare.com/v2/articles/127179) lists both files under
[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).

| Player | Original | Duration |
| --- | --- | --- |
| Song 01 | [Audio S1](https://doi.org/10.1371/journal.pone.0034135.s001) | 4.96 s |
| Song 02 | [Audio S3](https://doi.org/10.1371/journal.pone.0034135.s003) | 7.96 s |

The [site builder](website/songs.py) verifies the original WAV files and copies them
unchanged to the deployment artifact. Birds2Human creates the spectrograms and synchronized
highlighting. The two examples are separate recordings for illustration only. They are
not an observed exchange or inputs to any of the studies above.
