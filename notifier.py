import os
import requests


class Notifier:

    def __init__(self):
        self.token = os.environ["TELEGRAM_BOT_TOKEN"]
        self.chat_id = os.environ["TELEGRAM_CHAT_ID"]

    def send(self, message):
        url = f"https://api.telegram.org/bot{self.token}/sendMessage"

        response = requests.post(
            url,
            data={
                "chat_id": self.chat_id,
                "text": message
            },
            timeout=20
        )

        response.raise_for_status()
        return response.json().get("ok", False)
