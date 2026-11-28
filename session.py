# src/engine/session.py
from playwright.sync_api import Page
import random

class Session:
    def __init__(self, proxy: str = None, fingerprint_data: dict = None):
        self.session_id = f"yt_auto_{random.randint(10000, 99999)}"
        self.proxy = proxy
        self.fingerprint = fingerprint_data or self._generate_fingerprint()

    def _generate_fingerprint(self):
        return {
            "browser": "Chrome",
            "browser_version": "latest",
            "os": "Windows",
            "os_version": "10",
            "platform": "nota",
            "user_agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/123.0.0.0 Safari/537.36",
            "device_type": "desktop",
            "device_model": "Desktop",
            "screen_resolution": "1920x1080",
            "http_version": "1.1",
            "enable_ssl": True,
        }

    def get_session_id(self):
        return self.session_id