import requests


class Notifier:

    def __init__(self, config):
        self.token = config.bot_token
        self.chat_id = config.chat_id

    def send(self, message):
        url = f"https://api.telegram.org/bot{self.token}/sendMessage"

        data = {
            "chat_id": self.chat_id,
            "text": message
        }

        response = requests.post(
            url,
            data=data,
            timeout=10
        )

        return response.status_code == 200
