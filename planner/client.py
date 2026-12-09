import os
import requests
from dotenv import load_dotenv

load_dotenv()

class FactoryClient:
    def __init__(self, base_url=None, timeout=10):
        self.base_url = (
            base_url or os.getenv("FACTORY_API_URL", "http://127.0.0.1:8090")
        ).rstrip("/")
        self.timeout = timeout
        self.session = requests.Session()

    def _request(self, method, path, **kwargs):
        response = self.session.request(
            method,
            f"{self.base_url}{path}",
            timeout=self.timeout,
            **kwargs
        )
        response.raise_for_status()
        return response.json()

    def health(self):
        return self._request("GET", "/")

    def get_master(self):
        return self._request("GET", "/master")

    def get_briefing(self):
        return self._request("GET", "/briefing")

    def get_report(self):
        return self._request("GET", "/report")

    def dry_run(self, plan):
        return self._request(
            "POST",
            "/plan?dry_run=1",
            json=plan
        )

    def submit_plan(self, plan):
        return self._request("POST", "/plan", json=plan)
