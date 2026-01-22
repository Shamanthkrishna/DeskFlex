from __future__ import annotations

import argparse
from datetime import datetime, time as time_type, timedelta
from pathlib import Path
from typing import Optional

from .config import DeskFlexConfig
from .ui import run_stretch_session, run_pre_notification


# Track daily snooze count (reset at midnight)
_snooze_tracker = {"date": None, "count": 0}


def _check_snooze_limit() -> bool:
    """Check if snooze is still available today (max 3 per day)."""
    today = datetime.now().date()
    
    if _snooze_tracker["date"] != today:
        # New day, reset counter
        _snooze_tracker["date"] = today
        _snooze_tracker["count"] = 0
    
    return _snooze_tracker["count"] < 3


def _record_snooze() -> None:
    """Record that user has snoozed."""
    today = datetime.now().date()
    if _snooze_tracker["date"] != today:
        _snooze_tracker["date"] = today
        _snooze_tracker["count"] = 1
    else:
        _snooze_tracker["count"] += 1


def _seconds_until(target_time: time_type) -> int:
    now = datetime.now()
    today_target = datetime.combine(now.date(), target_time)
    if today_target <= now:
        # Schedule for tomorrow
        today_target = today_target + timedelta(days=1)
    delta = today_target - now
    return max(0, int(delta.total_seconds()))


def run_demo(config_path: Optional[str] = None) -> None:
    """Run an immediate demo stretch session.

    This is the simplest way to show DeskFlex behaviour without
    wiring into OS-level schedulers.
    """

    cfg = DeskFlexConfig.load(config_path)

    # Loop to handle delays
    while True:
        print("Showing pre-notification...")
        proceed, delayed = run_pre_notification(delay_seconds=120)
        
        if proceed:
            # User clicked Start
            print("Starting stretch session...")
            run_stretch_session(cfg.image_paths or [], session_minutes=cfg.session_minutes)
            break
        
        if delayed:
            # User clicked Delay
            if not _check_snooze_limit():
                print("Maximum delays (3) reached for today. Starting session anyway...")
                run_stretch_session(cfg.image_paths or [], session_minutes=cfg.session_minutes)
                break
            
            _record_snooze()
            remaining = 3 - _snooze_tracker["count"]
            print(f"Session delayed for 30 minutes. ({remaining} delays remaining today)")
            
            # Wait 30 minutes
            try:
                import time as time_module
                time_module.sleep(1800)  # 30 minutes = 1800 seconds
            except KeyboardInterrupt:
                print("Cancelled during delay period.")
                break


def run_daily(config_path: Optional[str] = None) -> None:
    """Simple in-process scheduler that waits until the next daily time
    and then launches a stretch session with delay support.

    For a more robust production deployment you would hook the binary
    into Task Scheduler (Windows) or launchd (macOS); this function is
    only for interactive demos.
    """

    cfg = DeskFlexConfig.load(config_path)
    seconds_total = _seconds_until(cfg.daily_time)
    print(
        f"Next stretch session scheduled at {cfg.daily_time.strftime('%H:%M')} "
        f"(in {max(0, seconds_total) // 60} minutes)."
    )

    # Wait until scheduled time
    try:
        import time as time_module
        if seconds_total > 0:
            time_module.sleep(seconds_total)
    except KeyboardInterrupt:
        print("Cancelled before scheduled time.")
        return

    # Loop to handle delays
    while True:
        print("Showing pre-notification...")
        proceed, delayed = run_pre_notification(delay_seconds=0)
        
        if proceed:
            # User clicked Start
            print("Starting stretch session...")
            run_stretch_session(cfg.image_paths or [], session_minutes=cfg.session_minutes)
            break
        
        if delayed:
            # User clicked Delay
            if not _check_snooze_limit():
                print("Maximum delays (3) reached for today. Starting session anyway...")
                run_stretch_session(cfg.image_paths or [], session_minutes=cfg.session_minutes)
                break
            
            _record_snooze()
            remaining = 3 - _snooze_tracker["count"]
            print(f"Session delayed for 30 minutes. ({remaining} delays remaining today)")
            
            # Wait 30 minutes
            try:
                time_module.sleep(1800)  # 30 minutes
            except KeyboardInterrupt:
                print("Cancelled during delay period.")
                break


def main(argv: Optional[list[str]] = None) -> None:
    parser = argparse.ArgumentParser(description="DeskFlex demo application")
    parser.add_argument(
        "--mode",
        choices=["demo", "daily"],
        default="demo",
        help="demo: start a stretch session immediately; daily: wait until configured daily time",
    )
    parser.add_argument(
        "--config",
        help="Optional path to a JSON configuration file overriding defaults.",
    )

    args = parser.parse_args(argv)

    if args.mode == "demo":
        run_demo(args.config)
    else:
        run_daily(args.config)


if __name__ == "__main__":
    main()
