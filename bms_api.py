from curl_cffi import requests

PRIMARY_URL = "https://in.bookmyshow.com/api/movies-data/seatlayout/v1/primary"


class BMSAPI:

    def __init__(self, config):
        self.config = config

        self.headers = {
            "X-Latitude": "17.385044",
            "X-Subregion-Code": "HYD",
            "X-App-Code": "MOBAND2",
            "X-App-Version": "18.2.3",
            "User-Agent": "Dalvik/2.1.0 (Linux; U; Android 10; Android SDK built for x86_64 Build/QSR1.211112.011)",
            "Accept-Encoding": "gzip, deflate",
            "Connection": "keep-alive",
            "Content-Type": "application/json"
        }

    def fetch_sessions(self):
        params = {
            "eventCode": self.config.event_code,
            "dateCode": self.config.date_code,
            "regionCode": "HYD",
            "venueCode": self.config.venue_code
        }

        response = requests.get(
            PRIMARY_URL,
            params=params,
            headers=self.headers,
            impersonate="chrome",
            timeout=15
        )

        print("Primary Status:", response.status_code)
        response.raise_for_status()
        return response.json()

    def fetch_seat_layout(self):
        url = "https://services-in.bookmyshow.com/doTrans.aspx"

        payload = {
            "strParam4": "",
            "strParam5": "Y",
            "strParam6": "",
            "strParam7": "N",
            "strParam1": self.config.session_id,
            "strParam2": "WEB",
            "strParam3": "",
            "strVenueCode": self.config.venue_code,
            "lngTransactionIdentifier": "0",
            "strAppCode": "MOBAND2",
            "strFormat": "json",
            "strCommand": "GETSEATLAYOUT"
        }

        headers = {
            "X-Timeout": "10",
            "X-Latitude": "17.385044",
            "X-Subregion-Code": "HYD",
            "X-App-Code": "MOBAND2",
            "X-App-Version": "18.2.3",
            "User-Agent": self.headers["User-Agent"],
            "Accept-Encoding": "gzip, deflate",
            "Content-Type": "application/x-www-form-urlencoded"
        }

        response = requests.post(
            url,
            headers=headers,
            data=payload,
            impersonate="chrome",
            timeout=15
        )

        response.raise_for_status()
        print(">>> API STATUS:", response.status_code)
        return response.json()
