# ================= CONFIG =================
$IdleThresholdMinutes = 5
$ImagesFolder = "$PSScriptRoot\images"
$NotificationWaitSeconds = 60

# ========== COMMON FUNCTIONS ==========

function Is-ScreenUnlocked {
    Add-Type @"
using System;
using System.Runtime.InteropServices;
public class DesktopCheck {
    [DllImport("user32.dll")]
    public static extern IntPtr OpenInputDesktop(
        uint dwFlags, bool fInherit, uint dwDesiredAccess);
}
"@ -ErrorAction SilentlyContinue

    return ([DesktopCheck]::OpenInputDesktop(0, $false, 0x100) -ne [IntPtr]::Zero)
}

function Is-UserActive {
    Add-Type @"
using System;
using System.Runtime.InteropServices;

public static class IdleCheck {
    [StructLayout(LayoutKind.Sequential)]
    public struct LASTINPUTINFO {
        public uint cbSize;
        public uint dwTime;
    }

    [DllImport("user32.dll")]
    public static extern bool GetLastInputInfo(ref LASTINPUTINFO plii);

    public static uint GetIdleMs() {
        LASTINPUTINFO lii = new LASTINPUTINFO();
        lii.cbSize = (uint)System.Runtime.InteropServices.Marshal.SizeOf(typeof(LASTINPUTINFO));
        GetLastInputInfo(ref lii);
        return (uint)Environment.TickCount - lii.dwTime;
    }
}
"@ -ErrorAction SilentlyContinue

    return (([IdleCheck]::GetIdleMs() / 60000) -le $IdleThresholdMinutes)
}

# ========== INITIAL GATE ==========
if (-not (Is-ScreenUnlocked)) { exit }
if (-not (Is-UserActive))     { exit }

# ========== SHOW NOTIFICATION ==========
msg.exe * "Time to stretch. Stretch starts in 1 minute. Click on the image and tap Esc to close the image."

# ========== WAIT ==========
Start-Sleep -Seconds $NotificationWaitSeconds

# ========== RE-CHECK BEFORE POPUP ==========
if (-not (Is-ScreenUnlocked)) { exit }
if (-not (Is-UserActive))     { exit }

# ========== IMAGE ROTATION ==========
if (-not (Test-Path $ImagesFolder)) { exit }

$images = Get-ChildItem $ImagesFolder -File |
          Where-Object { $_.Extension -match 'jpg|png|jpeg' } |
          Sort-Object Name

if ($images.Count -eq 0) { exit }

$imagePath = $images[(Get-Date).DayOfYear % $images.Count].FullName

# ========== SHOW IMAGE ==========
Add-Type -AssemblyName PresentationFramework

$window = New-Object Windows.Window
$window.WindowStyle = 'None'
$window.WindowState = 'Maximized'
$window.Topmost = $true
$window.Background = 'Black'
$window.Title = "Time to Stretch"

$image = New-Object Windows.Controls.Image
$image.Source  = [Windows.Media.Imaging.BitmapImage]::new([Uri]$imagePath)
$image.Stretch = 'Uniform'

$window.Content = $image
$window.Add_KeyDown({ if ($_.Key -eq 'Escape') { $window.Close() } })
$window.ShowDialog()
