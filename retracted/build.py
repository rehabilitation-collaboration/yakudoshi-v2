"""Write notice-of-retraction.md from notice-template.md, then notice-of-retraction.pdf, and REASONS.md from
reasons-template.md, with values from ../v2/results/results.json and summary.json.
In a template, {{key.path|format}} is a value of results.json, or of summary.json when the path starts with "summary."
(formats in FORMATS); a missing key stops the build.
Usage (from the repository root): python -I retracted/build.py
"""
import json
import re
from pathlib import Path

import markdown
from weasyprint import HTML

HERE = Path(__file__).resolve().parent
RESULTS = HERE.parent / "v2" / "results"
HOLE = re.compile(r"\{\{([A-Za-z0-9_.]+)\|([a-z0-9]+)\}\}")
FORMATS = {"f0": lambda v: f"{v:.0f}", "f3": lambda v: f"{v:.3f}"}
CSS = """
@page { size: A4; margin: 2.5cm; }
body { font-family: "Times New Roman", Times, serif; font-size: 11pt; line-height: 1.55; color: #000; }
h1 { font-size: 15pt; text-align: center; margin-bottom: 0.5em; }
h2 { font-size: 13pt; margin-top: 1.2em; }
p { text-align: justify; margin-bottom: 0.8em; overflow-wrap: anywhere; }
"""


def lookup(data, path):
    v = data
    for part in path.split("."):
        if not isinstance(v, dict) or part not in v:
            raise KeyError(f"no {path} in results.json or summary.json")
        v = v[part]
    return v


def main():
    data = json.loads((RESULTS / "results.json").read_text())
    data["summary"] = json.loads((RESULTS / "summary.json").read_text())

    def fill(name):
        return HOLE.sub(lambda m: FORMATS[m.group(2)](lookup(data, m.group(1))),
                        (HERE / name).read_text(encoding="utf-8"))

    (HERE / "REASONS.md").write_text(fill("reasons-template.md"), encoding="utf-8")
    text = fill("notice-template.md")
    (HERE / "notice-of-retraction.md").write_text(text, encoding="utf-8")
    html = f"<html><head><meta charset='utf-8'><style>{CSS}</style></head><body>{markdown.markdown(text)}</body></html>"
    HTML(string=html).write_pdf(HERE / "notice-of-retraction.pdf")


if __name__ == "__main__":
    main()
