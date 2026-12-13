import requests
from config import Config


class BMSAPI:
    def __init__(self, config):
        self.config = config
        self.session = requests.Session()

    def fetch_sessions(self):
        url = "https://in.bookmyshow.com/api/movies-data/seatlayout/v1/primary"

        params = {
            "eventCode": self.config.event_code,
            "dateCode": self.config.date_code,
            "regionCode": "HYD",
            "venueCode": self.config.venue_code
        }

        headers = {
            "X-Subregion-Code": "HYD",
            "X-App-Code": "MOBAND2",
            "X-App-Version": "18.2.3",
            "User-Agent": "Dalvik/2.1.0"
        }

        response = self.session.get(
            url, params=params, headers=headers, timeout=30
        )
        response.raise_for_status()
        return response.json()

    def fetch_seat_layout(self, session_id):
        url = "https://services-in.bookmyshow.com/doTrans.aspx"

        payload = {
            "strParam4": "",
            "strParam5": "Y",
            "strParam6": "",
            "strParam7": "N",
            "strParam1": str(session_id),
            "strParam2": "WEB",
            "strParam3": "",
            "strVenueCode": self.config.venue_code,
            "lngTransactionIdentifier": "0",
            "strAppCode": "MOBAND2",
            "strFormat": "json",
            "strCommand": "GETSEATLAYOUT"
        }

        response = self.session.post(url, data=payload, timeout=30)
        response.raise_for_status()
        return response.json()
