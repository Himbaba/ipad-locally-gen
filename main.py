#!/usr/bin/env python3
"""Simple wrapper that runs the whole pipeline and exits."""
import asyncio
from src.engine.automation import YouTubeShortsAutomation

async def main():
    video_url = "https://www.youtube.com/shorts/YourVideoIdHere"
    autom = YouTubeShortsAutomation(num_sessions=50)
    await autom.run(video_url)

if __name__ == "__main__":
    asyncio.run(main())