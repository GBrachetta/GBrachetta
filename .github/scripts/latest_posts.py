"""Write the three newest blog posts into README.md, between the BLOG markers."""

import re
import sys
import urllib.request
import xml.etree.ElementTree as ET
from email.utils import parsedate_to_datetime
from pathlib import Path

FEED = "https://blog.gbrachetta.com/rss.xml"
COUNT = 3
MARKERS = re.compile(r"(<!-- BLOG:START -->\n).*?(<!-- BLOG:END -->)", re.DOTALL)


def latest_posts():
    request = urllib.request.Request(FEED, headers={"User-Agent": "profile-readme"})
    with urllib.request.urlopen(request, timeout=30) as response:
        items = ET.fromstring(response.read()).findall("./channel/item")
    posts = []
    for item in items:
        title = re.sub(r"([\\\[\]*_`<>])", r"\\\1", " ".join(item.findtext("title").split()))
        posts.append((parsedate_to_datetime(item.findtext("pubDate")), title, item.findtext("link").strip()))
    posts.sort(reverse=True)
    return [f"- [{title}]({link})" for _, title, link in posts[:COUNT]]


if __name__ == "__main__":
    readme = Path(__file__).resolve().parents[2] / "README.md"
    text = readme.read_text(encoding="utf-8")
    lines = latest_posts()
    if not lines or not MARKERS.search(text):
        sys.exit("No posts or no BLOG markers found; README.md left as it is.")
    block = "\n" + "\n".join(lines) + "\n\n"
    readme.write_text(MARKERS.sub(lambda m: m[1] + block + m[2], text), encoding="utf-8")
