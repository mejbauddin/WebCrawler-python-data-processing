"""
Experiment 4 - Task 1
=====================
Basic HTTP request with the Python standard library ``urllib.request``.

Target : Yunnan Weather Station (China Weather Network)
URL     : https://www.weather.com.cn/yunnan/index.shtml

What this script demonstrates
-----------------------------
1. Building a ``Request`` with an explicit, polite User-Agent header.
2. Sending the request with ``urlopen`` and a timeout.
3. Reading the HTTP status code, Content-Type and declared charset.
4. Decoding the raw response bytes with the correct encoding.
5. Saving the decoded HTML as evidence for the report.

The core request/response logic is identical to the lab hand-out; the small
path handling at the bottom only makes the script location-independent.

Author : UDDIN MEJBAH  |  Student ID: 20243120031  |  Software Engineering
"""

from pathlib import Path
from urllib.request import Request, urlopen
from urllib.error import URLError, HTTPError

# ---------------------------------------------------------------------------
# Paths (the script lives in  Code/ ; outputs go to  Outputs/raw/ )
# ---------------------------------------------------------------------------
BASE_DIR = Path(__file__).resolve().parent.parent
RAW_DIR = BASE_DIR / "Outputs" / "raw"
RAW_DIR.mkdir(parents=True, exist_ok=True)

URL = "https://www.weather.com.cn/yunnan/index.shtml"
USER_AGENT = "PythonDataAnalysisLab/2026 (Educational Web Crawler Experiment)"


def main() -> None:
    request = Request(URL, headers={"User-Agent": USER_AGENT})

    try:
        # timeout=(connect, read) style is not supported by urlopen; a single
        # total timeout is sufficient for this educational request.
        with urlopen(request, timeout=15) as response:
            print("=" * 72)
            print("TASK 1  urllib.request  ->  Yunnan Weather Station")
            print("=" * 72)
            print("Request URL      :", URL)
            print("Request method   : GET")
            print("User-Agent       :", USER_AGENT)
            print("status           :", response.status)
            print("reason           :", response.reason)
            print("content-type     :", response.headers.get_content_type())
            print("content-length   :", response.headers.get("Content-Length"))
            print("server           :", response.headers.get("Server"))

            charset = response.headers.get_content_charset() or "utf-8"
            print("declared charset :", charset)

            raw_bytes = response.read()
            print("raw bytes read   :", len(raw_bytes))

            html = raw_bytes.decode(charset, errors="replace")
            print("decoded chars    :", len(html))
            print("-" * 72)
            print("First 300 characters of decoded HTML:")
            print(html[:300])
            print("-" * 72)

            # Persist the decoded page as reproducible evidence.
            out_path = RAW_DIR / "yunnan_index.html"
            out_path.write_text(html, encoding="utf-8")
            print("Saved decoded HTML ->", out_path)

    except HTTPError as exc:
        # The server answered, but with an error status (4xx / 5xx).
        print(f"HTTPError: {exc.code} {exc.reason}")
        raise
    except URLError as exc:
        # DNS failure, connection refused, timeout, etc.
        print(f"URLError: {exc.reason}")
        raise


if __name__ == "__main__":
    main()
