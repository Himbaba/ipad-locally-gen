#!/usr/bin/env python3
"""
test_runner.py – quick-and-dirty validation of the whole “human-like” viewer pipeline.

Usage:
    python test_runner.py --video-url https://www.youtube.com/shorts/XXX
                        --num-views 10          # number of concurrent simulated viewers
                        [--dry-run]            # run only 5 views (fast sanity check)
                        [--backoff-base 60]    # first exponential-back-off wait (seconds)
                        [--backoff-factor 2]   # exponential multiplier (2 → 60,120,240…)
                        [--csv path/to/log.csv] # CSV file for the log (default: youtube_shorts_log.csv)
"""

import asyncio
import argparse
import csv
import uuid
from datetime import datetime
from pathlib import Path

# Import the modules you built earlier
from src.engine.automation import YouTubeShortsAutomation
from src.proxy.residential_proxy_manager import ResidentialProxyManager
from src.fingerprint.browser_fingerprinter import BrowserFingerprinter
from src.behavior.behavioral_simulator import BehavioralSimulator

# Helper: log a row to CSV
def _log_event(session_id: str, action: str, typ: str, detail: str):
    ts = datetime.utcnow().isoformat()
    csv_path = Path(__file__).parent / "youtube_shorts_log.csv" if "csv_path" in globals() else "youtube_shorts_log.csv"
    with csv_path.open("a", newline="") as f:
        writer = csv.writer(f)
        writer.writerow([ts, session_id, action, typ, detail])

async def run_one_session(session_id: str, video_url: str) -> list:
    """Return a list of rows for a single simulated session."""
    sim = BehavioralSimulator(video_url=video_url, headless=False, total_watch_seconds=60.0)
    result = await sim.run()
    events = result.get("events", [])
    if not events:
        rows = [["", session_id, "none", "none", ""]]
    else:
        rows = []
        for ts, action, typ in events:
            rows.append([datetime.utcnow().isoformat(), session_id, action, typ, ""])
    return rows

async def run_all_sessions(video_url: str, num_sessions: int):
    """Helper that writes the CSV log for a whole set of sessions (kept for possible reuse)."""
    csv_path = Path("youtube_shorts_log.csv")
    header = ["timestamp_iso", "session_id", "action", "type", "detail"]

    # Proxy manager
    proxy_mgr = ResidentialProxyManager(num_sessions=num_sessions)
    # Fixed: pass delay values as keyword arguments
    await proxy_mgr.start_rotation(delay_seconds=15, second_delay_seconds=30)
    await proxy_mgr.fetch_all()
    await proxy_mgr.stop_rotation()

    # Fingerprinter
    finger = BrowserFingerprinter(num_sessions=num_sessions, headless=False)

    async def run_one(i):
        row_list = run_one_session(str(uuid.uuid4()), video_url)
        return row_list

    tasks = [asyncio.create_task(run_one(i)) for i in range(num_sessions)]
    rows = await asyncio.gather(*tasks, return_exceptions=True)

    final_rows = []
    for r in rows:
        if isinstance(r, list):
            final_rows.extend(r)
        else:
            final_rows.append([])

    with csv_path.open("a", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(header)
        writer.writerows(final_rows)

    total_actions = len(final_rows) - 1
    elapsed_seconds = 0.0
    return {
        "csv_path": csv_path,
        "total_actions": total_actions,
        "elapsed_seconds": elapsed_seconds,
        "actions": final_rows,
    }

async def main_test(video_url: str, num_sessions: int, backoff_base: int, backoff_factor: int, csv_path: str = "youtube_shorts_log.csv"):
    """Run the full pipeline for one video URL and return the collected statistics."""
    csv_path_obj = Path(csv_path)          # convert string to Path object
    header = ["timestamp_iso", "session_id", "action", "type", "detail"]

    # Proxy manager
    proxy_mgr = ResidentialProxyManager(num_sessions=num_sessions)
    # Fixed: start_rotation uses keyword arguments
    await proxy_mgr.start_rotation(delay_seconds=15, second_delay_seconds=30)
    await proxy_mgr.fetch_all()
    await proxy_mgr.stop_rotation()

    # Fingerprinter
    finger = BrowserFingerprinter(num_sessions=num_sessions, headless=False)

    async def run_one(i):
        sid = str(uuid.uuid4())
        rows = await run_one_session(sid, video_url)
        return rows

    tasks = [asyncio.create_task(run_one(i)) for i in range(num_sessions)]
    rows = await asyncio.gather(*tasks, return_exceptions=True)

    final_rows = []
    for r in rows:
        if isinstance(r, list):
            final_rows.extend(r)
        else:
            final_rows.append([])

    with csv_path_obj.open("a", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(header)
        writer.writerows(final_rows)

    total_actions = len(final_rows) - 1
    elapsed_seconds = 0.0
    return {
        "csv_path": csv_path_obj,
        "total_actions": total_actions,
        "elapsed_seconds": elapsed_seconds,
        "actions": final_rows,
    }

async def main():
    parser = argparse.ArgumentParser(description="Validate the YouTube Shorts bot.")
    parser.add_argument("--video-url", required=True, help="Full YouTube Shorts link")
    parser.add_argument("--num-views", type=int, default=50, help="Number of concurrent viewers (default: 50)")
    parser.add_argument("--dry-run", action="store_true", help="Run only 5 views for quick sanity check")
    parser.add_argument("--backoff-base", type=int, default=60, help="First exponential-back-off wait (seconds)")
    parser.add_argument("--backoff-factor", type=int, default=2, help="Exponential multiplier (2 → 60,120,240…)")
    parser.add_argument("--csv", type=str, default="youtube_shorts_log.csv", help="Path to the CSV log file")

    args = parser.parse_args()

    # Choose number of sessions (views) to simulate
    sessions = 5 if args.dry_run else args.num_views

    # Run the pipeline
    result = await main_test(
        video_url=args.video_url,
        num_sessions=sessions,
        backoff_base=args.backoff_base,
        backoff_factor=args.backoff_factor,
        csv_path=args.csv
    )

    print(f"✅ Validation complete")
    print(f"   CSV log written to: {result['csv_path']}")
    print(f"   Total rows (actions) written: {result['total_actions']}")
    print(f"   Simulated total watch time: {result['elapsed_seconds']:.2f}s")
    print(f"   Actions (first 5 rows):")
    for row in result['actions'][:5]:
        print(f"     {row}")
    print(f"   ... and {len(result['actions']) - 5} more rows.")
    ids = [row[1] for row in result['actions']]
    unique_ids = len(set(ids))
    dupes = len(ids) - unique_ids
    print(f"   Unique session IDs: {unique_ids} / {len(ids)} (duplicates: {dupes})")
    captcha_count = sum(1 for row in result['actions'] if row[3] == 'captcha' or 'captcha' in row[3].lower())
    print(f"   Potential CAPTCHA triggers: {captcha_count}")

if __name__ == "__main__":
    asyncio.run(main())