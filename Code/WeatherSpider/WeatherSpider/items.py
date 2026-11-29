"""
Item definitions for the Kunming weather spider.

Each field maps to one column of the final weather.txt / weather.jsonl record.
The field set follows the Experiment 4 hand-out exactly.

Author : UDDIN MEJBAH  |  Student ID: 20243120031  |  Software Engineering
"""

import scrapy


class WeatherSpiderItem(scrapy.Item):
    # City name (hard-coded for the single-city first run).
    city = scrapy.Field()
    # Forecast day label, e.g. "29日（今天）".
    date = scrapy.Field()
    # Weather description, e.g. "晴" / "晴转多云".
    weather = scrapy.Field()
    # Daytime high temperature (site markup: p.tem span).
    high = scrapy.Field()
    # Night-time low temperature (site markup: p.tem i, includes "℃").
    low = scrapy.Field()
    # Wind direction(s) and force, e.g. "西南风、<3级".
    wind = scrapy.Field()
    # Absolute URL of the page the record was extracted from.
    source_url = scrapy.Field()
