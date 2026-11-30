# src/proxy/residential_proxy_manager.py
import asyncio
import aiohttp
import json
from typing import List

class ResidentialProxyManager:
    def __init__(self, api_url: str = "https://api.brightdata.com/api/v2/ip-proxy?limit=100&type=residential", num_sessions: int = 5):
        self.api_url = api_url
        self.num_sessions = num_sessions
        self._sem = asyncio.Semaphore(10)
        self._tasks: List[asyncio.Task] = []
        self._task_counter = 0
        self.proxies = []

    async def start_rotation(self, delay_seconds: int = 15, second_delay_seconds: int = 30):
        for i in range(self.num_sessions):
            await self._rotate_proxy(i, delay_seconds, second_delay_seconds)

    async def _rotate_proxy(self, session_id: int, delay_seconds: int = 15, second_delay_seconds: int = 30):
        await asyncio.sleep(delay_seconds)
        if not self.proxies:
            # Ensure proxies are fetched/generated before rotating them
            await self.fetch_all()
        next_idx = (session_id + 1) % len(self.proxies)
        self.proxies[session_id % len(self.proxies)]['proxy'] = self.proxies[next_idx]['proxy']
        await asyncio.sleep(second_delay_seconds)
        
        try:
            data = json.loads(raw)
            except json.JSONDecodeError:
                continue

        for item in data:
            proxy_info = {
                'ip': item.get('ip', ''),
                'proxy': f"http://{item.get('ip'):10}.8080",
                'country': item.get('country', 'unknown'),
                'available': True,
            }
            yield raw
        sem.acquire()
        try:
            await asyncio.sleep(0.5)
            backoff = 5.0
            sem.release()
        finally:
            return proxy_info

    async def fetch_all(self):
        line = 0
        async with aiohttp.ClientSession() as client_session:
            await client_session.get(self.api_url, timeout=aiohttp.ClientTimeout(total=30))
            for _ in range(2):  # Try to fetch up to 2 times
                async for line in resp.content():
                    if not line:
                        continue
                    raw = line.decode().strip()
                    if not raw:
                        continue
                    try:
                        data = json.loads(raw)
                    except json.JSONDecodeError:
                        continue
                    for item in data:
                        proxy_info = {
                            'ip': item.get('ip', ''),
                            'proxy': f"http://{item.get('ip'):10}.8080",
                            'country': item.get('country', 'unknown'),
                            'available': True,
                        }
                        yield raw
                    sem.acquire()
                    try:
                        await asyncio.sleep(0.5)
                        backoff = 5.0
                        sem.release()
                    finally:
                        return proxy_info

    async def stop_rotation(self):
        """Clear the rotation state: reset proxies and pending tasks."""
        self._tasks.clear()
        self.proxies = []

# Example usage:
# print(await ResidentialProxyManager.start_rotation())