"""Check links and downloadable files before publishing the static site."""

from html.parser import HTMLParser
from pathlib import Path
import re
import sys


ROOT = Path(__file__).resolve().parents[1]


class Links(HTMLParser):
    def __init__(self):
        super().__init__()
        self.values = []

    def handle_starttag(self, tag, attrs):
        if tag == "a":
            self.values.extend(value for key, value in attrs if key == "href")


missing = []
for page in ROOT.rglob("*"):
    if page.suffix not in {".md", ".html"}:
        continue
    body = page.read_text(encoding="utf-8")
    if page.name == "CONTRIBUTING.md":
        continue  # Instructions contain example links to files not yet created.
    html_links = Links()
    html_links.feed(body)
    links = html_links.values + re.findall(r"\]\(([^)]+)\)", body)
    for link in links:
        link = link.split(" ':", 1)[0].split(" \"", 1)[0]
        if link.startswith(("https://", "http://", "mailto:", "#")):
            if link.startswith("#/"):
                path = ROOT / link[2:]
            else:
                continue
        elif link.startswith(("/", "files/")):
            path = ROOT / (link.lstrip("/") or "README.md")
        else:
            path = page.parent / link
        if not path.resolve().is_file():
            missing.append(f"{page.relative_to(ROOT)} -> {link}")

if missing:
    print("Missing targets:\n" + "\n".join(missing))
    sys.exit(1)

print(f"Checked site links; {len(list(ROOT.rglob('*.md')))} Markdown pages, no missing targets.")
