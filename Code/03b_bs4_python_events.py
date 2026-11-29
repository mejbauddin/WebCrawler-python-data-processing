"""
Experiment 4 - Task 3b (fallback parsing exercise)
=====================================================
Requests + Beautiful Soup: parse the Python.org events page.

Target : https://www.python.org/events/python-events/

This is the lab-sanctioned fallback when Douban restricts automated access.
It performs the SAME HTML-parsing workflow (locate a repeating container,
extract fields inside each row, normalise relative URLs, export JSON).

Extracted fields per event
--------------------------
title    : event title (.event-title a)
url      : absolute detail URL (urljoin against response.url)
date     : ISO-ish datetime attribute of the <time> node
location : event location (.event-location)

Author : UDDIN MEJBAH  |  Student ID: 20243120031  |  Software Engineering
"""

import json
from pathlib import Path
from urllib.parse import urljoin

import requests
from bs4 import BeautifulSoup

BASE_DIR = Path(__file__).resolve().parent.parent
OUT_DIR = BASE_DIR / "Outputs"
RAW_DIR = OUT_DIR / "raw"
RAW_DIR.mkdir(parents=True, exist_ok=True)

URL = "https://www.python.org/events/python-events/"
HEADERS = {"User-Agent": "PythonDataAnalysisLab/2026 (Educational Web Crawler Experiment)"}


def main() -> None:
    print("=" * 72)
    print("TASK 3b  Requests + BeautifulSoup  ->  Python.org events")
    print("=" * 72)

    response = requests.get(URL, headers=HEADERS, timeout=(5, 20))
    print("status      :", response.status_code)
    print("final URL   :", response.url)
    print("content-type:", response.headers.get("Content-Type"))
    response.raise_for_status()

    (RAW_DIR / "python_events.html").write_bytes(response.content)

    soup = BeautifulSoup(response.content, "lxml")
    events = []

    for row in soup.select("ul.list-recent-events > li"):
        link = row.select_one(".event-title a")
        time_node = row.select_one("time")
        location = row.select_one(".event-location")
        if not link:
            continue

        events.append(
            {
                "title": link.get_text(" ", strip=True),
                "url": urljoin(response.url, link.get("href", "")),
                "date": time_node.get("datetime", "") if time_node else "",
                "location": location.get_text(" ", strip=True) if location else "",
            }
        )

    print("records found:", len(events))

    if not events:
        raise RuntimeError("No events found - check response content / markup.")

    for event in events:
        print(event)

    out_path = OUT_DIR / "python_events.json"
    out_path.write_text(
        json.dumps(events, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    print("Saved JSON ->", out_path)


if __name__ == "__main__":
    main()
