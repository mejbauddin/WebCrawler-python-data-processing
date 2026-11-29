"""
Build the DOCX companion report: Report/Assignment4_WebCrawler_Report.docx

Data-driven: reads Outputs/*.json and Outputs/weather.txt, embeds every PNG
in Report/assets, and applies an academic, colour-accented layout.

Run:  python Code/build_report_docx.py
Author: UDDIN MEJBAH (20243120031)
"""

import json
from pathlib import Path

from docx import Document
from docx.shared import Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_ALIGN_VERTICAL
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

# ---------------------------------------------------------------------------
# Paths
# ---------------------------------------------------------------------------
BASE = Path(__file__).resolve().parent.parent
REPORT = BASE / "Report"
ASSETS = REPORT / "assets"
OUT = BASE / "Outputs"
DOCX_PATH = REPORT / "Assignment4_WebCrawler_Report.docx"

NAVY = RGBColor(0x0E, 0x2A, 0x47)
BLUE = RGBColor(0x24, 0x58, 0xA6)
TEAL = RGBColor(0x0F, 0x76, 0x6E)
GRAY = RGBColor(0x5A, 0x6B, 0x82)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
INK = RGBColor(0x16, 0x26, 0x3B)
HEADER_FILL = "2458A6"
ZEBRA_FILL = "F2F6FC"
CODE_FILL = "0D1B2E"

# ---------------------------------------------------------------------------
# Low-level helpers
# ---------------------------------------------------------------------------

def set_cell_bg(cell, hex_fill):
    tc_pr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), hex_fill)
    tc_pr.append(shd)


def set_repeat_header(row):
    tr_pr = row._tr.get_or_add_trPr()
    th = OxmlElement("w:tblHeader")
    th.set(qn("w:val"), "true")
    tr_pr.append(th)


def set_cant_split(row):
    tr_pr = row._tr.get_or_add_trPr()
    cs = OxmlElement("w:cantSplit")
    tr_pr.append(cs)


def set_cell_text(cell, text, bold=False, color=None, size=9.5, align=None, white=False):
    cell.text = ""
    p = cell.paragraphs[0]
    p.paragraph_format.space_before = Pt(1)
    p.paragraph_format.space_after = Pt(1)
    if align is not None:
        p.alignment = align
    run = p.add_run(str(text))
    run.font.size = Pt(size)
    run.font.bold = bold
    run.font.name = "Calibri"
    run._element.rPr.rFonts.set(qn("w:eastAsia"), "Microsoft YaHei")
    if white:
        run.font.color.rgb = WHITE
    elif color is not None:
        run.font.color.rgb = color
    cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER


def add_table(doc, headers, rows, widths=None, caption=None, aligns=None):
    if caption:
        cap = doc.add_paragraph()
        cap.alignment = WD_ALIGN_PARAGRAPH.LEFT
        r = cap.add_run(caption)
        r.font.size = Pt(10)
        r.font.bold = True
        r.font.color.rgb = NAVY
        r.font.name = "Calibri"
        cap.paragraph_format.space_before = Pt(8)
        cap.paragraph_format.space_after = Pt(3)

    table = doc.add_table(rows=1, cols=len(headers))
    table.style = "Table Grid"
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.autofit = False
    # fixed layout
    tbl = table._tbl
    tbl_pr = tbl.tblPr
    layout = OxmlElement("w:tblLayout")
    layout.set(qn("w:type"), "fixed")
    tbl_pr.append(layout)

    hdr = table.rows[0]
    set_repeat_header(hdr)
    set_cant_split(hdr)
    for i, h in enumerate(headers):
        set_cell_bg(hdr.cells[i], HEADER_FILL)
        al = WD_ALIGN_PARAGRAPH.CENTER
        set_cell_text(hdr.cells[i], h, bold=True, white=True, size=9.5, align=al)

    for ridx, row_data in enumerate(rows):
        row = table.add_row()
        set_cant_split(row)
        for i, val in enumerate(row_data):
            al = WD_ALIGN_PARAGRAPH.LEFT
            if aligns and i < len(aligns):
                al = aligns[i]
            if ridx % 2 == 1:
                set_cell_bg(row.cells[i], ZEBRA_FILL)
            set_cell_text(row.cells[i], val, size=9.3, align=al)

    if widths:
        for i, w in enumerate(widths):
            for row in table.rows:
                row.cells[i].width = Cm(w)
    doc.add_paragraph().paragraph_format.space_after = Pt(2)
    return table


def add_heading(doc, text, level=1):
    h = doc.add_heading(level=level)
    run = h.add_run(text)
    run.font.name = "Calibri"
    run._element.rPr.rFonts.set(qn("w:eastAsia"), "Microsoft YaHei")
    if level == 1:
        run.font.size = Pt(16)
        run.font.color.rgb = NAVY
    elif level == 2:
        run.font.size = Pt(13.5)
        run.font.color.rgb = BLUE
    else:
        run.font.size = Pt(12)
        run.font.color.rgb = TEAL
    h.paragraph_format.space_before = Pt(12 if level == 1 else 8)
    h.paragraph_format.space_after = Pt(5)
    return h


def add_body(doc, text, size=10.5, bold=False, italic=False, color=None,
             align=WD_ALIGN_PARAGRAPH.JUSTIFY, space_after=6):
    p = doc.add_paragraph()
    p.alignment = align
    p.paragraph_format.space_after = Pt(space_after)
    p.paragraph_format.line_spacing = 1.4
    run = p.add_run(text)
    run.font.size = Pt(size)
    run.font.bold = bold
    run.font.italic = italic
    run.font.name = "Calibri"
    run._element.rPr.rFonts.set(qn("w:eastAsia"), "Microsoft YaHei")
    if color is not None:
        run.font.color.rgb = color
    return p


def add_bullet(doc, text, bold_prefix=None):
    p = doc.add_paragraph(style="List Bullet")
    p.paragraph_format.space_after = Pt(3)
    p.paragraph_format.line_spacing = 1.35
    if bold_prefix:
        r1 = p.add_run(bold_prefix)
        r1.font.bold = True
        r1.font.size = Pt(10.3)
        r1.font.name = "Calibri"
        r1._element.rPr.rFonts.set(qn("w:eastAsia"), "Microsoft YaHei")
    r = p.add_run(text)
    r.font.size = Pt(10.3)
    r.font.name = "Calibri"
    r._element.rPr.rFonts.set(qn("w:eastAsia"), "Microsoft YaHei")
    return p


def add_code(doc, code):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(4)
    p.paragraph_format.space_after = Pt(8)
    p.paragraph_format.left_indent = Cm(0.2)
    p_pr = p._p.get_or_add_pPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), CODE_FILL)
    p_pr.append(shd)
    lines = code.strip("\n").split("\n")
    for i, line in enumerate(lines):
        run = p.add_run(line)
        run.font.name = "Consolas"
        run.font.size = Pt(8.6)
        run.font.color.rgb = RGBColor(0xDC, 0xE8, 0xF7)
        if i < len(lines) - 1:
            run.add_break()
    return p


def add_image(doc, filename, caption, width_cm=15.0):
    path = ASSETS / filename
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(6)
    p.paragraph_format.space_after = Pt(2)
    run = p.add_run()
    run.add_picture(str(path), width=Cm(width_cm))
    cap = doc.add_paragraph()
    cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
    cap.paragraph_format.space_after = Pt(10)
    cr = cap.add_run(caption)
    cr.font.size = Pt(9)
    cr.font.italic = True
    cr.font.color.rgb = GRAY
    cr.font.name = "Calibri"
    cr._element.rPr.rFonts.set(qn("w:eastAsia"), "Microsoft YaHei")


def add_toc(doc):
    p = doc.add_paragraph()
    run = p.add_run()
    fld_begin = OxmlElement("w:fldChar")
    fld_begin.set(qn("w:fldCharType"), "begin")
    instr = OxmlElement("w:instrText")
    instr.set(qn("xml:space"), "preserve")
    instr.text = 'TOC \\o "1-2" \\h \\z \\u'
    fld_sep = OxmlElement("w:fldChar")
    fld_sep.set(qn("w:fldCharType"), "separate")
    placeholder = OxmlElement("w:t")
    placeholder.text = "Table of contents will populate in Word (right-click > Update Field)."
    fld_end = OxmlElement("w:fldChar")
    fld_end.set(qn("w:fldCharType"), "end")
    run._r.append(fld_begin)
    run._r.append(instr)
    run._r.append(fld_sep)
    run._r.append(placeholder)
    run._r.append(fld_end)


def add_page_number_footer(section):
    footer = section.footer
    p = footer.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run()
    f1 = OxmlElement("w:fldChar"); f1.set(qn("w:fldCharType"), "begin")
    it = OxmlElement("w:instrText"); it.set(qn("xml:space"), "preserve"); it.text = "PAGE"
    f2 = OxmlElement("w:fldChar"); f2.set(qn("w:fldCharType"), "end")
    run._r.append(f1); run._r.append(it); run._r.append(f2)
    run.font.size = Pt(9)
    run.font.color.rgb = GRAY


# ---------------------------------------------------------------------------
# Load real data
# ---------------------------------------------------------------------------
douban = json.loads((OUT / "top250.json").read_text(encoding="utf-8"))
events = json.loads((OUT / "python_events.json").read_text(encoding="utf-8"))
top10 = sorted(douban, key=lambda m: m.get("votes") or 0, reverse=True)[:10]
weather_rows = []
for line in (OUT / "weather.txt").read_text(encoding="utf-8").splitlines():
    parts = [x.strip() for x in line.split("|")]
    if len(parts) >= 5:
        weather_rows.append(parts)

# ---------------------------------------------------------------------------
# Document setup
# ---------------------------------------------------------------------------
doc = Document()
sec = doc.sections[0]
sec.page_width = Cm(21.0)
sec.page_height = Cm(29.7)
sec.top_margin = Cm(2.4)
sec.bottom_margin = Cm(2.2)
sec.left_margin = Cm(2.5)
sec.right_margin = Cm(2.5)
sec.different_first_page_header_footer = True
add_page_number_footer(sec)

normal = doc.styles["Normal"]
normal.font.name = "Calibri"
normal.font.size = Pt(10.5)
normal._element.rPr.rFonts.set(qn("w:eastAsia"), "Microsoft YaHei")
normal.paragraph_format.line_spacing = 1.4

for hname, size, color in [("Heading 1", 16, NAVY), ("Heading 2", 13.5, BLUE), ("Heading 3", 12, TEAL)]:
    st = doc.styles[hname]
    st.font.name = "Calibri"
    st.font.size = Pt(size)
    st.font.bold = True
    st.font.color.rgb = color
    st._element.rPr.rFonts.set(qn("w:eastAsia"), "Microsoft YaHei")

# ============================ COVER ============================
cover_img = doc.add_paragraph()
cover_img.alignment = WD_ALIGN_PARAGRAPH.CENTER
cover_img.add_run().add_picture(str(ASSETS / "report_hero_banner.png"), width=Cm(16.0))

t = doc.add_paragraph(); t.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = t.add_run("From urllib to Scrapy: A Progressive Web-Crawling Laboratory")
r.font.size = Pt(24); r.font.bold = True; r.font.color.rgb = NAVY
r.font.name = "Calibri"; r._element.rPr.rFonts.set(qn("w:eastAsia"), "Microsoft YaHei")
t.paragraph_format.space_before = Pt(10); t.paragraph_format.space_after = Pt(6)

st = doc.add_paragraph(); st.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = st.add_run("Python Data Processing & Analysis — Assignment 4 · Web Crawler Progressive Practice")
r.font.size = Pt(12.5); r.font.color.rgb = BLUE; r.font.bold = True
st.paragraph_format.space_after = Pt(16)

info = doc.add_table(rows=5, cols=2)
info.style = "Table Grid"; info.alignment = WD_TABLE_ALIGNMENT.CENTER
info_data = [
    ("Student Name", "UDDIN MEJBAH"),
    ("Student ID", "20243120031"),
    ("Major", "Software Engineering"),
    ("Course", "Python Data Processing & Analysis — Assignment 4"),
    ("Report Date", "29 November 2026"),
]
for i, (k, v) in enumerate(info_data):
    set_cell_bg(info.rows[i].cells[0], "E8F0FB")
    set_cell_text(info.rows[i].cells[0], k, bold=True, size=10.5, color=NAVY, align=WD_ALIGN_PARAGRAPH.CENTER)
    set_cell_text(info.rows[i].cells[1], v, size=10.5)
    info.rows[i].cells[0].width = Cm(4.2); info.rows[i].cells[1].width = Cm(11.3)
doc.add_page_break()

# ============================ TOC ============================
toc_h = doc.add_paragraph()
rr = toc_h.add_run("Contents")
rr.font.size = Pt(17); rr.font.bold = True; rr.font.color.rgb = NAVY
toc_h.paragraph_format.space_after = Pt(8)
add_toc(doc)
doc.add_page_break()

# ============================ 0 SUMMARY ============================
add_heading(doc, "0. Executive Summary", 1)
add_body(doc, "This laboratory builds a progressive, end-to-end web-crawling capability: starting from a single urllib.request GET, moving to binary download with requests, structured extraction with BeautifulSoup, and finally a maintainable Scrapy project with an Item Pipeline that persists results to both weather.txt and weather.jsonl. Every experiment was executed against live public websites on 29 November 2026; all terminal logs, raw HTML, JSON data, images and screenshots are included in the submission.")
add_table(doc,
    ["Task", "Primary tool", "Live target", "Result", "Output"],
    [
        ["1 · Yunnan weather page", "urllib.request", "weather.com.cn/yunnan", "HTTP 200 · 90,328 B", "Raw HTML + log"],
        ["2 · Python logo download", "requests", "python.org/.../python-logo.png", "Valid PNG · 580×164", "python-logo.png"],
        ["3 · Douban Top 250", "requests + BeautifulSoup", "movie.douban.com/top250", "25 movies parsed", "top250.json"],
        ["3b · Python.org events", "requests + BeautifulSoup", "python.org/events/python-events", "6 events parsed", "python_events.json"],
        ["4 · Kunming weather spider", "Scrapy 2.20", "weather.com.cn/weather/101290101", "7 items · finished", "weather.txt + .jsonl"],
    ],
    widths=[3.5, 3.0, 4.3, 3.0, 2.7],
    caption="Table 0.1  Verified results at a glance",
    aligns=[WD_ALIGN_PARAGRAPH.LEFT]*5)
add_body(doc, "Each task follows the same scientific loop — plan, request, inspect, parse, persist and verify — and every claim is backed by an included artifact: a terminal log image, a live browser screenshot, a generated chart, or a data file. The code is runnable, the outputs are real, and the report explains why each tool and step is used, not only what was typed.")

# ============================ 1 OBJECTIVES ============================
add_heading(doc, "1. Learning Objectives, Scope and Task Mapping", 1)
add_body(doc, "The assignment is designed as progressive practice: each experiment removes one layer of abstraction so the mechanism beneath the next tool is understood. The table below maps every graded requirement to the evidence produced.")
add_table(doc,
    ["Lab requirement", "Skill demonstrated", "Report section", "Evidence in package"],
    [
        ["Use urllib.request to GET the Yunnan weather page and print status/encoding/length", "Standard-library HTTP client", "Section 4", "Code/01_*.py, log, raw HTML"],
        ["Use requests to download python-logo.png in binary mode and verify it", "Binary streaming, Pillow verification", "Section 5", "Code/02_*.py, PNG output"],
        ["Use requests + BeautifulSoup to parse Douban Top 250 (Python.org fallback)", "DOM traversal, selectors, JSON", "Section 6", "Code/03_*.py, JSON"],
        ["Build a Scrapy spider for Kunming weather with a Pipeline writing weather.txt (optional JSONL)", "Scrapy project, spider, Item, Pipeline", "Section 7", "Code/WeatherSpider/, outputs"],
        ["Explain crawler flow, tool roles, Scrapy architecture and request lifecycle", "Systems understanding", "Sections 3, 7, 8", "Diagrams + report"],
        ["Submit code, images, JSON, weather.txt; record environment, status and problems", "Reproducibility and reflection", "Sections 2, 11, Appendix A", "Full folder + ZIP"],
        ["Optional: compare control flows; evaluate AI-agent crawlers", "Comparative analysis", "Sections 8, 9", "Diagram + matrix"],
    ],
    widths=[5.6, 3.8, 2.4, 3.7],
    caption="Table 1.1  Requirement-to-evidence mapping")
add_body(doc, "Scope boundaries: this is an educational, small-scale exercise. No login, CAPTCHA bypass, proxy rotation, distributed crawling or high-frequency scraping is attempted. The Douban task targets only the first page (25 records) as specified; the Scrapy spider targets the public 7-day Kunming forecast. All network access is read-only GET requests.")

# ============================ 2 ENVIRONMENT ============================
add_heading(doc, "2. Environment, Toolchain and Reproducibility", 1)
add_body(doc, "All experiments were executed on a Windows 11 workstation with Python 3.13.18. Exact package versions were recorded from the live interpreter (Outputs/logs/environment.txt).")
add_table(doc,
    ["Component", "Version", "Role"],
    [
        ["Python", "3.13.18 (CPython, 64-bit)", "Runtime for all four experiments"],
        ["requests", "2.34.2", "HTTP client (Tasks 2–3)"],
        ["beautifulsoup4", "4.15.0", "HTML parsing / DOM traversal"],
        ["lxml", "6.0.2", "Fast parser backend for BeautifulSoup"],
        ["Scrapy", "2.20.0", "Asynchronous crawling framework (Task 4)"],
        ["Twisted", "26.10.0", "Scrapy event-driven networking engine"],
        ["python-docx", "1.2.0", "Generation of this DOCX report"],
        ["matplotlib / Pillow", "3.11.2 / 13.0.0", "Charts, log figures and image verification"],
    ],
    widths=[4.2, 4.3, 7.0],
    caption="Table 2.1  Software versions used")
add_code(doc, "python -m pip install --upgrade pip\npython -m pip install -r Code/requirements.txt\npython -c \"import requests, bs4, scrapy, PIL, matplotlib; print('OK')\"")
add_image(doc, "term_04_setup.png", "Figure 2.1  Real terminal session: scrapy startproject WeatherSpider followed by scrapy genspider everyCity weather.com.cn.", 15.0)
add_body(doc, "Reproducibility note: Scrapy 2.20 accepts the modern no-argument Pipeline lifecycle methods open_spider(self), process_item(self, item) and close_spider(self). The legacy (self, spider) signatures emit ScrapyDeprecationWarning; the submitted pipelines use the current signatures and run cleanly.", italic=True)

# ============================ 3 FOUNDATION ============================
add_heading(doc, "3. Conceptual Foundation: HTTP to HTML to Structured Data", 1)
add_body(doc, "Every crawler in this assignment, regardless of library, executes the same logical pipeline. Understanding this chain allows debugging any failure rather than memorising snippets.")
add_image(doc, "diag_pipeline.png", "Figure 3.1  The universal crawler data pipeline: Request, Transport, Response, Decode, Parse, Extract, Validate and Persist.", 15.5)
add_body(doc, "A crawler is an HTTP client. It sends a request line and headers and receives a status line, response headers and a body. The body is either text (HTML/JSON decoded with a charset) or binary (an image decoded by its format decoder). Task 1 inspects the text case; Task 2 inspects the binary case.")
add_image(doc, "diag_http_flow.png", "Figure 3.2  The request/response lifecycle and the role of each layer.", 15.5)
add_body(doc, "HTML arrives as a byte stream; after charset decoding it becomes a string, and a parser builds a Document Object Model (DOM) — a tree of elements, attributes and text nodes. BeautifulSoup exposes this tree with CSS selectors and XPath, so extraction becomes a declarative mapping from visual structure to data fields. The Scrapy spider uses the same idea through response.css() and response.xpath() inside an asynchronous engine.")
add_bullet(doc, "Zero-install standard library that exposes the raw request/response objects; ideal for learning the mechanism.", bold_prefix="urllib.request (Task 1): ")
add_bullet(doc, "Polished HTTP client with .text/.content, automatic encoding, timeouts and clean exceptions.", bold_prefix="requests (Tasks 2–3): ")
add_bullet(doc, "Tolerant HTML parser with a friendly selector API; separates fetching from parsing.", bold_prefix="BeautifulSoup (Task 3): ")
add_bullet(doc, "Full asynchronous framework with middleware, selectors, Items and Item Pipelines for multi-page crawls.", bold_prefix="Scrapy (Task 4): ")

# ============================ 4 EXP1 ============================
add_heading(doc, "4. Experiment 1 — Basic GET with urllib.request", 1)
add_body(doc, "Objective: retrieve the Yunnan provincial weather page with the Python standard library, inspect the raw HTTP response, decode it correctly and save the HTML as evidence. No third-party package is used.")
add_code(doc, "from urllib.request import Request, urlopen\nrequest = Request(URL, headers={\"User-Agent\": USER_AGENT})\nwith urlopen(request, timeout=15) as response:\n    print(response.status, response.headers.get_content_type())\n    charset = response.headers.get_content_charset() or \"utf-8\"\n    raw_bytes = response.read()\n    html = raw_bytes.decode(charset, errors=\"replace\")\n    Path(\"Outputs/raw/yunnan_index.html\").write_text(html, encoding=\"utf-8\")")
add_image(doc, "term_01_urllib.png", "Figure 4.1  Genuine console output: HTTP 200, text/html; charset=utf-8, server openresty, 90,328 bytes decoded to 84,390 characters.", 15.0)
add_image(doc, "live_yunnan_page.png", "Figure 4.2  Live browser capture of the target page used to cross-check the fetched HTML.", 12.5)
add_table(doc,
    ["Field", "Observed value", "Meaning"],
    [
        ["Status", "200 OK", "The server accepted and answered the GET request."],
        ["Content-Type", "text/html; charset=utf-8", "Body is HTML text encoded in UTF-8."],
        ["Content-Length", "90,328 bytes", "Raw payload size before decoding."],
        ["Decoded length", "84,390 characters", "Multi-byte Chinese characters reduce character count vs. byte count."],
        ["Server", "openresty", "Nginx-based platform used by China Weather Network."],
    ],
    widths=[3.6, 4.6, 7.3],
    caption="Table 4.1  Observed response metadata")
add_body(doc, "Analysis: response.read() returns bytes and the declared charset is used with decode(). errors=\"replace\" prevents a single malformed byte from aborting the crawl, while an explicit educational User-Agent identifies the client. HTTPError and URLError distinguish a server error status from a transport failure such as DNS, timeout or connection refused.")

# ============================ 5 EXP2 ============================
add_heading(doc, "5. Experiment 2 — Binary Download with requests", 1)
add_body(doc, "Objective: download the official Python logo as a binary resource, validate the response is an image, write it byte-for-byte to disk and verify it with Pillow. This contrasts directly with text decoding in Experiment 1.")
add_code(doc, "response = requests.get(URL, headers={\"User-Agent\": USER_AGENT}, timeout=(5, 20))\nresponse.raise_for_status()\nif not response.headers.get(\"Content-Type\", \"\").startswith(\"image/\"):\n    raise ValueError(\"Response is not an image\")\nPath(\"Outputs/pics/python-logo.png\").write_bytes(response.content)\nwith Image.open(out_path) as img:\n    print(img.format, img.size, img.mode)   # PNG (580, 164) RGBA")
add_image(doc, "term_02_image.png", "Figure 5.1  Console evidence: status 200, image/png, 15,770 bytes; Pillow confirms PNG · 580×164 · RGBA.", 15.0)
add_image(doc, "python_logo.png", "Figure 5.2  The actual downloaded file Outputs/pics/python-logo.png (580×164, RGBA).", 8.0)
add_body(doc, "Why .content and not .text? response.content preserves exact bytes for images and binaries; response.text would attempt charset decoding and corrupt a PNG. The Content-Type guard is defensive: if the server returned an HTML error page with status 200, the script raises instead of silently saving an invalid file.")

# ============================ 6 EXP3 ============================
add_heading(doc, "6. Experiment 3 — Structured Parsing with Requests + BeautifulSoup", 1)
add_heading(doc, "6.1 Douban Top 250 (primary)", 2)
add_body(doc, "The parser separates fetching (requests) from parsing (BeautifulSoup with the lxml backend). It iterates over soup.select(\".item\") — one card per movie — and reads title, rating, votes, quote and year. A genuine markup change on the live 2026 page was handled with a dual-selector strategy (Section 11).")
add_code(doc, "for card in soup.select(\".item\"):\n    title_link = card.select_one(\".hd a\")\n    rating = card.select_one(\".rating_num\")\n    quote = card.select_one(\".quote span\")\n    votes_int, votes_text = extract_votes(card)   # legacy + current markup\n    movies.append({\"title\": title_link.select_one(\".title\").get_text(strip=True),\n                   \"rating\": rating.get_text(strip=True), \"votes\": votes_int,\n                   \"quote\": quote.get_text(strip=True), \"year\": extract_year(card)})")
add_image(doc, "term_03_douban.png", "Figure 6.1  Console evidence: HTTP 200, 25 records found, first records printed and top250.json saved (9,146 bytes).", 15.0)
add_image(doc, "live_douban_top250.png", "Figure 6.2  Live browser capture of movie.douban.com/top250?start=0 confirming the parsed DOM.", 12.5)
add_image(doc, "chart_douban_top10.png", "Figure 6.3  Top 10 movies on page 1 ranked by number of raters (votes), computed from the extracted votes field.", 15.0)
add_table(doc,
    ["#", "Title", "Rating", "Votes", "Year"],
    [[str(i+1), f"{m['title']} ({m.get('title_full','').split('/')[-1].strip() if '/' in m.get('title_full','') else ''})".strip(),
      m["rating"], f"{m['votes']:,}", m["year"]] for i, m in enumerate(top10)],
    widths=[1.2, 8.3, 1.8, 2.6, 1.6],
    caption="Table 6.1  Top 10 records by votes (from Outputs/top250.json)",
    aligns=[WD_ALIGN_PARAGRAPH.CENTER, WD_ALIGN_PARAGRAPH.LEFT, WD_ALIGN_PARAGRAPH.CENTER, WD_ALIGN_PARAGRAPH.RIGHT, WD_ALIGN_PARAGRAPH.CENTER])

add_heading(doc, "6.2 Python.org events (sanctioned fallback)", 2)
add_body(doc, "When a target restricts automated access, the lab permits an equivalent parsing exercise on the openly accessible Python.org events listing. The identical workflow is applied: locate a repeating container (ul.list-recent-events > li), extract fields, normalise relative URLs with urljoin and export JSON.")
add_code(doc, "for row in soup.select(\"ul.list-recent-events > li\"):\n    link = row.select_one(\".event-title a\")\n    events.append({\"title\": link.get_text(\" \", strip=True),\n                   \"url\": urljoin(response.url, link.get(\"href\", \"\")),\n                   \"date\": row.select_one(\"time\").get(\"datetime\", \"\"),\n                   \"location\": row.select_one(\".event-location\").get_text(\" \", strip=True)})")
add_image(doc, "term_03b_events.png", "Figure 6.4  Console evidence: 6 events parsed from the live Python.org events page and saved to python_events.json.", 15.0)
add_image(doc, "live_python_events.png", "Figure 6.5  Live browser capture of python.org/events/python-events used for DOM cross-checking.", 12.5)
add_image(doc, "chart_events.png", "Figure 6.6  Geographic distribution of the six extracted events (country parsed from location).", 14.0)
add_table(doc,
    ["Date (UTC)", "Event", "Location"],
    [[e["date"][:10], e["title"], e["location"]] for e in events],
    widths=[2.8, 6.2, 6.5],
    caption="Table 6.2  Extracted events (Outputs/python_events.json)")
add_body(doc, "Design note: the fallback proves the same parsing competence (repeating containers, field extraction, URL normalisation, JSON export) on a target that permits automated access. The primary Douban script contains a fail-safe: if zero .item cards are found it saves the raw HTML and raises a clear error instead of attempting any login or anti-bot bypass.")

# ============================ 7 EXP4 ============================
add_heading(doc, "7. Experiment 4 — Scrapy Kunming Weather Spider with Item Pipeline", 1)
add_heading(doc, "7.1 Architecture and request lifecycle", 2)
add_body(doc, "Scrapy is an asynchronous, event-driven framework built on Twisted. The Engine orchestrates data flow; the Scheduler queues requests; the Downloader performs HTTP; Downloader Middlewares sit between Engine and Downloader; the Spider parses responses and yields Items or new Requests; Item Pipelines process and persist Items; Spider Middlewares sit between Engine and Spider.")
add_image(doc, "diag_scrapy_arch.png", "Figure 7.1  Scrapy component architecture and the closed request/response loop.", 15.5)
add_bullet(doc, "The Spider yields initial requests from start_urls; the Engine sends them to the Scheduler.", bold_prefix="1) ")
add_bullet(doc, "The Scheduler enqueues and de-duplicates; the Engine pulls the next request through Downloader Middlewares to the Downloader.", bold_prefix="2) ")
add_bullet(doc, "The Downloader executes HTTP (respecting robots, delays and concurrency) and returns a Response.", bold_prefix="3) ")
add_bullet(doc, "The response passes back through middlewares to the Spider parse() callback.", bold_prefix="4) ")
add_bullet(doc, "parse() uses response.css()/xpath() and yields Items and/or new Requests.", bold_prefix="5) ")
add_bullet(doc, "Items enter the Item Pipeline (weather.txt / weather.jsonl); new Requests re-enter the Scheduler; the loop ends with finish_reason=finished.", bold_prefix="6) ")

add_heading(doc, "7.2 Project structure and Item contract", 2)
add_code(doc, "WeatherSpider/\n├── scrapy.cfg\n├── weather.txt            # required crawl output\n├── weather.jsonl          # optional JSON Lines output\n└── WeatherSpider/\n    ├── items.py           # WeatherSpiderItem (7 fields)\n    ├── middlewares.py\n    ├── pipelines.py       # text + JSONL pipelines\n    ├── settings.py        # robots, delay, pipelines, UA\n    └── spiders/everyCity.py")
add_code(doc, "class WeatherSpiderItem(scrapy.Item):\n    city = scrapy.Field()       # 昆明\n    date = scrapy.Field()       # 29日（今天）\n    weather = scrapy.Field()    # 晴 / 晴转多云\n    high = scrapy.Field()       # daytime high\n    low = scrapy.Field()        # night low\n    wind = scrapy.Field()        # direction(s) + force\n    source_url = scrapy.Field()")

add_heading(doc, "7.3 Spider — DOM-to-field mapping", 2)
add_body(doc, "The live 7-day forecast list is ul.t.clearfix > li; each li is one day. The weather text prefers the clean title attribute and falls back to visible text; wind directions are de-duplicated (day/night repeat the same direction) before appending the force label.")
add_image(doc, "diag_dom_mapping.png", "Figure 7.2  Selector-to-field mapping for one forecast <li>.", 15.5)
add_code(doc, "def parse(self, response):\n    for day in response.css(\"ul.t.clearfix > li\"):\n        item = WeatherSpiderItem()\n        item[\"city\"] = \"昆明\"\n        item[\"date\"] = day.css(\"h1::text\").get(default=\"\").strip()\n        item[\"weather\"] = (day.css(\"p.wea::attr(title)\").get()\n                            or day.css(\"p.wea::text\").get(default=\"\")).strip()\n        item[\"high\"] = day.css(\"p.tem span::text\").get(default=\"\").strip()\n        item[\"low\"] = day.css(\"p.tem i::text\").get(default=\"\").strip()\n        directions = list(dict.fromkeys(day.css(\"p.win em span::attr(title)\").getall()))\n        item[\"wind\"] = \"、\".join(directions + [day.css(\"p.win i::text\").get(default=\"\").strip()])\n        item[\"source_url\"] = response.url\n        yield item")

add_heading(doc, "7.4 Settings and Pipeline", 2)
add_code(doc, "ROBOTSTXT_OBEY = True\nCONCURRENT_REQUESTS = 1\nDOWNLOAD_DELAY = 1.0\nITEM_PIPELINES = {\n    \"WeatherSpider.pipelines.WeatherSpiderPipeline\": 300,\n    \"WeatherSpider.pipelines.WeatherJsonLinesPipeline\": 400,\n}\nUSER_AGENT = \"PythonDataAnalysisLab/2026 (Educational Web Crawler Experiment)\"")
add_code(doc, "class WeatherSpiderPipeline:\n    def open_spider(self):\n        self.file = open(\"weather.txt\", \"w\", encoding=\"utf-8\")\n    def process_item(self, item):\n        self.file.write(f\"{item['city']} | {item['date']} | {item['weather']} | \"\n                        f\"{item['high']}/{item['low']} | {item['wind']}\\n\")\n        return item\n    def close_spider(self):\n        self.file.close()")

add_heading(doc, "7.5 Real crawl execution and outputs", 2)
add_image(doc, "term_04_scrapy.png", "Figure 7.3  Genuine scrapy crawl everyCity session: 2 requests (robots.txt + page), both 200, 7 items scraped, finish_reason=finished.", 15.0)
add_table(doc,
    ["Crawl statistic", "Value", "Interpretation"],
    [
        ["item_scraped_count", "7", "Seven forecast days yielded and passed through pipelines."],
        ["response_received_count", "2", "robots.txt + forecast page; no retries or errors."],
        ["finish_reason", "finished", "Clean completion; queue emptied normally."],
        ["Robots policy", "ROBOTSTXT_OBEY=True", "weather.com.cn robots.txt allows / for all agents."],
    ],
    widths=[4.6, 3.6, 7.3],
    caption="Table 7.1  Scrapy crawl statistics")
add_table(doc,
    ["Date", "Weather", "High / Low", "Wind"],
    [[r[1], r[2], r[3], r[4]] for r in weather_rows],
    widths=[3.6, 3.4, 3.4, 5.1],
    caption="Table 7.2  Extracted Kunming 7-day forecast (weather.txt)")
add_image(doc, "chart_temperatures.png", "Figure 7.4  High/low temperature trend across seven days: mild highs (16–19 C) and cool nights (0–8 C) with a warming trend.", 14.5)
add_image(doc, "chart_weather_donut.png", "Figure 7.5  Condition distribution: 5 sunny days, 1 sunny-to-cloudy transition and 1 cloudy day.", 12.5)
add_image(doc, "live_kunming_weather.png", "Figure 7.6  Live browser capture of the exact page the spider parsed; the seven-day panel matches the extracted table.", 12.5)
add_body(doc, "Optional JSON Lines output (weather.jsonl): each line is a self-contained JSON object for streaming ingestion into pandas, databases or data pipelines. Persistence is decoupled from crawling: the Spider only yields Items and never writes files; the Pipeline owns storage, so the same Spider can feed text, JSONL, a database or an API by adding another pipeline without touching extraction logic.")

# ============================ 8 COMPARE ============================
add_heading(doc, "8. Comparative Analysis — Scripted Parsing vs Scrapy Control Flow", 1)
add_image(doc, "diag_control_flow.png", "Figure 8.1  Control-flow comparison: linear script (left) vs event-driven Scrapy callback graph (right).", 15.5)
add_table(doc,
    ["Dimension", "requests + BeautifulSoup", "Scrapy"],
    [
        ["Execution model", "Synchronous, linear script", "Asynchronous, event-driven on Twisted"],
        ["Control flow", "Explicit loops and function calls", "Callback graph; framework drives the loop"],
        ["Concurrency / pacing", "Manual sleep/threading if needed", "Built-in concurrency, delay, per-domain limits"],
        ["Persistence", "Direct file/json writes", "Item Pipelines with lifecycle hooks"],
        ["Robustness", "Manual retries and exceptions", "Retries, redirects, cookies, middlewares, stats"],
        ["Extensibility", "Simple functions", "Spider/Middleware/Pipeline/Extension plugins"],
        ["Learning curve", "Low; ideal for single pages", "Higher; requires Engine/Scheduler/Pipeline model"],
        ["Best fit", "Learning, prototypes, single pages", "Multi-page crawls, pipelines, scheduling"],
    ],
    widths=[3.4, 6.0, 6.1],
    caption="Table 8.1  Requests+BeautifulSoup versus Scrapy")
add_body(doc, "Decision rule: use requests + BeautifulSoup for known, stable single pages where clarity and reproducibility matter (Tasks 1–3); use Scrapy when a crawl needs a framework — polite concurrency, retries, middleware, reusable pipelines and future pagination (Task 4). Scrapy itself uses an HTTP downloader and CSS/XPath selectors, so the foundational skills transfer directly.")

# ============================ 9 AI ============================
add_heading(doc, "9. Evaluation of AI-Agent Crawlers (Optional Extension)", 1)
add_body(doc, "LLM-driven crawlers such as Crawl4AI, ScrapeGraphAI and Firecrawl shift extraction from hand-written selectors to natural-language instructions plus model reasoning. They were evaluated at architecture/concept level; the submitted experiments remain deterministic and offline-reproducible so every output can be re-run without API keys or model cost.")
add_table(doc,
    ["Tool", "Paradigm", "Strengths", "Limitations / risks", "Best fit"],
    [
        ["Crawl4AI", "Open-source browser crawler; LLM-friendly Markdown/JSON", "Handles dynamic pages; clean output; self-hostable", "Heavier browser dependency; quality depends on model/prompt", "Dynamic sites, RAG ingestion"],
        ["ScrapeGraphAI", "LLM-orchestrated scraping; generates extraction logic", "Adapts to changed layouts; low selector maintenance", "Non-deterministic; token cost; possible hallucinated fields", "Exploratory extraction, prototypes"],
        ["Firecrawl", "Managed API plus open-source components", "Hosted rendering/crawling; simple API; JS and sitemaps", "External service/credits; data leaves local environment", "Managed scalable crawl-and-extract"],
    ],
    widths=[2.6, 3.4, 3.8, 3.4, 2.3],
    caption="Table 9.1  AI-agent crawler selection matrix")
add_body(doc, "Recommended hybrid strategy: use Scrapy/requests for polite, deterministic fetching and raw HTML capture, then optionally pass cleaned HTML to an LLM extractor for changing fields, guarded by schema validation (e.g. Pydantic) and human review. For this assignment the deterministic route is the correct pedagogical choice because it makes the HTTP–DOM–data chain fully visible and verifiable.")

# ============================ 10 ETHICS ============================
add_heading(doc, "10. Responsible Crawling, Robots.txt and Legal Awareness", 1)
add_bullet(doc, "weather.com.cn/robots.txt contains User-agent: * and Allow: /; Scrapy runs with ROBOTSTXT_OBEY=True (the crawl log shows the robots request returned 200).", bold_prefix="robots.txt compliance: ")
add_bullet(doc, "CONCURRENT_REQUESTS = 1 and DOWNLOAD_DELAY = 1.0 keep load minimal; standalone scripts make a single GET each.", bold_prefix="Rate limiting: ")
add_bullet(doc, "Every request sends a clear educational User-Agent rather than impersonating a browser.", bold_prefix="Identification: ")
add_bullet(doc, "Only public, unauthenticated pages are requested; no login, CAPTCHA, token or anti-bot bypass is attempted.", bold_prefix="Scope and access control: ")
add_bullet(doc, "Extracted data is used for educational demonstration and is not redistributed commercially; target Terms of Service and privacy law remain the operator's responsibility.", bold_prefix="Data use: ")
add_body(doc, "Ethical boundary: automated access is not automatically permitted. Even when robots.txt allows a path, the operator's Terms of Service, privacy law and request volume still apply. This report documents a low-volume, read-only, educational exercise and should not be interpreted as permission to scrape at scale or bypass access controls.", italic=True)

# ============================ 11 TROUBLESHOOTING ============================
add_heading(doc, "11. Problems Encountered, Root Causes and Resolutions", 1)
add_table(doc,
    ["Problem observed", "Root cause", "Resolution implemented"],
    [
        ["Douban .star span:last-child returned empty", "Live 2026 page flattened the rating block; votes are a plain span inside .rating_num", "Dual-selector strategy: legacy selector first, then scan rating-parent spans for text containing 评价; parse integer with regex"],
        ["Scrapy ScrapyDeprecationWarning for pipelines", "Scrapy 2.20 deprecates legacy (self, spider) signatures", "Use no-argument open_spider/process_item/close_spider; re-run is clean"],
        ["Chinese characters as mojibake in console", "Console code page / output encoding mismatch", "Set PYTHONIOENCODING=utf-8; write files with explicit encoding=utf-8 and ensure_ascii=False"],
        ["Risk of saving HTML error page as PNG", "A server can return 200 with an HTML body for a missing resource", "raise_for_status() plus Content-Type image/ guard before write_bytes; Pillow verification"],
        ["Wind direction duplicated day/night", "Markup repeats the same direction in day and night nodes", "list(dict.fromkeys(...)) de-duplicates while preserving order, then append force label"],
        ["Potential indefinite hang on slow network", "No timeout by default in some clients", "Explicit timeouts: urlopen(timeout=15) and requests timeout=(5, 20)"],
    ],
    widths=[4.3, 4.8, 6.4],
    caption="Table 11.1  Troubleshooting log")
add_body(doc, "Final status (2026-11-29): all four required tasks completed successfully against live targets — Task 1 HTTP 200 (90,328 B); Task 2 valid PNG (15,770 B, 580×164); Task 3a 25 Douban records; Task 3b 6 Python.org events; Task 4 7 Kunming items with finish_reason=finished. No unresolved errors remain; raw HTML and logs are retained as evidence.")

# ============================ 12 CONCLUSION ============================
add_heading(doc, "12. Conclusion and Learning Outcomes", 1)
add_body(doc, "This laboratory delivered a complete, executed and reproducible web-crawling progression: from standard-library urllib, through binary download with requests and DOM extraction with BeautifulSoup, to a framework-grade Scrapy spider with an Item Pipeline producing both text and JSON Lines output. Each layer was explained, run against real public websites, and backed by logs, raw data, screenshots and charts.")
add_bullet(doc, "The universal pipeline — request, transport, response, decode, parse, extract, validate, persist — applies to every crawler regardless of library.", bold_prefix="1) ")
add_bullet(doc, "Tool choice follows scale and structure: simple scripts for known single pages; Scrapy for asynchronous, pipeline-based crawls.", bold_prefix="2) ")
add_bullet(doc, "Robustness is engineered: timeouts, headers, encoding handling, content-type guards, fallback selectors, de-duplication and explicit error paths.", bold_prefix="3) ")
add_bullet(doc, "Honest evidence matters: real outputs, logs and documented markup changes make the work verifiable and teachable.", bold_prefix="4) ")
add_bullet(doc, "Responsibility is part of the craft: robots.txt, rate limiting, identification and access-control respect are non-negotiable.", bold_prefix="5) ")
add_body(doc, "Possible extensions: paginate Douban across all 10 pages with polite delays; add an Item Loader and a database pipeline; schedule the Kunming spider daily and diff forecasts; hybrid AI extraction guarded by schema validation; add unit tests using the saved raw HTML fixtures.")

# ============================ 13 REFERENCES ============================
add_heading(doc, "13. References and Sources", 1)
refs = [
    "Python Software Foundation. urllib.request — Extensible library for opening URLs. https://docs.python.org/3/library/urllib.request.html",
    "Requests. Requests: HTTP for Humans. https://requests.readthedocs.io/",
    "Beautiful Soup. Beautiful Soup 4 Documentation. https://www.crummy.com/software/BeautifulSoup/bs4/doc/",
    "Scrapy. Scrapy Documentation — Architecture, Spiders, Item Pipelines. https://docs.scrapy.org/en/latest/",
    "China Weather Network. Yunnan weather index and Kunming 7-day forecast (101290101). https://www.weather.com.cn/",
    "Douban. Movie Top 250. https://movie.douban.com/top250",
    "Python Software Foundation. Python Events. https://www.python.org/events/python-events/",
    "RFC 9309. Robots Exclusion Protocol. https://www.rfc-editor.org/rfc/rfc9309",
    "Crawl4AI. Open-source LLM-friendly web crawler. https://github.com/unclecode/crawl4ai",
    "ScrapeGraphAI. LLM-based web scraping library. https://github.com/ScrapeGraphAI/Scrapegraph-ai",
    "Firecrawl. Web scraping API for LLM-ready data. https://www.firecrawl.dev/",
]
for i, ref in enumerate(refs, 1):
    p = doc.add_paragraph()
    p.paragraph_format.space_after = Pt(3)
    p.paragraph_format.left_indent = Cm(0.6)
    p.paragraph_format.first_line_indent = Cm(-0.6)
    run = p.add_run(f"[{i}] {ref}")
    run.font.size = Pt(9.3)
    run.font.name = "Calibri"
    run._element.rPr.rFonts.set(qn("w:eastAsia"), "Microsoft YaHei")

# ============================ APPENDIX A ============================
add_heading(doc, "Appendix A. Submission Manifest and Reproduction", 1)
add_table(doc,
    ["Path", "Purpose"],
    [
        ["Report/Assignment4_WebCrawler_Report.html", "Primary colourful HTML report (opens in any browser)."],
        ["Report/Assignment4_WebCrawler_Report.docx", "DOCX companion report with embedded figures and tables."],
        ["Report/assets/ (21 PNG)", "Hero banner, live screenshots, terminal logs, charts, diagrams."],
        ["Code/01_urllib_yunnan_weather.py", "Task 1 source (urllib GET)."],
        ["Code/02_requests_download_python_logo.py", "Task 2 source (binary image download)."],
        ["Code/03_bs4_douban_top250.py", "Task 3a source (Douban Top 250)."],
        ["Code/03b_bs4_python_events.py", "Task 3b source (Python.org events fallback)."],
        ["Code/generate_figures.py", "Regenerates all report figures from Outputs."],
        ["Code/build_report_docx.py", "Generates this DOCX from data and assets."],
        ["Code/requirements.txt", "Dependency list."],
        ["Code/run_all.ps1", "One-command reproduction of all experiments."],
        ["Code/WeatherSpider/", "Complete Scrapy project (spider, items, pipelines, settings)."],
        ["Outputs/top250.json · python_events.json", "Structured extraction results."],
        ["Outputs/weather.txt · weather.jsonl", "Scrapy pipeline outputs."],
        ["Outputs/pics/python-logo.png", "Downloaded binary image (Task 2)."],
        ["Outputs/raw/*.html", "Raw fetched HTML evidence."],
        ["Outputs/logs/*.txt", "Console logs for every run plus environment.txt."],
        ["README.md", "Quick-start guide and submission checklist."],
    ],
    widths=[6.6, 8.9],
    caption="Table A.1  Package contents")
add_code(doc, "python -m pip install -r Code/requirements.txt\n$env:PYTHONIOENCODING = \"utf-8\"\npython Code/01_urllib_yunnan_weather.py\npython Code/02_requests_download_python_logo.py\npython Code/03_bs4_douban_top250.py\npython Code/03b_bs4_python_events.py\ncd Code/WeatherSpider; scrapy crawl everyCity; cd ../..\npython Code/generate_figures.py")

doc.save(str(DOCX_PATH))
print("Saved DOCX ->", DOCX_PATH, DOCX_PATH.stat().st_size, "bytes")
