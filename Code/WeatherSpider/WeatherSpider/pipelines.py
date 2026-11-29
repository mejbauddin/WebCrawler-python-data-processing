"""
Item Pipelines for the Kunming weather spider.

WeatherSpiderPipeline
---------------------
Required by the lab: opens ``weather.txt`` once when the spider starts,
writes one human-readable line per Item, and closes the file when the spider
finishes.  The file is created in the directory from which ``scrapy crawl``
is launched (the project root that contains ``scrapy.cfg``).

WeatherJsonLinesPipeline
-----------------------
Optional extension (lab "选做"): writes the same records as JSON Lines
(one JSON object per line) to ``weather.jsonl``.  Structured storage is kept
separate from the crawling logic, so the two outputs can coexist.

Method signatures
-----------------
Scrapy 2.15+ calls the lifecycle methods without the ``spider`` argument
(``open_spider(self)`` / ``close_spider(self)`` and ``process_item(self, item)``);
this matches the Experiment 4 hand-out and the installed Scrapy 2.20.0.

Author : UDDIN MEJBAH  |  Student ID: 20243120031  |  Software Engineering
"""

import json


class WeatherSpiderPipeline:
    """Write each weather record as a plain-text line to weather.txt."""

    def open_spider(self):
        # Open once for the whole crawl (not per item).
        self.file = open("weather.txt", "w", encoding="utf-8")

    def process_item(self, item):
        line = (
            f"{item['city']} | {item['date']} | {item['weather']} | "
            f"{item['high']}/{item['low']} | {item['wind']}\n"
        )
        self.file.write(line)
        return item

    def close_spider(self):
        self.file.close()


class WeatherJsonLinesPipeline:
    """Optional: write each item as a JSON Line to weather.jsonl."""

    def open_spider(self):
        self.file = open("weather.jsonl", "w", encoding="utf-8")

    def process_item(self, item):
        self.file.write(json.dumps(dict(item), ensure_ascii=False) + "\n")
        return item

    def close_spider(self):
        self.file.close()
