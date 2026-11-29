"""
Experiment 4 - Task 3a (primary parsing exercise)
=================================================
Requests + Beautiful Soup: parse the first page of Douban Movie Top 250.

Target : https://movie.douban.com/top250?start=0

Extracted fields per movie
--------------------------
title      : primary Chinese title (first .title span)
title_full : every title / alias shown in the anchor
url        : detail-page link
rating     : average rating (.rating_num)
votes      : number of raters as an integer (e.g. 3369055)
votes_text : original votes label (e.g. "3369055人评价")
quote      : short review (.quote span)
year       : release year parsed from the info line (bonus field)

Markup note (observed 2026-11-29)
---------------------------------
The classic hand-out selector ``.star span:last-child`` assumes a
``<div class="star">`` wrapper. The live page currently renders a flattened
rating block::

    <div>
      <span class="rating5-t"></span>
      <span class="rating_num" property="v:average">9.7</span>
      <span property="v:best" content="10.0"></span>
      <span>3369055人评价</span>
    </div>

The parser therefore tries the legacy selector first and falls back to the
current flattened block, so it works across both mark-up variants.

Ethics / robustness
-------------------
* A clear educational User-Agent and a short timeout are used.
* If Douban returns a login / anti-bot page, the script records the observed
  status and final URL, saves the HTML evidence, and stops WITHOUT trying to
  bypass access control. The companion script ``03b_bs4_python_events.py``
  performs the same parsing exercise on the openly accessible Python.org
  events page, exactly as the lab hand-out permits.

Author : UDDIN MEJBAH  |  Student ID: 20243120031  |  Software Engineering
"""

import json
import re
from pathlib import Path

import requests
from bs4 import BeautifulSoup

BASE_DIR = Path(__file__).resolve().parent.parent
OUT_DIR = BASE_DIR / "Outputs"
RAW_DIR = OUT_DIR / "raw"
RAW_DIR.mkdir(parents=True, exist_ok=True)

URL = "https://movie.douban.com/top250?start=0"
HEADERS = {"User-Agent": "PythonDataAnalysisLab/2026 (Educational Web Crawler Experiment)"}


def extract_votes(card):
    """Return (votes_int, votes_text) supporting classic and current markup."""
    # 1) Classic markup: <div class="star"> ... <span>3369055人评价</span>
    legacy = card.select_one(".star span:last-child")
    candidates = []
    if legacy:
        candidates.append(legacy.get_text(strip=True))

    # 2) Current flattened markup: last <span> inside the rating container.
    rating = card.select_one(".rating_num")
    if rating is not None:
        container = rating.parent
        for span in container.find_all("span"):
            text = span.get_text(strip=True)
            if "评价" in text:
                candidates.append(text)

    votes_text = candidates[-1] if candidates else ""
    match = re.search(r"([\d,]+)", votes_text)
    votes_int = int(match.group(1).replace(",", "")) if match else None
    return votes_int, votes_text


def extract_year(card):
    info = card.select_one(".bd p")
    if not info:
        return ""
    match = re.search(r"(19|20)\d{2}", info.get_text(" ", strip=True))
    return match.group(0) if match else ""


def main() -> None:
    print("=" * 72)
    print("TASK 3a  Requests + BeautifulSoup  ->  Douban Top 250 (page 1)")
    print("=" * 72)

    response = requests.get(URL, headers=HEADERS, timeout=(5, 20))
    print("status      :", response.status_code)
    print("final URL   :", response.url)
    print("content-type:", response.headers.get("Content-Type"))
    response.raise_for_status()

    # Douban declares utf-8; apparent_encoding is a safe fallback.
    response.encoding = response.apparent_encoding or "utf-8"

    # Preserve raw evidence regardless of parsing outcome.
    (RAW_DIR / "douban_top250_page1.html").write_text(
        response.text, encoding="utf-8", errors="replace"
    )

    soup = BeautifulSoup(response.text, "lxml")
    movies = []

    for card in soup.select(".item"):
        title_link = card.select_one(".hd a")
        rating = card.select_one(".rating_num")
        quote = card.select_one(".quote span")

        votes_int, votes_text = extract_votes(card)

        primary_title = ""
        if title_link:
            first_title = title_link.select_one(".title")
            primary_title = first_title.get_text(strip=True) if first_title else ""

        movies.append(
            {
                "title": primary_title,
                "title_full": title_link.get_text(" ", strip=True) if title_link else "",
                "url": title_link.get("href", "") if title_link else "",
                "rating": rating.get_text(strip=True) if rating else "",
                "votes": votes_int,
                "votes_text": votes_text,
                "quote": quote.get_text(strip=True) if quote else "",
                "year": extract_year(card),
            }
        )

    print("records found:", len(movies))

    if not movies:
        # Likely a login / verification page. Do NOT attempt bypass.
        print("WARNING: no .item cards found. The site may require login or")
        print("         may have changed its markup. Raw HTML saved for review.")
        print("         Use 03b_bs4_python_events.py for the fallback exercise.")
        raise RuntimeError("No movie list found - check login requirement / DOM.")

    for movie in movies[:3]:
        print(movie)

    out_path = OUT_DIR / "top250.json"
    out_path.write_text(
        json.dumps(movies, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    print("Saved JSON ->", out_path)


if __name__ == "__main__":
    main()
