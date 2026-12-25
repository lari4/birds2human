"""Build the static Birds2Human site with only the Python standard library."""

import argparse
from base64 import b64encode
from html import escape
import json
from pathlib import Path
import shutil
from string import Template
from tempfile import TemporaryDirectory

from website import songs

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
OUTPUT = ROOT / "outputs" / "pages"
REPO = "https://github.com/lari4/birds2human"
FOCUS = "Who left room for the next singer?"
# Each summary introduces a comparison. The protocol and log remain authoritative.
SUMMARIES = {
    "H01": "Can reply speed distinguish a mate from another familiar female? A recording that prompts fast replies from many males could make a voice appear special.",
    "H02": "Compare zebra finches that heard five different examples of a voice with those that heard four and a repeat. Does the difference survive accounting for training order?",
    "H03": "A coal tit hears an alarm and sees a stick move. Can we predict whether it will approach? The stick’s background may matter as much as the direction of motion.",
    "H04": "Do unfamiliar recordings still elicit the same changes in approach when the calls change order? Keep every use of a recording together when testing the prediction.",
    "H05": "When A stops singing, does B start less often if C keeps singing in B’s frequency band?",
    "H06": "After repeated bursts of interference, do songs start closer to the beginning of each quiet interval? Compare the change with equivalent times in quiet controls.",
    "H07": "Before a zebra finch calls, does mutual head orientation help predict which bird calls next? The next caller may be different from the intended listener.",
}
STAGES = {
    "exploratory": ("Exploratory analysis", "We’ve examined published observations. This question still needs an independent test."),
    "synthetic": ("Synthetic test", "So far, we’ve tested the method on invented timestamps."),
    "proposed": ("Proposed test", "The protocol describes a prediction and a way to challenge it. This test is still open."),
    "failed": ("Failed prediction", "The prediction missed a declared test with adequate measurement."),
    "inconclusive": ("Inconclusive test", "The test could not distinguish the explanations."),
    "replicated": ("Replicated prediction", "An independent test supported the frozen prediction with controls."),
}
# A stage sentence can claim more than one question's log supports. The override
# lapses when the ledger moves that question to another stage.
STATUS = {
    ("H05", "exploratory"): "We’ve counted matched moments in published annotations and found too few to test "
                            "this there. No response has been scored, and the question stays open for other recordings.",
}
DIAGRAM = """
<figure aria-label="A stops, C continues, and the start of B is unknown">
  <div><b>A</b><i></i><span>stops</span></div>
  <div><b>C</b><i></i><span>continues</span></div>
  <div><b>B</b><i></i><span>starts?</span></div>
  <figcaption class="label">Schematic</figcaption>
</figure>"""


def render(template, **values):
    return Template((HERE / f"{template}.html").read_text(encoding="utf-8")).substitute(values)


def questions():
    studies = json.loads((ROOT / "assets/progress.json").read_text(encoding="utf-8"))
    ids = [row["id"] for row in studies]
    if len(set(ids)) != len(ids) or set(ids) != SUMMARIES.keys():
        raise ValueError("Check website summaries against assets/progress.json")
    for row in studies:
        code = row["id"]
        path = f"theories/current/{code.lower()}.md"
        title = (ROOT / path).read_text(encoding="utf-8").splitlines()[0]
        if not title.startswith(f"# {code} · "):
            raise ValueError(f"Check the question heading in {path}")
        row["heading"] = FOCUS if code == "H05" else title.split(" · ", 1)[1]
        row["file"] = code.lower() + ".html"
        row["protocol"] = f"{REPO}/blob/main/{path}"
    return studies


def pages(out, lengths):
    studies = questions()

    def write(file, title, description, body):
        html = render("layout", title=escape(title), description=escape(description), repo=REPO, body=body)
        (out / file).write_text(html, encoding="utf-8")

    tracks = "".join(render("track", number=n, index=f"{i:02}", duration=f"{length:.2f}")
                     for i, (n, length) in enumerate(zip(songs.CLIPS, lengths), 1))
    rows = []
    for i, row in enumerate(studies):
        code = row["id"]
        stage, status = STAGES[row["stage"]]
        status = STATUS.get((code, row["stage"]), status)
        after = studies[(i + 1) % len(studies)]
        heading = escape(row["heading"])
        lead, _, end = heading.rpartition(" ")
        if code == "H05":
            lead, end = "Who left room for the", "next singer?"
        detail = render("question", id=code, name=escape(row["name"]),
                        heading=f"{lead} <span>{end}</span>",
                        diagram=DIAGRAM if code == "H05" else "",
                        summary=escape(SUMMARIES[code]), stage=stage, status=status,
                        protocol=row["protocol"], next_href=after["file"],
                        next_name=escape(after["name"]))
        write(row["file"], f"{code} · {row['name']} — Birds2Human", SUMMARIES[code], detail)
        rows.append(f"""<li><a href="{row['file']}"><span class="label">{code}</span>
            <span>{heading}</span><small>{row['stage'].capitalize()}</small>
            <span aria-hidden="true">↗</span></a></li>""")
    home = render("home", count=len(studies), focus=FOCUS, rows="\n".join(rows), tracks=tracks)
    write("index.html", "Birds2Human · What happens after a bird calls?",
          "Hear two finches and explore how bird calls may predict a listener’s behavior.", home)


def build(download):
    OUTPUT.parent.mkdir(exist_ok=True)
    # Stage only public files, leaving the last good preview intact on source errors.
    with TemporaryDirectory(dir=OUTPUT.parent) as folder:
        out = Path(folder)
        lengths = songs.prepare(out, download)
        pages(out, lengths)
        (out / "assets").mkdir()
        for asset in ("mark.webp", "finches.webp", "inter-OFL.txt", "player.js"):
            shutil.copyfile(HERE / "assets" / asset, out / "assets" / asset)
        # A local file preview cannot preload a separate font in some browsers.
        font = b64encode((HERE / "assets/inter.woff2").read_bytes()).decode("ascii")
        css = (HERE / "assets/style.css").read_text(encoding="utf-8")
        (out / "assets/style.css").write_text(
            css.replace("url(inter.woff2)", f"url(data:font/woff2;base64,{font})"), encoding="utf-8"
        )
        if OUTPUT.exists():
            shutil.rmtree(OUTPUT)
        out.rename(OUTPUT)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--download", action="store_true", help="Download missing song examples from PLOS")
    try:
        build(parser.parse_args().download)
    except (OSError, ValueError) as error:
        parser.exit(1, f"ERROR  {error}\n")
    print("Built outputs/pages/index.html")
