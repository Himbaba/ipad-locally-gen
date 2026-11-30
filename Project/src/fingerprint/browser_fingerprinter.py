# src/fingerprint/browser_fingerprinter.py
import asyncio
import uuid
import random
import base64
import io
import zlib
from playwright.async_api import async_playwright, Browser
from playwright.async_api import ChromiumBrowserContext

class BrowserFingerprinter:
    def __init__(self, num_sessions: int = 5, headless: bool = False):
        self.num_sessions = num_sessions
        self.headless = headless
        self._sessions = []
        self._next_uuid = uuid.uuid4()
        self._sessions = []

    def _random_user_agent(self):
        ua_variants = [
            'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36',
            'Mozilla/5.0 (Macintosh; Intel Mac OS X 14_3) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/14.0.1 Chrome/124.0.0.0 Safari/605.1.15',
            'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36',
            'Mozilla/5.0 (iPhone; CPU iPhone OS 17_2 like Mac OS X) Mobile/15E148 GoogleWebView2/121.0.0.0 Mobile/15E148',
        ]
        return random.choice(ua_variants)

    def set_user_agent(self, page: object, ua: str):
        page.evaluate(f"({ua})")

    def _generate_random_canvas_image(self):
        width, height = 100, 100
        pixels = [(random.randint(0, 255), random.randint(0, 255), random.randint(0, 255)) for _ in range(width * height)]
        raw = b'\x89PNG\r\n\x1a\n' + b'\x00' + bytes(pixels)
        img = io.BytesIO()
        compressed = zlib.compress(raw)
        img.write(compressed)
        img.seek(0)
        b64 = base64.b64encode(img.read()).decode()
        return f"data:image/png;base64,{b64}"

    def set_cookie(self, page: object, name: str, value: str):
        page.evaluate(f"({name}: '{value}')")


#    async def create_browser(self):
#        async with async_playwright() as p:
#            browser = await p.chromium.launch(headless=self.headless)
#            return browser


    async def create_browser(self) -> Browser:
        self.playwright = await async_playwright().start()

        browser = await self.playwright.chromium.launch(
            headless=self.headless
        )

        return browser

    async def run_session(self, video_url: str, session_id: str):
        browser = await self.create_browser()
        page = await browser.new_page()

        ua = self._random_user_agent()
        self.set_user_agent(page, ua)

        self.set_cookie(page, 'session_id', session_id)

        canvas_data_url = self._generate_random_canvas_image()
        await page.evaluate(f"({canvas_data_url})")
        await page.wait_for_timeout(500)

        await page.goto(video_url)
        await page.wait_for_selector('video, iframe')
        await asyncio.sleep(random.uniform(3, 5))

        print(f"✅ Session {session_id} completed – video loaded")
        await browser.close()

    async def close_all(self):
        pass