# src/engine/automation.py
from playwright.sync_api import sync_playwright
from .session import Session
from .utils import generate_proxies, get_user_agent_fingerprint
import asyncio

class YouTubeShortsAutomation:
    def __init__(self, num_sessions: int = 5):
        self.sessions = []
        for i in range(num_sessions):
            proxy = generate_proxies()[i]
            fingerprint = get_user_agent_fingerprint()
            self.sessions.append(Session(proxy=proxy, fingerprint_data=fingerprint))

    async def run(self, video_url: str):
        async with sync_playwright() as p:
            tasks = []
            for sess in self.sessions:
                task = asyncio.create_task(self._process_session(sess, video_url))
                tasks.append(task)
            await asyncio.gather(*tasks)

    async def _process_session(self, session: Session, video_url: str):
        async with sync_playwright() as p:
            browser = await p.chromium.launch(
                headless=False,
                proxy=session.proxy,
                args=["--disable-web-security"],
            )
            page = await browser.new_page()
            page.evaluate(f"({session.fingerprint})")
            await page.goto(video_url)
            await page.wait_for_selector('video')
            await asyncio.sleep(random.uniform(3, 5))
            print(f"✅ Completed session {session.get_session_id()}")
            await browser.close()