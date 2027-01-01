# Birds2Human on GitHub Pages

The site is published at <https://lari4.github.io/birds2human/> from the main branch.

Build from the repository root with Python 3.9 or newer. No packages are required.

```sh
python3 -m website.build --download
python3 -m http.server 8000 --bind 127.0.0.1 --directory outputs/pages
```

Open `http://127.0.0.1:8000/` or open `outputs/pages/index.html` directly.
Check seeking in the file opened directly. `http.server` ignores byte-range requests,
so Chrome returns every seek in audio served by it to the start. GitHub Pages serves byte ranges.
The first command downloads two [credited examples](../SOURCES.md#website-audio) into ignored
`data/site/` and checks their SHA-256 digests. A missing or changed file stops the build.
Use `python3 -m website.build` to rebuild from the verified cache offline.
The generated `outputs/pages/` directory is replaced on each build.

The home page and seven study introductions use [the cover ledger](../assets/progress.json)
and question titles in [theories/current](../theories/current/). Edit the short introductions
in `build.py` when the underlying questions change. The H05 headline is editorial.
Full protocols, the experiment log and contribution instructions live in the repository.

Each spectrogram uses the original mono samples and a Hann window of about 23 ms.
Columns are centered on evenly spaced playback times with zero padding at the edges.
Frequency runs from 0 to approximately 10 kHz. Each panel spans its own recording and
maps the top 60 dB relative to its own peak. Compare timing within a panel. Neither
brightness nor the juxtaposition of the panels establishes relative loudness or a reply.

On a pull request, the [Pages workflow](../.github/workflows/pages.yml) only tests and builds.
The deploy job is limited to this repository's main branch. Select **GitHub Actions**
as the Pages source in repository settings before the first deployment.

The two illustrations were made with OpenAI ImageGen. [Inter](https://rsms.me/inter/)
is bundled from Fontsource Variable 5.2.5 under the [SIL Open Font License](assets/inter-OFL.txt).
