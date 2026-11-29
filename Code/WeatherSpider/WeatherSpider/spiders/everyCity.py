"""
Spider: everyCity
=================
Extracts the 7-day forecast for Kunming (city code 101290101) from the
China Weather Network and yields one WeatherSpiderItem per forecast day.

Data source : https://www.weather.com.cn/weather/101290101.shtml
Selectors   : verified against the live DOM on 2026-11-29
              ul.t.clearfix > li  -> one forecast day
                h1                -> date label
                p.wea             -> weather (title attribute preferred)
                p.tem span / i    -> high / low temperature
                p.win em span     -> wind direction(s)
                p.win i           -> wind force

The initial Request is created by Scrapy from ``start_urls``; the Engine
downloads the response and calls ``parse()``. Each yielded Item is handed to
the Item Pipeline (see pipelines.py).

Author : UDDIN MEJBAH  |  Student ID: 20243120031  |  Software Engineering
"""

import scrapy

from ..items import WeatherSpiderItem


class EveryCitySpider(scrapy.Spider):
    name = "everyCity"
    allowed_domains = ["weather.com.cn"]
    start_urls = ["https://www.weather.com.cn/weather/101290101.shtml"]

    def parse(self, response):
        # One <li> per forecast day inside the 7-day list.
        for day in response.css("ul.t.clearfix > li"):
            item = WeatherSpiderItem()
            item["city"] = "昆明"
            item["date"] = day.css("h1::text").get(default="").strip()

            # The weather text is also exposed as the title attribute;
            # prefer it because it is clean, then fall back to visible text.
            item["weather"] = (
                day.css("p.wea::attr(title)").get()
                or day.css("p.wea::text").get(default="")
            ).strip()

            item["high"] = day.css("p.tem span::text").get(default="").strip()
            item["low"] = day.css("p.tem i::text").get(default="").strip()

            # Day and night often repeat the same direction; de-duplicate
            # while preserving order, then append the wind-force label.
            directions = day.css("p.win em span::attr(title)").getall()
            directions = list(dict.fromkeys(directions))
            wind_level = day.css("p.win i::text").get(default="").strip()
            wind_parts = directions + ([wind_level] if wind_level else [])
            item["wind"] = "、".join(wind_parts)

            item["source_url"] = response.url
            yield item
