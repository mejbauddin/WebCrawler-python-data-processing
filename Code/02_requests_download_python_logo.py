"""
Experiment 4 - Task 2
=====================
Download a binary resource (the official Python logo) with ``requests`` and
save it to the local ``Outputs/pics`` folder.

Target : https://www.python.org/static/img/python-logo.png

Key concepts
-----------
* ``response.raise_for_status()`` converts 4xx/5xx statuses into exceptions.
* ``response.content`` returns raw bytes  -> used for images / binaries.
* ``response.text`` would decode text      -> used for HTML / JSON.
* A ``(connect_timeout, read_timeout)`` tuple prevents indefinite waiting.
* The Content-Type header is checked before writing, so an HTML error page is
  never silently saved as an image.

Author : UDDIN MEJBAH  |  Student ID: 20243120031  |  Software Engineering
"""

from pathlib import Path

import requests
from PIL import Image  # optional verification of the saved image

BASE_DIR = Path(__file__).resolve().parent.parent
PICS_DIR = BASE_DIR / "Outputs" / "pics"
PICS_DIR.mkdir(parents=True, exist_ok=True)

URL = "https://www.python.org/static/img/python-logo.png"
USER_AGENT = "PythonDataAnalysisLab/2026 (Educational Web Crawler Experiment)"


def main() -> None:
    print("=" * 72)
    print("TASK 2  requests  ->  download Python logo (binary response)")
    print("=" * 72)
    print("Downloading:", URL)

    response = requests.get(
        URL,
        headers={"User-Agent": USER_AGENT},
        timeout=(5, 20),
    )
    response.raise_for_status()  # raise HTTPError for 4xx / 5xx

    content_type = response.headers.get("Content-Type", "")
    print("status       :", response.status_code)
    print("content-type :", content_type)
    print("bytes        :", len(response.content))

    if not content_type.startswith("image/"):
        raise ValueError(f"Response is not an image: {content_type}")

    out_path = PICS_DIR / "python-logo.png"
    out_path.write_bytes(response.content)
    print(f"Saved binary file -> {out_path} ({out_path.stat().st_size} bytes)")

    # Verify the file is a valid PNG and report its dimensions.
    with Image.open(out_path) as img:
        print("verified image   :", img.format, img.size, img.mode)


if __name__ == "__main__":
    main()
