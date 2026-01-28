from pathlib import Path

import scrapy


class FBISpider(scrapy.Spider):
    name = 'fbi_spider'

    async def start_requests(self):
        urls = [
            'https://api.fbi.gov/wanted/v1/list'
        ]