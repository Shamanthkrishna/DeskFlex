# Fit@Tismo Stretch Break

## Overview
Fit@Tismo Stretch Break is a lightweight background application designed to encourage employees to take a short daily stretch break during working hours.

The application runs silently in the background and displays a guided stretch session only when the user is actively logged in and working.

---

## Purpose
- Promote daily stretching and physical well-being
- Reduce prolonged sedentary work
- Encourage healthy work habits in a non-intrusive manner

---

## Key Characteristics
- No visible UI or tray icon
- Runs as a background agent
- Uses native system notifications
- Triggers only when the user is active
- Privacy-safe (no camera, audio, or personal tracking)

---

## Application Workflow

### 1. User Activity Detection
The application checks:
- Whether a user session is active
- Whether recent keyboard or mouse activity is detected

If the user is inactive, the stretch session is skipped and logged.

---

### 2. Pre-Notification
Two minutes before the scheduled stretch time, a system notification is displayed with:
- **OK**
- **Snooze (limited)**

This allows the user to prepare or defer once if required.

---

### 3. Stretch Session Display
At the scheduled time:
- A fullscreen stretch session is displayed
- Stretching Exercise images provides guidance
- A timer indicates session progress

The session remains visible for a few minutes to allow the user to complete the stretches.

---

### 4. User Controls
- **Done** – Close the session after completing the stretches
- **Snooze** – Postpone the session for a limited time

Permanent muting or disabling is not provided.

---

### 5. Content Rotation
- Exercise images are stored locally
- Different images are displayed on different days
- Content can be updated without reinstalling the application

---

## Logging
The application records:
- User active/inactive status
- Notification responses
- Snooze usage
- Stretch session completion or skip

Logs are stored locally for monitoring and analysis.

---

## Configuration & Updates
- Scheduling, duration, and behavior are configuration-driven
- Stretch images and schedules can be updated independently
- No code changes or reinstallation required for content updates

---

## Summary
Fit@Tismo Stretch Break provides a respectful, configurable, and privacy-safe way to promote daily stretch breaks while minimizing disruption to work.
