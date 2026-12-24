"""Render the study ledger as a self-contained, accessible SVG for GitHub."""

import argparse
from html import escape
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
COLORS = {"proposed": "#b2cbcd", "synthetic": "#ffc482", "exploratory": "#97e3c2",
          "replicated": "#afe179", "inconclusive": "#e6ceff", "failed": "#ffac96"}


def render(studies):
    title = ", ".join(f"{e['id']} {e['name']} {e['stage']}" for e in studies)
    tiles = []
    for j, entry in enumerate(studies):
        color = COLORS[entry["stage"]]
        tiles.append(f"""<g transform="translate({34 + j * 148} 233)">
 <path d="M0 0h137" stroke="{color}" stroke-width="4"/>
 <text y="25" fill="{color}" font-family="monospace" font-size="15">{escape(entry['id'])}</text>
 <text y="53" font-size="19" font-weight="bold">{escape(entry['name'])}</text>
 <text y="78" fill="{color}" font-size="16">{escape(entry['stage'])}</text>
</g>""")
    return f"""<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="1094" height="344" viewBox="0 0 1094 344" role="img">
<title>Birds2Human research status. {escape(title)}</title>
<rect width="1094" height="344" fill="#103b36" rx="18"/>
<g fill="#f3f5e6" font-family="Arial, Helvetica, sans-serif">
<text x="35" y="46" font-family="monospace" font-size="16" letter-spacing="3" fill="#97e3c2">OPEN BIOACOUSTICS  /  FIELD NOTES</text>
<text x="30" y="133" font-family="Georgia, serif" font-size="91" letter-spacing="-4">Birds<tspan fill="#ffc482">2</tspan>Human</text>
<text x="35" y="181" font-size="24">What happens after a bird calls?</text>
<g fill="none" stroke="#528279" opacity=".65">
 <circle cx="839" cy="111" r="96"/><circle cx="839" cy="111" r="75"/>
 <path stroke-dasharray="3 7" d="M556 108H1065M839 8V217"/>
</g>
<defs><g id="finch">
 <path fill="#8bb4ac" d="M0 141 61 85 77 103Z"/>
 <path fill="#ecdfc3" d="M51 94Q84 7 125 67Q138 127 89 128Q66 126 51 94"/>
 <path fill="#acc0b6" d="M41 101Q72 11 109 33Q124 38 124 55L120 80Q93 78 63 110Z"/>
 <path fill="#101f24" d="M108 53 114 54 117 79 113 75Z"/>
 <path fill="#faf7e9" d="M114 53 122 54 120 79 116 71Z"/>
 <path fill="#fc8754" d="M123 49 146 59 122 65Z"/>
 <circle cx="108" cy="47" r="5" fill="#122826"/><circle cx="109" cy="46" r="1.4"/>
 <path fill="#54827d" d="M91 85Q71 57 42 95L21 123Q67 117 91 85"/>
 <path d="M38 113 73 91M42 104 66 89" stroke="#baddcf" stroke-width="2"/>
 <path fill="none" d="M87 124l-5 12h14m8-11 2 11h11" stroke="#ffb778" stroke-width="3"/>
</g></defs>
<path d="M609 180q110-15 209-3t234-9" fill="none" stroke="#91b09a" stroke-width="4"/>
<g transform="translate(633 25) scale(1.11)"><use xlink:href="#finch"/><circle cx="95" cy="65" r="12" fill="#da743e"/><path d="M90 80q17 10 32 1" stroke="#15272b" stroke-width="5" fill="none"/></g>
<use xlink:href="#finch" transform="translate(1043 36) scale(-1 1)"/>
<path d="M814 80q10 10 0 23m10-30q16 17 0 37m11-44q21 24 0 51" fill="none" stroke="#ffb778" stroke-width="4" stroke-linecap="round"/>
<path d="M881 109q-11 11 0 25m-11-31q-15 18 0 37" fill="none" stroke="#97e3c2" stroke-width="4" stroke-linecap="round"/>
{chr(10).join(tiles)}
</g>
</svg>
"""


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    path = ROOT / "assets/research.svg"
    svg = render(json.loads((ROOT / "assets/progress.json").read_text(encoding="utf-8")))
    if parser.parse_args().check:
        if path.read_text(encoding="utf-8") != svg:
            parser.error("Stale cover. Run python3 scripts/cover.py")
    else:
        path.write_text(svg, encoding="utf-8")
