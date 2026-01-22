# DeskFlex – Employee Stretch Break Demo

## Overview
DeskFlex is a lightweight stretch-break application designed to encourage employees to take a short daily stretch break during working hours.

This repository currently contains a **demo implementation** that you can run locally to showcase the basic user experience.

---

## What the Demo Does

- Launches a guided stretch session window using Tkinter
- Shows stretch images from the `images/` folder (if Pillow is installed)
- Runs a 3-minute countdown timer
- Allows the user to close the session when they are done

There are two modes:

1. **Demo mode (immediate)** – starts a stretch session right away
2. **Daily mode (simple scheduler)** – waits until the configured daily time (default: 3:00 PM) and then starts one session

> Note: For a production deployment with background agent behaviour, centralized configuration, and OS-level scheduling, see the detailed design in `DESIGN_DOCUMENT.md`. The code here focuses on an easily demoable version.

---

## Requirements

- Python 3.11+ (3.9+ should also work)
- Windows or macOS
- Optional: `Pillow` (for displaying JPEG stretch images)

Install Pillow (recommended for images):

```bash
pip install pillow
```

---

## How to Run the Demo

From the repository root:

### 1. Immediate demo session

This is the easiest way to show DeskFlex in action during a meeting.

```bash
python run_deskflex.py --mode demo
```

This will:
- Open a stretch session window
- Cycle through images in `images/` (if available)
- Show a 3-minute countdown

Press **Done** or **Esc** to close the window.

### 2. Simple daily schedule

This mode waits until the configured daily time and then shows one session.

```bash
python run_deskflex.py --mode daily
```

By default, the daily time is **15:00 (3:00 PM)**. The console will print when the next session is scheduled.

Press **Ctrl+C** in the terminal to cancel before the session starts.

---

## Optional Configuration

You can override defaults using a JSON file, e.g. `deskflex_config.json` in the repo root:

```json
{
	"daily_time": "15:00",
	"session_minutes": 3,
	"snooze_minutes": 30,
	"max_snoozes_per_day": 3,
	"images": [
		"images/day1.jpg",
		"images/day2.jpg",
		"images/day3.jpg"
	]
}
```

Then run:

```bash
python run_deskflex.py --mode demo --config deskflex_config.json
```

---

## Relationship to the Full Design

The full technical design (central configuration, background agent, auto-updates, OS schedulers, etc.) is documented in `DESIGN_DOCUMENT.md`.

This demo implementation focuses on:
- A realistic stretch session UI
- Correct timings (3 minutes by default)
- Using the actual exercise images created for the project

It is intentionally kept simple so it can be run and demonstrated quickly without extra setup.
