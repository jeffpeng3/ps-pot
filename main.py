import requests
import random
import string
from requests_toolbelt import MultipartEncoder
from time import sleep
from datetime import datetime, timedelta
from os import getenv


class PS:
    def __init__(self):
        self.base_url = getenv("BASEURL")
        self.sessionId = ""

    def fetch_session(self):
        fields = {"username": getenv("PS_USERNAME"), "password": getenv("PS_PASSWORD")}
        boundary = "----WebKitFormBoundary" + "".join(
            random.sample(string.ascii_letters + string.digits, 16)
        )
        m = MultipartEncoder(fields=fields, boundary=boundary)

        headers = {
            "Content-Type": m.content_type,
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/140.0.0.0 Safari/537.36",
        }
        req = requests.post(self.base_url + "web/user/login", headers=headers, data=m)

        data = req.json()
        self.sessionId = data["data"]["rsp"]["session_id"]
        print("Fetched session:", self.sessionId)
        return True

    def get_today_traffic(self):
        headers = {
            "session": self.sessionId,
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/140.0.0.0 Safari/537.36",
        }

        req = requests.post(self.base_url + "web/income/overview", headers=headers)
        data = req.json()
        return data["data"]["traffic"]["today_traffic"]

    def get_reward(self):
        headers = {
            "session": self.sessionId,
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/140.0.0.0 Safari/537.36",
        }
        req = requests.post(
            self.base_url + "api/account/collect_traffic", headers=headers
        )
        return req.json()


if __name__ == "__main__":
    ps = PS()
    ps.fetch_session()
    while True:
        print(datetime.now().strftime("%Y-%m-%d %H:%M:%S"), "Checking traffic...")
        try:
            today_traffic = ps.get_today_traffic()
            if today_traffic > 15_000_000:
                print("Today's traffic (bytes):", today_traffic)
                reward_response = ps.get_reward()
                print("Reward Response:", reward_response)
                next_day = datetime.now().replace(
                    hour=2, minute=0, second=0, microsecond=0
                ) + timedelta(days=1)
                sleep(next_day.timestamp() - datetime.now().timestamp())
            else:
                print(
                    "Today's traffic (bytes):",
                    today_traffic,
                    "- Not enough for reward.",
                )
                sleep(3600)
        except Exception as e:
            print("An error occurred:", e)
            print("Trying relogin...")
            ps.fetch_session()
