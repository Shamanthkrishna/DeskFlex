# Fit@Tismo Stretch Break – Technical Design Document

**Version:** 1.0  
**Date:** January 19, 2026  
**Language:** Python  
**Target Deployment:** ~100 PCs (Windows + macOS)  
**Platform Support:** Windows 10/11, macOS 12+  

---

## Table of Contents
1. [System Overview](#system-overview)
2. [Architecture](#architecture)
3. [Cross-Platform Strategy](#cross-platform-strategy)
4. [Technology Stack](#technology-stack)
5. [Deployment Strategy](#deployment-strategy)
6. [Configuration Management](#configuration-management)
7. [Application Components](#application-components)
8. [Auto-Update Mechanism](#auto-update-mechanism)
9. [Directory Structure](#directory-structure)
10. [Implementation Details](#implementation-details)
11. [Security Considerations](#security-considerations)
12. [Logging & Monitoring](#logging--monitoring)
13. [Rollout Plan](#rollout-plan)

---

## System Overview

Fit@Tismo is a background wellness application that:
- Runs silently on Windows and macOS workstations
- Detects user activity (keyboard/mouse)
- Displays scheduled stretch break sessions
- Fetches configuration and content remotely
- Self-updates without IT intervention
- Logs usage for analytics

**Key Constraints:** 
- Must support 100+ PCs (mixed Windows/Mac) without manual per-PC configuration or updates
- Single codebase with platform-specific adapters for OS differences

---

## Architecture

### High-Level Architecture

```
┌─────────────────────────────────────────┐
│         Central Server / Cloud          │
│  ┌───────────────────────────────────┐  │
│  │   Configuration Store             │  │
│  │   - config.json (schedule, etc.)  │  │
│  │   - Stretch images                │  │
│  │   - Application updates           │  │
│  └───────────────────────────────────┘  │
└──────────────────┬──────────────────────┘
                   │ HTTPS
                   │ Periodic Fetch
        ┌──────────┴──────────┐
        │                     │
┌───────▼────────┐    ┌──────▼────────┐
│   Client PC 1  │    │  Client PC N  │
│                │    │               │
│  ┌──────────┐  │    │  ┌──────────┐ │
│  │ FitAtTis │  │    │  │ FitAtTis │ │
│  │   Agent  │  │    │  │   Agent  │ │
│  └──────────┘  │    │  └──────────┘ │
│                │    │               │
│  Auto-starts   │    │  Auto-starts  │
│  Runs in BG    │    │  Runs in BG   │
│  Fetches cfg   │    │  Fetches cfg  │
│  Self-updates  │    │  Self-updates │
└────────────────┘    └───────────────┘
```

### Design Principles

1. **Zero-Touch Updates**: Once installed, the app manages its own updates
2. **Centralized Configuration**: Single source of truth for all clients
3. **Graceful Degradation**: Works offline with cached config/images
4. **Minimal Resource Usage**: Low CPU, memory, network footprint
5. **Privacy-First**: No PII collection, local logging only
6. **Platform Agnostic**: Single codebase for Windows and macOS

---

## Cross-Platform Strategy

### Platform Distribution

**Estimated Fleet Composition:**
- Windows PCs: ~70-80%
- macOS: ~20-30%

### Approach

**Single Codebase with Platform Adapters**
- Core logic (scheduler, config manager, UI) is platform-independent
- Platform-specific modules handle OS differences:
  - Auto-start mechanism
  - User activity detection
  - System notifications
  - File paths
  - Update installation

### Platform Detection

```python
import platform
import sys

class Platform:
    @staticmethod
    def is_windows():
        return sys.platform == 'win32'
    
    @staticmethod
    def is_mac():
        return sys.platform == 'darwin'
    
    @staticmethod
    def get_platform():
        if Platform.is_windows():
            return 'windows'
        elif Platform.is_mac():
            return 'macos'
        else:
            return 'unknown'
```

### Key Platform Differences

| Feature | Windows | macOS |
|---------|---------|-------|
| **Auto-start** | Task Scheduler | LaunchAgent (plist) |
| **Notifications** | `win10toast` / Windows Toast | `pync` / macOS Notification Center |
| **Activity Detection** | `GetLastInputInfo` Win32 API | `Quartz` / `CGEventSourceSecondsSinceLastEventType` |
| **App Directory** | `C:\Program Files\FitAtTismo` | `/Applications/FitAtTismo.app` |
| **User Data** | `%APPDATA%\FitAtTismo` | `~/Library/Application Support/FitAtTismo` |
| **Packaging** | PyInstaller → `.exe` | PyInstaller → `.app` bundle |
| **Installer** | MSI / NSIS | `.pkg` / `.dmg` |
| **Deployment** | Group Policy / SCCM | Jamf / Munki / Manual |
| **Updates** | Replace `.exe` | Replace `.app` bundle |

---

## Technology Stack

### Core Technologies

| Component | Technology | Rationale |
|-----------|-----------|-----------|
| **Runtime** | Python 3.11+ | Cross-platform, rich ecosystem |
| **GUI Framework** | Tkinter | Built-in, works on both platforms |
| **Background Service** | Task Scheduler (Win) / LaunchAgent (Mac) | Native auto-start mechanisms |
| **User Activity Detection** | Platform-specific modules | Win32 API (Windows), Quartz (macOS) |
| **HTTP Client** | `requests` | Standard, cross-platform |
| **Config Format** | JSON | Human-readable, widely supported |
| **Packaging** | PyInstaller | Builds for Windows (.exe) and macOS (.app) |
| **Notifications** | `plyer` | Cross-platform notification abstraction |
| **Logging** | Python `logging` module | Built-in, configurable |
| **Auto-Update** | Custom updater module | Platform-aware update installer |

### External Dependencies (bundled in executable)

```
# Cross-platform dependencies
requests==2.31.0
pillow==10.1.0
schedule==1.2.0
plyer==2.1.0              # Cross-platform notifications

# Windows-specific
pywin32==306              # Only on Windows

# macOS-specific  
pyobjc-framework-Cocoa==9.2  # Only on macOS
pyobjc-framework-Quartz==9.2 # Only on macOS
pync==2.0.3               # macOS notifications (alternative)
```

---

## Deployment Strategy

### One-Time Installation (Per PC)

#### Windows Deployment

**Option A: Group Policy / SCCM Deployment (Recommended)**
- Package as MSI installer
- Deploy via Active Directory Group Policy or SCCM
- Installs to `C:\Program Files\FitAtTismo`
- Creates scheduled task to run at user login

**Option B: Manual Initial Install**
- IT admin runs `.msi` or `.exe` installer once per PC
- Installer sets up auto-start and permissions

**Installation Steps (Windows):**
1. Copy executable to `C:\Program Files\FitAtTismo\`
2. Create config directory: `%APPDATA%\FitAtTismo\`
3. Register Windows Task Scheduler entry:
   - Trigger: At user logon
   - Action: Run `FitAtTismo.exe --background`
   - Run whether user is logged in or not: No (user session only)
4. Fetch initial configuration from central server
5. Download initial stretch images

#### macOS Deployment

**Option A: MDM Deployment (Jamf, Munki, Kandji) - Recommended**
- Package as `.pkg` installer
- Deploy via Mobile Device Management (MDM) system
- Installs to `/Applications/FitAtTismo.app`
- Creates LaunchAgent for auto-start

**Option B: Manual Install**
- Provide `.dmg` disk image
- Users drag app to Applications folder
- Installer script creates LaunchAgent

**Installation Steps (macOS):**
1. Copy app bundle to `/Applications/FitAtTismo.app`
2. Create config directory: `~/Library/Application Support/FitAtTismo/`
3. Create LaunchAgent plist: `~/Library/LaunchAgents/com.company.fitatismo.plist`
   - Trigger: At user login
   - Action: Run `/Applications/FitAtTismo.app/Contents/MacOS/FitAtTismo --background`
4. Load LaunchAgent: `launchctl load ~/Library/LaunchAgents/com.company.fitatismo.plist`
5. Fetch initial configuration from central server
6. Download initial stretch images

**macOS Permissions Required:**
- Accessibility permissions for activity detection
- Notification permissions for alerts

### No Reinstallation Required
- After initial deployment, all updates happen automatically
- Configuration changes apply instantly on next fetch cycle
- Content updates (images) download in background

---

## Configuration Management

### Central Configuration Server

**Hosting Options:**
- **Cloud Storage:** AWS S3, Azure Blob Storage, Google Cloud Storage
- **File Server:** Shared network drive (read-only access)
- **Web Server:** Simple HTTPS endpoint serving JSON + images

**Configuration Structure:**
```
https://company.com/fitatismo/
├── config.json          # Main configuration
├── version.json         # Current app version
├── images/
│   ├── stretch_1.png
│   ├── stretch_2.png
│   └── ...
└── updates/
    └── FitAtTismo_v2.0.exe
```

### config.json Schema

```json
{
  "version": "1.0",
  "schedule": {
    "enabled": true,
    "time": "14:30",
    "timezone": "Asia/Kolkata",
    "skip_weekends": true,
    "skip_holidays": []
  },
  "session": {
    "duration_seconds": 180,
    "pre_notification_minutes": 2,
    "snooze_minutes": 15,
    "max_snooze_count": 1
  },
  "activity_check": {
    "enabled": true,
    "idle_threshold_minutes": 10
  },
  "images": {
    "rotation": "daily",
    "urls": [
      "https://company.com/fitatismo/images/stretch_1.png",
      "https://company.com/fitatismo/images/stretch_2.png",
      "https://company.com/fitatismo/images/stretch_3.png"
    ]
  },
  "update": {
    "check_interval_hours": 24,
    "auto_update": true,
    "update_url": "https://company.com/fitatismo/version.json"
  },
  "logging": {
    "level": "INFO",
    "retention_days": 30,
    "upload_logs": false
  },
  "ui": {
    "brand_color": "#0078D4",
    "company_logo": "https://company.com/fitatismo/logo.png",
    "messages": {
      "pre_notification": "Stretch break in 2 minutes. Get ready!",
      "session_title": "Time for Your Daily Stretch",
      "done_button": "Done",
      "snooze_button": "Snooze 15 min"
    }
  }
}
```

### Configuration Fetch Strategy

- **Interval:** Every 6 hours (configurable)
- **Startup:** Always fetch on application start
- **Caching:** Store local copy in `%APPDATA%\FitAtTismo\config.json`
- **Fallback:** Use cached config if server unreachable
- **Validation:** JSON schema validation before applying

---

## Application Components

### 1. Main Application (`fitatismo.py`)

**Responsibilities:**
- Entry point and orchestrator
- Initialize all modules
- Run background scheduler

```python
class FitAtTismoApp:
    def __init__(self):
        self.config_manager = ConfigManager()
        self.activity_monitor = ActivityMonitor()
        self.notification_service = NotificationService()
        self.stretch_session = StretchSession()
        self.updater = AutoUpdater()
        self.logger = LogManager()
    
    def run(self):
        # Start background tasks
        self.config_manager.start_periodic_fetch()
        self.updater.start_update_check()
        self.schedule_stretch_breaks()
        # Keep running
        while True:
            schedule.run_pending()
            time.sleep(60)
```

### 2. Configuration Manager (`config_manager.py`)

**Responsibilities:**
- Fetch remote configuration
- Validate and parse JSON
- Cache locally
- Notify components of config changes

```python
class ConfigManager:
    def fetch_config(self):
        # Download from central server
        # Validate schema
        # Save to local cache
        # Return config dict
        
    def get_config(self, key, default=None):
        # Return config value with fallback
        
    def start_periodic_fetch(self):
        # Schedule periodic config refresh
```

### 3. Activity Monitor (`activity_monitor.py`)

**Responsibilities:**
- Detect keyboard/mouse input using Win32 API
- Track idle time
- Determine if user is active

```python
class ActivityMonitor:
    def get_idle_time_minutes(self):
        # Use GetLastInputInfo from user32.dll
        # Calculate idle duration
        
    def is_user_active(self, threshold_minutes=10):
        # Return True if user active within threshold
```

### 4. Notification Service (`notification_service.py`)

**Responsibilities:**
- Display Windows 10/11 notifications
- Handle user responses (OK/Snooze)

```python
class NotificationService:
    def show_pre_notification(self, callback):
        # Display 2-minute warning
        # Register callback for button clicks
```

### 5. Stretch Session UI (`stretch_session.py`)

**Responsibilities:**
- Fullscreen Tkinter window
- Display stretch images
- Show countdown timer
- Handle Done/Snooze buttons

```python
class StretchSession:
    def show(self, images, duration_seconds):
        # Create fullscreen Tkinter window
        # Load and display images
        # Show timer
        # Handle button clicks
```

### 6. Auto Updater (`auto_updater.py`)

**Responsibilities:**
- Check for new versions
- Download updates
- Replace executable and restart

```python
class AutoUpdater:
    def check_for_updates(self):
        # Fetch version.json
        # Compare with current version
        
    def download_and_install(self, update_url):
        # Download new executable
        # Verify checksum
        # Replace current exe
        # Schedule restart
```

### 7. Log Manager (`log_manager.py`)

**Responsibilities:**
- Structured logging
- Log rotation
- Optional log aggregation

```python
class LogManager:
    def log_event(self, event_type, data):
        # Log to local file
        # Format: timestamp, event, user, machine, data
        
    def cleanup_old_logs(self):
        # Delete logs older than retention period
```

---

## Auto-Update Mechanism

### Update Flow

```
┌─────────────────┐
│  Check Version  │  Every 24h or on startup
└────────┬────────┘
         │
         ▼
   ┌─────────────┐
   │ New version?│
   └──┬──────┬───┘
      │ No   │ Yes
      │      │
      │      ▼
      │  ┌──────────────────┐
      │  │ Download new exe │
      │  └────────┬─────────┘
      │           │
      │           ▼
      │  ┌──────────────────┐
      │  │  Verify checksum │
      │  └────────┬─────────┘
      │           │
      │           ▼
      │  ┌──────────────────┐
      │  │ Schedule install │
      │  │ (after hours or  │
      │  │  user idle)      │
      │  └────────┬─────────┘
      │           │
      │           ▼
      │  ┌──────────────────┐
      │  │ Replace exe      │
      │  │ Restart app      │
      │  └────────┬─────────┘
      │           │
      └───────────┴─────────
              Continue
```

### version.json Format

```json
{
  "current_version": "2.0.1",
  "release_date": "2026-01-19",
  "downloads": {
    "windows": {
      "url": "https://company.com/fitatismo/updates/FitAtTismo_v2.0.1.exe",
      "checksum_sha256": "abc123..."
    },
    "macos": {
      "url": "https://company.com/fitatismo/updates/FitAtTismo_v2.0.1.dmg",
      "checksum_sha256": "def456..."
    }
  },
  "mandatory": false,
  "release_notes": "Bug fixes and performance improvements"
}
```

### Update Safety

- **Atomic Replacement:** Download to temp, verify, then replace
- **Rollback:** Keep previous version as `.old` backup
- **Staged Rollout:** Update 10% of fleet, monitor, then 100%
- **Kill Switch:** Emergency disable via config flag

---

## Directory Structure

### Installation Directory

**Windows:**
```
C:\Program Files\FitAtTismo\
├── FitAtTismo.exe          # Main executable (PyInstaller bundle)
├── FitAtTismo.exe.old      # Backup for rollback
└── LICENSE.txt
```

**macOS:**
```
/Applications/FitAtTismo.app/
├── Contents/
│   ├── MacOS/
│   │   └── FitAtTismo      # Main executable
│   ├── Resources/
│   │   ├── icon.icns
│   │   └── LICENSE.txt
│   └── Info.plist          # App metadata
└── FitAtTismo.app.backup/  # Backup for rollback
```

### User Data Directory

**Windows:**
```
%APPDATA%\FitAtTismo\
├── config.json             # Cached configuration
├── images\                 # Downloaded stretch images
│   ├── stretch_1.png
│   ├── stretch_2.png
│   └── stretch_3.png
├── logs\
│   ├── app_2026-01-19.log
│   ├── app_2026-01-18.log
│   └── events.jsonl        # Structured event log
└── state.json              # App state (last run, snooze count, etc.)
```

**macOS:**
```
~/Library/Application Support/FitAtTismo/
├── config.json             # Cached configuration
├── images/                 # Downloaded stretch images
│   ├── stretch_1.png
│   ├── stretch_2.png
│   └── stretch_3.png
├── logs/
│   ├── app_2026-01-19.log
│   ├── app_2026-01-18.log
│   └── events.jsonl        # Structured event log
└── state.json              # App state (last run, snooze count, etc.)
```

---

## Implementation Details

### 1. User Activity Detection (Cross-Platform)

**Windows Implementation:**
```python
import ctypes
from ctypes import Structure, windll, c_uint, sizeof, byref

class LASTINPUTINFO(Structure):
    _fields_ = [
        ('cbSize', c_uint),
        ('dwTime', c_uint),
    ]

def get_idle_time_seconds_windows():
    lastInputInfo = LASTINPUTINFO()
    lastInputInfo.cbSize = sizeof(lastInputInfo)
    windll.user32.GetLastInputInfo(byref(lastInputInfo))
    millis = windll.kernel32.GetTickCount() - lastInputInfo.dwTime
    return millis / 1000.0
```

**macOS Implementation:**
```python
from Quartz import CGEventSourceSecondsSinceLastEventType, kCGEventSourceStateHIDSystemState
from Quartz import kCGAnyInputEventType

def get_idle_time_seconds_mac():
    return CGEventSourceSecondsSinceLastEventType(
        kCGEventSourceStateHIDSystemState,
        kCGAnyInputEventType
    )
```

**Cross-Platform Wrapper:**
```python
import platform

class ActivityMonitor:
    def __init__(self):
        self.platform = platform.system()
    
    def get_idle_time_seconds(self):
        if self.platform == 'Windows':
            return get_idle_time_seconds_windows()
        elif self.platform == 'Darwin':  # macOS
            return get_idle_time_seconds_mac()
        else:
            raise NotImplementedError(f"Platform {self.platform} not supported")
    
    def is_user_active(self, threshold_minutes=10):
        idle_seconds = self.get_idle_time_seconds()
        return idle_seconds < (threshold_minutes * 60)
```

### 2. System Notifications (Cross-Platform)

**Using plyer (Recommended - Cross-platform):**
```python
from plyer import notification

def show_notification(title, message, timeout=10):
    notification.notify(
        title=title,
        message=message,
        app_name='FitAtTismo',
        timeout=timeout
    )
```

**Alternative: Platform-Specific Implementations**

**Windows (win10toast):**
```python
from win10toast import ToastNotifier

def show_notification_windows(title, message, callback=None):
    toaster = ToastNotifier()
    toaster.show_toast(
        title,
        message,
        duration=10,
        threaded=True,
        callback_on_click=callback
    )
```

**macOS (pync):**
```python
import pync

def show_notification_mac(title, message):
    pync.notify(
        message,
        title=title,
        appIcon='https://company.com/fitatismo/icon.png',
        sound='default'
    )
```

### 3. Fullscreen Stretch Session (Tkinter)

```python
import tkinter as tk
from PIL import Image, ImageTk

class StretchSession:
    def show(self, image_paths, duration):
        root = tk.Tk()
        root.attributes('-fullscreen', True)
        root.attributes('-topmost', True)
        
        # Load and display image
        img = Image.open(image_paths[0])
        photo = ImageTk.PhotoImage(img)
        label = tk.Label(root, image=photo)
        label.pack()
        
        # Timer label
        timer_label = tk.Label(root, text=f"{duration}s", font=("Arial", 48))
        timer_label.pack()
        
        # Buttons
        btn_frame = tk.Frame(root)
        tk.Button(btn_frame, text="Done", command=root.destroy).pack(side=tk.LEFT)
        tk.Button(btn_frame, text="Snooze", command=self.snooze).pack(side=tk.LEFT)
        btn_frame.pack()
        
        # Countdown timer
        self.countdown(root, timer_label, duration)
        
        root.mainloop()
```

### 4. Configuration Fetch with Retry

```python
import requests
import json

class ConfigManager:
    def fetch_config(self, url, timeout=10, retries=3):
        for attempt in range(retries):
            try:
                response = requests.get(url, timeout=timeout)
                response.raise_for_status()
                config = response.json()
                # Validate schema
                self.validate_config(config)
                # Save to cache
                self.save_cache(config)
                return config
            except Exception as e:
                logging.warning(f"Config fetch attempt {attempt+1} failed: {e}")
                if attempt == retries - 1:
                    # Load from cache
                    return self.load_cache()
        return self.load_cache()
```

### 5. Auto-Update Process

```python
import os
import sys
import hashlib
import subprocess

class AutoUpdater:
    def install_update(self, exe_path, checksum):
        # Verify checksum
        if not self.verify_checksum(exe_path, checksum):
            raise Exception("Checksum mismatch")
        
        # Get current exe path
        current_exe = sys.executable
        backup_exe = current_exe + ".old"
        
        # Backup current version
        os.rename(current_exe, backup_exe)
        
        # Move new version
        os.rename(exe_path, current_exe)
        
        # Restart application
        subprocess.Popen([current_exe, "--background"])
        sys.exit(0)
```

---

## Security Considerations

### 1. Network Security
- **HTTPS Only:** All remote fetches over HTTPS
- **Certificate Validation:** Verify SSL certificates
- **URL Whitelist:** Only fetch from approved domains

### 2. Code Integrity
- **Signed Executables:** Code-sign the .exe with company certificate
- **Checksum Verification:** SHA-256 for all downloads
- **No Remote Code Execution:** Only JSON config, no dynamic code

### 3. Privacy
- **Local-Only Logs:** No automatic upload of logs
- **No PII:** Never collect usernames, passwords, file names
- **Minimal Telemetry:** Only app version, OS version (if enabled)

### 4. Permissions
- **User-Level Only:** No admin rights required
- **Read-Only Config:** Clients cannot write to central config
- **Sandboxed:** No access to system files or registry

---

## Logging & Monitoring

### Event Types Logged

```json
{
  "timestamp": "2026-01-19T14:30:00Z",
  "event": "stretch_session_completed",
  "user": "PC-123",
  "data": {
    "duration_seconds": 180,
    "snoozed": false,
    "completed": true
  }
}
```

**Logged Events:**
- `app_started`
- `app_stopped`
- `config_fetched`
- `config_fetch_failed`
- `user_active_check`
- `user_inactive_skip`
- `pre_notification_shown`
- `pre_notification_snoozed`
- `stretch_session_started`
- `stretch_session_completed`
- `stretch_session_snoozed`
- `update_available`
- `update_installed`

### Log Aggregation (Optional)

- IT can periodically collect logs from `%APPDATA%\FitAtTismo\logs\events.jsonl`
- Use script to aggregate from all PCs
- Analyze adoption, compliance, snooze patterns

---

## Rollout Plan

### Phase 1: Development & Testing (Week 1-2)
- [ ] Implement core components with cross-platform support
- [ ] Set up central configuration server
- [ ] Package with PyInstaller for Windows (.exe) and macOS (.app)
- [ ] Test on 3-5 pilot PCs (2 Windows, 2 Mac, 1 mixed environment)

### Phase 2: Pilot Deployment (Week 3)
- [ ] Deploy to 10 PCs (mix of Windows and macOS, different departments)
- [ ] Monitor logs for errors on both platforms
- [ ] Gather user feedback from both platforms
- [ ] Test configuration changes remotely
- [ ] Verify permissions on macOS (Accessibility, Notifications)

### Phase 3: Gradual Rollout (Week 4-5)
- [ ] Deploy to 50% of fleet (~50 PCs, maintaining Windows/Mac ratio)
- [ ] Monitor performance and stability on both platforms
- [ ] Adjust configuration based on feedback
- [ ] Document any platform-specific issues

### Phase 4: Full Deployment (Week 6)
- [ ] Deploy to remaining 50 PCs
- [ ] Enable full monitoring
- [ ] Document admin procedures for both platforms

### Phase 5: Maintenance
- [ ] Weekly config review
- [ ] Monthly log analysis (aggregate from Windows and Mac)
- [ ] Quarterly content refresh (new stretch images)
- [ ] As-needed updates via auto-update (both platforms simultaneously)

---

## Future Enhancements

### Potential Features
- **Multi-Language Support:** Config-driven UI text translations
- **Advanced Scheduling:** Multiple sessions per day, per-user overrides
- **Analytics Dashboard:** Web UI for IT to view adoption metrics
- **Accessibility:** Screen reader support, high contrast mode
- **Mobile Companion:** Optional phone app for reminders
- **Gamification:** Streak tracking, badges (opt-in)

### Scalability
- Current design supports up to 1000+ PCs with simple file server
- For >1000 PCs, consider:
  - CDN for image/update distribution
  - Database-backed configuration
  - Load balancer for config API

---

## Admin Procedures

### Change Stretch Schedule
1. Edit `config.json` on central server
2. Update `"schedule"."time"` field
3. Save file
4. Within 6 hours, all clients will fetch new config

### Add New Stretch Images
1. Upload images to `images/` folder on server
2. Update `config.json` → `"images"."urls"` array
3. Clients download on next session

### Deploy New Version
**For Both Platforms:**
1. Build executables for Windows and macOS with PyInstaller
2. Generate SHA-256 checksums for both
3. Upload to `updates/` folder:
   - `FitAtTismo_v2.0.1.exe` (Windows)
   - `FitAtTismo_v2.0.1.dmg` (macOS)
4. Update `version.json` with both platform checksums
5. Clients auto-update within 24 hours based on their platform

### Emergency Disable
1. Edit `config.json` → `"schedule"."enabled": false`
2. All clients stop triggering sessions within 6 hours

### View Usage Logs
**Windows:**
1. Run PowerShell script to collect `events.jsonl` from `%APPDATA%\FitAtTismo\logs\`
2. Import into Excel/Power BI for analysis

**macOS:**
1. Run shell script to collect `events.jsonl` from `~/Library/Application Support/FitAtTismo/logs/`
2. Import into Excel/Power BI for analysis

**Combined Analysis:**
- Aggregate logs from both platforms into single dataset
- Analyze by platform, department, or company-wide

---

## Appendix

### A. Build Scripts

**Windows Build (build_windows.bat):**
```batch
# build_windows.bat
pyinstaller --onefile ^
    --windowed ^
    --name FitAtTismo ^
    --icon icon.ico ^
    --add-data "LICENSE.txt;." ^
    fitatismo.py

# Sign the executable (optional)
signtool sign /f company_cert.pfx /p password /t http://timestamp.digicert.com dist\FitAtTismo.exe
```

**macOS Build (build_macos.sh):**
```bash
#!/bin/bash
# build_macos.sh

# Build .app bundle
pyinstaller --onefile \
    --windowed \
    --name FitAtTismo \
    --icon icon.icns \
    --add-data "LICENSE.txt:." \
    --osx-bundle-identifier com.company.fitatismo \
    fitatismo.py

# Sign the app (optional, requires Apple Developer cert)
codesign --deep --force --verify --verbose \
    --sign "Developer ID Application: Company Name" \
    dist/FitAtTismo.app

# Create DMG installer
hdiutil create -volname "FitAtTismo" \
    -srcfolder dist/FitAtTismo.app \
    -ov -format UDZO \
    dist/FitAtTismo_v1.0.dmg
```

**Cross-Platform Build Script (build_all.py):**
```python
import os
import platform
import subprocess
import hashlib

def build_for_platform():
    current_platform = platform.system()
    
    if current_platform == 'Windows':
        subprocess.run(['build_windows.bat'], check=True)
        exe_path = 'dist/FitAtTismo.exe'
        return exe_path
    elif current_platform == 'Darwin':  # macOS
        subprocess.run(['bash', 'build_macos.sh'], check=True)
        dmg_path = 'dist/FitAtTismo_v1.0.dmg'
        return dmg_path
    else:
        raise Exception(f"Unsupported platform: {current_platform}")

def calculate_checksum(file_path):
    sha256_hash = hashlib.sha256()
    with open(file_path, "rb") as f:
        for byte_block in iter(lambda: f.read(4096), b""):
            sha256_hash.update(byte_block)
    return sha256_hash.hexdigest()

if __name__ == '__main__':
    built_file = build_for_platform()
    checksum = calculate_checksum(built_file)
    print(f"Built: {built_file}")
    print(f"SHA-256: {checksum}")
```

### B. Auto-Start Configuration

**Windows - Task Scheduler XML Template:**

```xml
<?xml version="1.0" encoding="UTF-16"?>
<Task version="1.2">
  <Triggers>
    <LogonTrigger>
      <Enabled>true</Enabled>
    </LogonTrigger>
  </Triggers>
  <Actions>
    <Exec>
      <Command>C:\Program Files\FitAtTismo\FitAtTismo.exe</Command>
      <Arguments>--background</Arguments>
    </Exec>
  </Actions>
  <Settings>
    <MultipleInstancesPolicy>IgnoreNew</MultipleInstancesPolicy>
    <DisallowStartIfOnBatteries>false</DisallowStartIfOnBatteries>
    <StopIfGoingOnBatteries>false</StopIfGoingOnBatteries>
    <AllowHardTerminate>true</AllowHardTerminate>
    <StartWhenAvailable>false</StartWhenAvailable>
    <RunOnlyIfNetworkAvailable>false</RunOnlyIfNetworkAvailable>
    <RunOnlyIfIdle>false</RunOnlyIfIdle>
    <WakeToRun>false</WakeToRun>
    <ExecutionTimeLimit>PT0S</ExecutionTimeLimit>
    <Priority>7</Priority>
  </Settings>
</Task>
```

**macOS - LaunchAgent plist Template:**

```xml
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0">
<dict>
    <key>Label</key>
    <string>com.company.fitatismo</string>
    
    <key>ProgramArguments</key>
    <array>
        <string>/Applications/FitAtTismo.app/Contents/MacOS/FitAtTismo</string>
        <string>--background</string>
    </array>
    
    <key>RunAtLoad</key>
    <true/>
    
    <key>KeepAlive</key>
    <false/>
    
    <key>StandardOutPath</key>
    <string>/tmp/fitatismo.log</string>
    
    <key>StandardErrorPath</key>
    <string>/tmp/fitatismo.error.log</string>
</dict>
</plist>
```

**Installation location:** `~/Library/LaunchAgents/com.company.fitatismo.plist`

**Load the LaunchAgent:**
```bash
launchctl load ~/Library/LaunchAgents/com.company.fitatismo.plist
```

**Unload (if needed):**
```bash
launchctl unload ~/Library/LaunchAgents/com.company.fitatismo.plist
```

### C. Installer Options

**Windows Installer (NSIS or WiX):**

Use NSIS or WiX Toolset to create MSI installer that:
1. Copies executable to Program Files
2. Creates scheduled task
3. Creates shortcuts (optional)
4. Fetches initial config
5. Sets up uninstaller

**macOS Installer (pkgbuild):**

Create a `.pkg` installer that:
1. Copies app bundle to /Applications
2. Creates LaunchAgent plist in ~/Library/LaunchAgents/
3. Loads the LaunchAgent
4. Creates Application Support directory
5. Fetches initial config
6. Prompts for Accessibility and Notification permissions

**macOS Installer Script (postinstall):**
```bash
#!/bin/bash
# postinstall script for pkg

USER_HOME=$(eval echo ~$USER)
LAUNCH_AGENT_DIR="$USER_HOME/Library/LaunchAgents"
APP_SUPPORT_DIR="$USER_HOME/Library/Application Support/FitAtTismo"

# Create directories
mkdir -p "$LAUNCH_AGENT_DIR"
mkdir -p "$APP_SUPPORT_DIR"

# Copy LaunchAgent plist
cp /Applications/FitAtTismo.app/Contents/Resources/com.company.fitatismo.plist "$LAUNCH_AGENT_DIR/"

# Set permissions
chmod 644 "$LAUNCH_AGENT_DIR/com.company.fitatismo.plist"

# Load LaunchAgent
launchctl load "$LAUNCH_AGENT_DIR/com.company.fitatismo.plist"

exit 0
```

---

## Summary

This design enables:
- ✅ **Cross-platform support** for Windows and macOS with single codebase
- ✅ **Zero-touch updates** after initial installation on both platforms
- ✅ **Centralized configuration** for all 100+ PCs (mixed environment)
- ✅ **No per-PC maintenance** required regardless of platform
- ✅ **Self-healing** via config caching and retries
- ✅ **Scalable** to 1000+ PCs with minimal infrastructure
- ✅ **Privacy-safe** with local-only logging
- ✅ **Resilient** to network outages
- ✅ **Platform-agnostic** deployment and management

**Next Steps:**
1. Review and approve design
2. Set up central configuration server (AWS S3 / Azure Blob / File share)
3. Determine Windows/Mac ratio in your fleet
4. Begin Phase 1 implementation with cross-platform testing
5. Prepare pilot deployment checklist for both platforms
6. Document macOS permission requirements for IT team

