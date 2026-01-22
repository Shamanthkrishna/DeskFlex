"""Quick test to verify the notification window displays correctly."""

from deskflex.ui import run_pre_notification

print("Opening notification window...")
proceed, delayed = run_pre_notification(delay_seconds=120)

print(f"Result: proceed={proceed}, delayed={delayed}")

if proceed:
    print("User clicked Start")
elif delayed:
    print("User clicked Delay")
else:
    print("User closed window")
