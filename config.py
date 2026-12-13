import os
import re


class Config:

    def __init__(self):
        self.url = (
            "https://in.bookmyshow.com/movies/hyd/"
            "seat-layout/ET00526390/PRHN/259228/20261216"
        )

        self.bot_token = os.environ["TELEGRAM_BOT_TOKEN"]
        self.chat_id = os.environ["TELEGRAM_CHAT_ID"]

        self.extract()

    def extract(self):
        m = re.search(
            r"/seat-layout/([^/]+)/([^/]+)/([^/]+)/([^/?]+)",
            self.url
        )

        if m is None:
            raise Exception("Invalid BookMyShow URL")

        self.event_code = m.group(1)
        self.venue_code = m.group(2)
        self.session_id = m.group(3)
        self.date_code = m.group(4)
