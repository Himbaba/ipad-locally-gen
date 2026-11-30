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

    async def fetch_all(self):
        line = 0
        async with aiohttp.ClientSession() as client_session:
            sem = self._sem
            for _ in range(10):
                async for line in self._stream_api(client_session):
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
                    self.proxies.append(proxy_info)
                    if len(self.proxies) >= 100:
                        break
                if len(self.proxies) >= 100:
                    break
            sem.acquire()
            try:
                await asyncio.sleep(0.5)
            finally:
                sem.release()
        # keep a clean list
        self.proxies = [proxy for proxy in self.proxies]

    async def _stream_api(self, client_session: aiohttp.ClientSession):
        async with client_session.get(self.api_url, timeout=aiohttp.ClientTimeout(total=30)) as resp:
            if resp.status == 200:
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
            else:
                return

    def get_proxy_for(self, session_id: int) -> str:
        idx = session_id % len(self.proxies)
        return self.proxies[idx]['proxy']

    def assign_proxies_to_sessions(self, sessions: List[int]):
        for sid in sessions:
            self.proxies[sid % len(self.proxies)]['proxy'] = self.proxies[sid % len(self.proxies)]

    async def stop_rotation(self):
        """Clear the rotation state: reset proxies and pending tasks."""
        self._tasks.clear()
        self.proxies = []

    async def retry_proxy(self, session_id: int, max_retries: int = 3, backoff: float = 5.0):
        for _ in range(max_retries):
            proxy = self.get_proxy_for(session_id)
            if proxy:
                return proxy
            if _ < max_retries - 1:
                await asyncio.sleep(backoff)
                backoff *= 1.5
        return ""

