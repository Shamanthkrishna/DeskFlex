# DeskFlex Demo - macOS Setup Guide

## Quick Demo Setup on macBook (5 minutes)

---

## Step 1: Transfer Files to macBook

### Option A: Using AirDrop (Easiest)
1. On your Windows PC: Compress the DeskFlex folder to a .zip file
2. On macBook: Enable AirDrop (Finder → Go → AirDrop)
3. Drag the .zip file from Windows to the macBook in AirDrop
4. On macBook: The file will appear in Downloads folder
5. Double-click the .zip to extract it

### Option B: Using USB Drive
1. Copy the entire DeskFlex folder to a USB drive
2. Insert USB into macBook
3. Copy folder to Desktop or Documents

### Option C: Using Cloud (Google Drive/OneDrive/Dropbox)
1. Upload DeskFlex folder to cloud
2. On macBook: Download from cloud
3. Extract if needed

---

## Step 2: Open Terminal on macBook

**Method 1 (Spotlight):**
1. Press `Command + Space` (⌘ + Space)
2. Type "Terminal"
3. Press Enter

**Method 2 (Launchpad):**
1. Press F4 or swipe up with 4 fingers
2. Type "Terminal"
3. Click Terminal

---

## Step 3: Navigate to DeskFlex Folder

In Terminal, type:
```bash
cd ~/Desktop/FitAtTismo
```

Or if you saved it elsewhere:
```bash
cd ~/Downloads/FitAtTismo
```

**Tip:** You can also drag the folder from Finder into Terminal after typing `cd ` (with a space)

---

## Step 4: Install Python (if needed)

Check if Python is installed:
```bash
python3 --version
```

If not installed, install via Homebrew:
```bash
# Install Homebrew first (if needed)
/bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"

# Install Python
brew install python
```

---

## Step 5: Install Dependencies

In Terminal (inside the DeskFlex folder):
```bash
pip3 install -r requirements.txt
```

---

## Step 6: Make Demo Script Executable

```bash
chmod +x demo.sh
```

---

## Step 7: Run the Demo

### Option A: Using the script (Recommended)
```bash
./demo.sh
```

### Option B: Manually
```bash
python3 run_deskflex.py --mode demo
```

---

## What You'll See

1. **Notification Window**
   - Modern white window centered on screen
   - "Time for a Stretch Break" message
   - Two buttons: "Start" and "Delay 30 min"
   - Click **Start**

2. **Stretch Session Window**
   - Fullscreen display
   - Exercise images with navigation arrows
   - 3-minute countdown timer
   - Click **[DEMO] Close** to exit

---

## macOS Keyboard Shortcuts You'll Need

- `Command + Space` - Open Spotlight search
- `Command + Tab` - Switch between apps
- `Command + Q` - Quit current app
- `Command + W` - Close current window

---

## Troubleshooting

**"Permission denied" error**
```bash
chmod +x demo.sh
```

**"python3: command not found"**
- Python not installed, follow Step 4

**"No module named 'PIL'"**
```bash
pip3 install Pillow
```

**Window doesn't appear**
- Check System Preferences → Security & Privacy → Allow apps to control computer
- Grant Terminal accessibility permissions if prompted

---

## Quick Demo Checklist

Before the meeting:
- [ ] Transfer DeskFlex folder to macBook Desktop
- [ ] Open Terminal
- [ ] Run `cd ~/Desktop/FitAtTismo`
- [ ] Run `pip3 install -r requirements.txt`
- [ ] Run `chmod +x demo.sh`
- [ ] Test: `./demo.sh` → Click Start → Verify it works

During the meeting:
- [ ] Open Terminal
- [ ] Run `./demo.sh`
- [ ] Click "Start" on notification
- [ ] Show stretch session and arrow navigation
- [ ] Click "[DEMO] Close" to exit

---

## Alternative: Simple Double-Click Method

If Terminal feels too technical, you can make it run with a double-click:

1. Right-click `demo.sh` → Get Info
2. Under "Open with" → Select "Terminal" → Change All
3. Now you can double-click `demo.sh` to run

---

## Need Help During Demo?

If something goes wrong:
1. Press `Command + Q` to quit any stuck windows
2. Open Terminal fresh
3. Run: `python3 run_deskflex.py --mode demo`

---

## After the Demo

Files are safe to delete from macBook or keep for future demos.
All code is also on GitHub: https://github.com/Shamanthkrishna/DeskFlex.git
