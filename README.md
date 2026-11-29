# Web Crawler Progressive Practice — Assignment 4

**Student:** UDDIN MEJBAH · **Student ID:** 20243120031 · **Major:** Software Engineering
**Course:** Python Data Processing & Analysis
**Report date:** 29 November 2026

A complete, executed and reproducible web-crawling laboratory — from a single
`urllib.request` GET to a production-style **Scrapy** spider with an Item
Pipeline. Every output in this package was produced by running the included
code against live public websites on 29 November 2026.

---

## 1. What is inside

```
Submission_UDDIN_MEJBAH_20243120031/
├── README.md                         # this file
├── Report/
│   ├── Assignment4_WebCrawler_Report.html   # main colourful report (open in browser)
│   ├── Assignment4_WebCrawler_Report.docx   # Word companion report (all images embedded)
│   └── assets/                       # 21 figures: screenshots, logs, charts, diagrams
├── Code/
│   ├── 01_urllib_yunnan_weather.py   # Task 1 — urllib GET
│   ├── 02_requests_download_python_logo.py  # Task 2 — binary image download
│   ├── 03_bs4_douban_top250.py       # Task 3a — Douban Top 250 (25 records)
│   ├── 03b_bs4_python_events.py      # Task 3b — Python.org events fallback (6 records)
│   ├── generate_figures.py           # regenerates Report/assets figures
│   ├── build_report_docx.py          # regenerates the DOCX report
│   ├── requirements.txt
│   ├── run_all.ps1                   # one-command reproduction
│   └── WeatherSpider/                # Task 4 — complete Scrapy project
│       ├── scrapy.cfg
│       ├── weather.txt              # required pipeline output (7 days)
│       ├── weather.jsonl            # optional JSON Lines output
│       └── WeatherSpider/
│           ├── items.py
│           ├── pipelines.py
│           ├── settings.py
│           ├── middlewares.py
│           └── spiders/everyCity.py
└── Outputs/
    ├── top250.json                   # 25 Douban movies
    ├── python_events.json             # 6 Python events
    ├── weather.txt / weather.jsonl   # Scrapy pipeline outputs (copies)
    ├── pics/python-logo.png          # downloaded image (580×164)
    ├── raw/                          # raw fetched HTML evidence
    └── logs/                         # console logs for every run + environment.txt
```

## 2. Quick start

```powershell
# from the submission root
python -m pip install -r Code/requirements.txt
$env:PYTHONIOENCODING = "utf-8"

python Code/01_urllib_yunnan_weather.py
python Code/02_requests_download_python_logo.py
python Code/03_bs4_douban_top250.py
python Code/03b_bs4_python_events.py

cd Code/WeatherSpider
python -m scrapy crawl everyCity
cd ../..
```

Or run everything (including figure/DOCX regeneration) with:

```powershell
powershell -ExecutionPolicy Bypass -File Code/run_all.ps1
```

No API keys are required. Network access to the five public targets is needed.

## 3. Verified results

| Task | Tool | Target | Result |
|---|---|---|---|
| 1 | `urllib.request` | weather.com.cn/yunnan | HTTP 200 · 90,328 bytes |
| 2 | `requests` | python.org logo PNG | Valid PNG · 580×164 · 15,770 B |
| 3a | `requests` + BeautifulSoup | movie.douban.com/top250 | 25 movies → `top250.json` |
| 3b | `requests` + BeautifulSoup | python.org/events | 6 events → `python_events.json` |
| 4 | Scrapy 2.20 | Kunming 7-day forecast | 7 items · `finish_reason=finished` |

## 4. Reading the report

- **HTML:** open `Report/Assignment4_WebCrawler_Report.html` in any modern
  browser. It has a sticky table of contents, KPI cards, code copy buttons,
  click-to-enlarge figures and print styles.
- **DOCX:** open `Report/Assignment4_WebCrawler_Report.docx` in Microsoft Word.
  It contains a dynamic table of contents (right-click → Update Field if
  prompted), all 21 figures and the data tables.

## 5. Responsible crawling

All requests are read-only GETs to public, unauthenticated pages. The Scrapy
spider obeys `robots.txt` (`ROBOTSTXT_OBEY=True`), uses one concurrent request
with a 1-second delay, and identifies itself with an educational User-Agent.
No login, CAPTCHA or anti-bot bypass is attempted; the Douban script stops and
saves evidence if an access-control page is returned, and the lab-sanctioned
Python.org fallback is used instead.

## 6. Submission checklist

- [x] Task 1 code + real run + raw HTML + log
- [x] Task 2 code + downloaded `python-logo.png` + log
- [x] Task 3 code + `top250.json` (25 records) + fallback `python_events.json`
- [x] Task 4 Scrapy project + `weather.txt` + optional `weather.jsonl` + log
- [x] HTML report + DOCX report with many real images, diagrams and tables
- [x] Environment record, honest problem log, ethics/robots discussion, references
