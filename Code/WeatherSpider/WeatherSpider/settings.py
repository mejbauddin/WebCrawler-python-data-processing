"""
Scrapy settings for the WeatherSpider project.

The required lab settings are grouped under "Experiment 4 required block".
A polite User-Agent and the optional JSON-Lines pipeline are added on top.

Author : UDDIN MEJBAH  |  Student ID: 20243120031  |  Software Engineering
"""

BOT_NAME = "WeatherSpider"

SPIDER_MODULES = ["WeatherSpider.spiders"]
NEWSPIDER_MODULE = "WeatherSpider.spiders"

ADDONS = {}

# ---------------------------------------------------------------------------
# Experiment 4 required block (matches the lab hand-out)
# ---------------------------------------------------------------------------
ROBOTSTXT_OBEY = True          # Respect https://www.weather.com.cn/robots.txt
CONCURRENT_REQUESTS = 1         # One request at a time (polite, reproducible)
DOWNLOAD_DELAY = 1.0            # 1 second between requests
ITEM_PIPELINES = {
    "WeatherSpider.pipelines.WeatherSpiderPipeline": 300,
    # Optional extension: JSON Lines output (lab "选做").
    "WeatherSpider.pipelines.WeatherJsonLinesPipeline": 400,
}

# ---------------------------------------------------------------------------
# Politeness / encoding extras
# ---------------------------------------------------------------------------
USER_AGENT = (
    "PythonDataAnalysisLab/2026 "
    "(Educational Web Crawler Experiment; contact: student@example.edu)"
)
CONCURRENT_REQUESTS_PER_DOMAIN = 1
FEED_EXPORT_ENCODING = "utf-8"
LOG_LEVEL = "INFO"

# Set settings whose default value is deprecated to a future-proof value
DOWNLOADER_MIDDLEWARE_RESPONSE_EXCEPTIONS = True
FEED_MODE = "create"
