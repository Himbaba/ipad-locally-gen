# src/behavior/behavioral_simulator.py
import asyncio
import uuid
import random
from datetime import datetime

from playwright.async_api import async_playwright

class BehavioralSimulator:
    def __init__(self, video_url: str, headless: bool = False, total_watch_seconds: float = 60.0):
        self.video_url = video_url
        self.headless = headless
        self.total_watch_seconds = total_watch_seconds
        self.time = 0.0
        self.cookies = {}
        self.watch_time_events = []

    async def run_session(self, video_url: str, session_id: str):
        browser = await self._launch_browser()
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

        # Scroll feed
        base_height = await page.evaluate("window.innerHeight")
        scroll_steps = 0
        scroll_interval = 0.8
        while scroll_steps < 20:
            await page.evaluate("window.scrollBy(0, random.randint(100, 500))")
            scroll_steps += 1
            await asyncio.sleep(random.uniform(scroll_interval, scroll_interval + 1))
        await page.evaluate("window.scrollTo(0, 0)")
        

        '''# Pause/rewind distribution
        for start_sec in range(0, int(self.total_watch_seconds), 5):
            r = random.random()
            if r < 0.60:
                duration = 15.0
            elif r < 0.60 + 0.30:
                duration = 7.5
            else:
                duration = 2.0
            end_sec = start_sec + duration
            if end_sec > self.total_watch_seconds:
                break
            pause_time = random.uniform(1.0, 4.0)
            await page.evaluate(f"setTimeout(function(ts)={{window.setTimeout(ts, {{pause: {pause_time}, duration: {duration: {duration} }}})}}", {start_sec})")
            await asyncio.sleep(pause_time)
            rewind_time = random.choice([3.0, 5.0, 7.0])
            await page.evaluate(f"setTimeout(function(ts)={{window.setTimeout(ts, {{rewind: rewind_time, duration: {duration: {duration} }}})}}", {start_sec})")
            await asyncio.sleep(rewind_time)
            await page.wait_for_timeout(duration - 1)'''

        # Timing distribution
        for start_sec in range(0, int(self.total_watch_seconds), 5):

            r = random.random()

            if r < 0.60:
                duration = 15.0
            elif r < 0.90:
                duration = 7.5
            else:
                duration = 2.0

            end_sec = start_sec + duration

            if end_sec > self.total_watch_seconds:
                break

            pause_time = random.uniform(1.0, 4.0)

            await asyncio.sleep(pause_time)

            rewind_time = random.choice([3.0, 5.0, 7.0])

            await asyncio.sleep(rewind_time)

            await page.wait_for_timeout(int((duration - 1) * 1000))


        # Like/comment after 10-15s
        min_watch = 12
        like_chance = 0.2
        comment_chance = 0.2
        await page.wait_for_timeout(self.total_watch_seconds + 2)
        if page.evaluate("window.location.pathname.startsWith('youtube.com/shorts/')"):
            if random.random() < like_chance:
                await page.evaluate('window.querySelector("like button").click()')
                self.watch_time_events.append((datetime.utcnow().timestamp(), "like", "like"))
            if random.random() < comment_chance:
                await page.evaluate('window.querySelector("comment button").click()')
                self.watch_time_events.append((datetime.utcnow().timestamp(), "comment", "comment"))

        await browser.close()
        return {
            "elapsed_seconds": 0.0,
            "events": self.watch_time_events,
        }

    async def _launch_browser(self):
        async with async_playwright() as p:
            browser = await p.chromium.launch(headless=self.headless)
            return browser

    async def run(self):
        browser = await self._launch_browser()
        page = await browser.new_page()
        await self.run_session(self.video_url, str(uuid.uuid4()))
        await browser.close()
        return {"elapsed_seconds": 0.0, "events": []}