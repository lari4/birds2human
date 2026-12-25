# Data access and credit

Credit the original researchers alongside the Birds2Human run you cite. The project license covers our own contributions. Each source retains its own terms. Public access alone does not establish permission to redistribute a file.

## Inputs used in the baseline runs

| ID | Original work and input | Use and limits |
| --- | --- | --- |
| S01 | Gomez-Guzman, Vallentin & Benichov (2026), [paper](https://doi.org/10.1371/journal.pcbi.1014024), [workbook](https://github.com/vallentinlab/SocialContext_calls_HVC/blob/302813b411c1b21c70683baf10226caf873730c0/Manucript_Data.xlsx) | B01 reads `Fig1_d,e,f`. Verified workbook. Data redistribution license unconfirmed. Download from the authors. |
| S03 | Yu et al. (2020), [paper](https://doi.org/10.1126/sciadv.abe0440), [TrialData.csv](https://github.com/theunissenlab/zebra-finch-memory/blob/68a52c100898ca7f932064d59a1c3b75a0fcc023/TrialData.csv) | B02 reads all 129,153 trials. The authors' repository lists MIT. External audio is separate and unused. |
| S04 | Suzuki (2018), [Japanese tits, Fig. 3](https://pmc.ncbi.nlm.nih.gov/articles/PMC5816198/) | B03 transcribes seven approach counts and sample sizes from the article. |
| S05 | Suzuki (2020), [coal tits, Fig. 2](https://doi.org/10.1016/j.cub.2020.04.062), [Mendeley Data v2](https://data.mendeley.com/datasets/ym2p8x7hr5/2) | B03 uses the seven published counts and denominators. The separate dataset is marked CC BY 4.0. |

### Pinned downloads

`python3 scripts/reproduce.py --download` requests only the original S01 and S03 files from GitHub. It refuses to overwrite a different local file. For offline use, place both unmodified files in one directory and pass `--data-dir PATH`. The first filename is spelled as upstream.

| File | SHA-256 |
| --- | --- |
| `Manucript_Data.xlsx` | `9e727f72c6542047ca7254c8af812f5acab9e7d588b7028e9dc62e86ac30ccbd` |
| `TrialData.csv` | `622f62a4ef60dacc0d41c4a3a7cfa3af756280529fb8b246a41725efdb44fb92` |

## Candidates for further work

These are leads for specific checks. No full dataset listed below is bundled or treated as a completed independent test. [Dryad reuse terms](https://datadryad.org/help/guides/reuse) describe CC0. File downloads can require sign-in. Review permissions and cite the exact record version before reuse.

| ID | Resource | What to verify first |
| --- | --- | --- |
| S02 | D'Amelio et al., [Dryad](https://datadryad.org/dataset/doi:10.5061/dryad.4g8b7) | H01. Link both trials, female familiarity categories, latency and nonresponses. |
| S06 | Suzuki & Matsumoto, [Figshare](https://doi.org/10.6084/m9.figshare.18007046.v1) | H04. Recover 16 sound sets from 64 flocks. Check permissions before redistribution. |
| S07 | [Powdermill, Dryad](https://datadryad.org/dataset/doi:10.5061/dryad.d2547d81z) | H05. Annotation tables span four recording days. Reconstruct segment boundaries. |
| S08 | Panwar et al., [Zenodo v2](https://zenodo.org/records/20038954) and [code](https://github.com/ppanwar11/annotated-data-paper-code) | H05. Check species codes and recording-site counts against metadata. Use MABI only for development. ACAD is reserved. A01 uses synthetic rows only. |
| S09 | Staniewicz et al., [Dryad](https://datadryad.org/dataset/doi:10.5061/dryad.rn8pk0pqs) | H06. Verify clocks, exposure and observation periods in `dataset.csv`. |
| S10 | [V33DA](https://huggingface.co/datasets/songbirdini/v33da), [V33DA++](https://huggingface.co/datasets/songbirdini/v33da_pp), [sample and code](https://github.com/marisbasha/v33da) | H07. Credit dataset creators under CC BY 4.0. Treat padded versions as duplicates of the central event. Check frame indices before interpreting gaze. |
| S11 | Rüttimann et al., [BirdPark](https://zenodo.org/records/13144875) and [paper](https://doi.org/10.7717/peerj.20203) | H07. Check continuous coverage, reuse terms and overlap with S10. |
| S12 | [Hawai‘i soundscapes](https://zenodo.org/records/7078499) | H05 extension. Some annotations can combine calls less than 0.5 s apart. |
| S13 | [Southwestern Amazon soundscapes](https://zenodo.org/records/7079124) | H05 extension. A five-second grouping rule complicates comparison with S08 and S12. |
| S14 | Suzuki et al., [Mendeley Data](https://data.mendeley.com/datasets/r7v96zf5pp/1) | H04 background. Check the stimuli shared across order treatments. CC BY 4.0. |

## Use log

2026-12-25 · B01 used S01, B02 used S03, B03 used the numerical results of S04 and S05. A01 used no animal data. Other records informed hypotheses only. Add date, study IDs, versions, original researchers and exact use here with each new analysis.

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
