# DeskFlex Demo - Setup Instructions

## Quick Demo Setup (5 minutes)

This guide helps you run the DeskFlex demo on any Windows PC.

---

## Prerequisites

- Windows 10/11
- Python 3.9 or higher ([Download here](https://www.python.org/downloads/))
  - **Important:** During Python installation, check "Add Python to PATH"

---

## Setup Steps

### 1. Extract the Files
Unzip the DeskFlex folder to your Desktop or any location.

### 2. Install Dependencies
Open PowerShell or Command Prompt in the DeskFlex folder and run:

```bash
pip install -r requirements.txt
```

This installs Pillow (for displaying images). Takes ~30 seconds.

### 3. Run the Demo
Double-click **`DEMO.bat`**

Or run manually:
```bash
python run_deskflex.py --mode demo
```

---

## What You'll See

1. **Notification Window** (white, modern design)
   - Shows "Time for a Stretch Break"
   - Two buttons: "Start" and "Delay 30 min"
   - Click **Start**

2. **Stretch Session Window** (fullscreen)
   - Displays stretch exercise images
   - 3-minute countdown timer
   - Arrow buttons (◀ ▶) to browse different exercises
   - "[DEMO] Close" button to exit

---

## Troubleshooting

**"Python is not recognized"**
- Python is not installed or not in PATH
- Reinstall Python and check "Add Python to PATH"

**"No module named 'PIL'"**
- Run: `pip install Pillow`

**Images not showing**
- Make sure the `images/` folder exists with .jpg/.png files

---

## For Presentation

To demo the full flow:
1. Run `DEMO.bat`
2. Click **Start** on notification
3. Show the stretch session window
4. Use arrow buttons to show different exercises
5. Point out the timer and extend button features
6. Click **[DEMO] Close** to exit

**Note:** The delay feature works in demo mode - if you click "Delay 30 min", it will wait and show the notification again (useful for showing the snooze limit feature).

---

## Files Included

- `run_deskflex.py` - Main entry point
- `deskflex/` - Application code
- `images/` - Stretch exercise images
- `requirements.txt` - Python dependencies
- `DEMO.bat` - One-click demo launcher
- `README.md` - Full project documentation

---

## Next Steps

After the demo, discuss:
- Daily scheduling (3 PM default)
- Centralized configuration
- Deployment strategy (Group Policy/MDM)
- Auto-update mechanism

See `DESIGN_DOCUMENT.md` for full technical details.
