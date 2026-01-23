from __future__ import annotations

import itertools
import platform
from dataclasses import dataclass
from pathlib import Path
from typing import Callable, Iterable, List, Optional

import tkinter as tk
from tkinter import ttk

try:  # Optional image support via Pillow
    from PIL import Image, ImageTk  # type: ignore

    PIL_AVAILABLE = True
except Exception:  # pragma: no cover - graceful degradation
    Image = None  # type: ignore
    ImageTk = None  # type: ignore
    PIL_AVAILABLE = False


@dataclass
class StretchAssets:
    image_paths: List[Path]
    session_seconds: int


class PreNotificationWindow:
    """Pre-notification window shown 2 minutes before the stretch session.

    For the demo we implement this as a Tkinter dialog instead of
    OS-native notifications, so it works the same on Windows/macOS.
    """

    def __init__(self, delay_seconds: int = 120) -> None:
        self.delay_seconds = max(1, int(delay_seconds))
        self.proceed: bool = False
        self.delayed: bool = False

        self.root = tk.Tk()
        self.root.title("DeskFlex")
        self.root.geometry("520x320")
        self.root.configure(bg="white")
        self.root.resizable(False, False)
        self.root.overrideredirect(True)  # Remove window decorations for modern look
        
        # Bring window to front
        self.root.attributes("-topmost", True)
        self.root.lift()
        self.root.focus_force()

        # Center the window on screen
        self.root.update_idletasks()
        width = self.root.winfo_width()
        height = self.root.winfo_height()
        x = (self.root.winfo_screenwidth() // 2) - (width // 2)
        y = (self.root.winfo_screenheight() // 2) - (height // 2)
        self.root.geometry(f"{width}x{height}+{x}+{y}")

        self._build_layout()
        
        print(f"DEBUG: Window size: {width}x{height} at position ({x}, {y})")

    def _build_layout(self) -> None:
        # Outer frame with shadow effect
        outer = tk.Frame(self.root, bg="#e0e0e0", padx=2, pady=2)
        outer.pack(fill=tk.BOTH, expand=True)
        
        main = tk.Frame(outer, bg="white", padx=50, pady=45)
        main.pack(fill=tk.BOTH, expand=True)

        # Accent bar at top
        accent = tk.Frame(main, bg="#2ecc71", height=4)
        accent.pack(fill=tk.X, pady=(0, 25))

        # Title
        title = tk.Label(
            main,
            text="Time for a Stretch Break",
            font=("Segoe UI", 22, "bold"),
            bg="white",
            fg="#2c3e50",
        )
        title.pack(pady=(0, 12))

        # Subtitle
        msg = tk.Label(
            main,
            text="Take a moment to refresh and energize",
            font=("Segoe UI", 11),
            bg="white",
            fg="#7f8c8d",
        )
        msg.pack(pady=(0, 35))

        # Buttons container
        btn_container = tk.Frame(main, bg="white")
        btn_container.pack()

        # Start button (primary)
        start_btn = tk.Button(
            btn_container,
            text="Start Now",
            command=self._start_now,
            font=("Segoe UI", 11, "bold"),
            bg="#2ecc71",
            fg="white",
            activebackground="#27ae60",
            activeforeground="white",
            relief=tk.FLAT,
            bd=0,
            padx=35,
            pady=14,
            cursor="hand2",
        )
        start_btn.pack(side=tk.LEFT, padx=8)

        # Delay button (secondary)
        delay_btn = tk.Button(
            btn_container,
            text="Delay 30 min",
            command=self._delay,
            font=("Segoe UI", 11),
            bg="#ecf0f1",
            fg="#2c3e50",
            activebackground="#bdc3c7",
            activeforeground="#2c3e50",
            relief=tk.FLAT,
            bd=0,
            padx=35,
            pady=14,
            cursor="hand2",
        )
        delay_btn.pack(side=tk.LEFT, padx=8)
        
        print("DEBUG: Layout built - buttons should be visible")

    def _start_now(self) -> None:
        self.proceed = True
        self.delayed = False
        self.root.destroy()

    def _delay(self) -> None:
        self.proceed = False
        self.delayed = True
        self.root.destroy()

    def run(self) -> tuple[bool, bool]:
        """Run the notification window.
        
        Returns:
            (proceed, delayed): proceed=True if user wants to start,
                               delayed=True if user wants to delay 30 mins
        """
        print("DEBUG: Starting mainloop...")
        self.root.mainloop()
        print(f"DEBUG: Mainloop ended. proceed={self.proceed}, delayed={self.delayed}")
        return (self.proceed, self.delayed)


class StretchSessionWindow:
    """Fullscreen stretch session for the DeskFlex demo.
    
    This window cannot be closed, minimized, or escaped until the timer
    completes or the user extends the session.
    """

    def __init__(self, assets: StretchAssets, on_complete: Optional[callable] = None) -> None:
        self.assets = assets
        self.on_complete = on_complete
        self.session_extended = False
        self.current_image_index = 0
        self._tk_images: List[object] = []  # Store all loaded images

        self.root = tk.Tk()
        self.root.title("DeskFlex Stretch Break")
        
        # Platform-specific window management
        # On macOS, fullscreen with PIL causes autorelease pool corruption
        # Use zoomed (maximized) state instead
        if platform.system() == "Darwin":  # macOS
            # Don't use fullscreen on macOS - causes crashes with PIL
            self.root.attributes("-topmost", True)
            self.root.configure(bg="white")
            # Maximize the window instead
            self.root.state('zoomed')
        else:  # Windows/Linux
            # Use fullscreen with no decorations
            self.root.overrideredirect(True)
            self.root.attributes("-fullscreen", True)
            self.root.attributes("-topmost", True)
            self.root.configure(bg="white")
        
        # Disable close button
        self.root.protocol("WM_DELETE_WINDOW", lambda: None)
        
        # Disable all keyboard shortcuts that might close or minimize
        self.root.bind("<Alt-F4>", lambda e: "break")
        self.root.bind("<Control-w>", lambda e: "break")
        self.root.bind("<Control-q>", lambda e: "break")
        self.root.bind("<Command-q>", lambda e: "break")  # macOS quit
        self.root.bind("<Command-w>", lambda e: "break")  # macOS close
        self.root.bind("<Escape>", lambda e: "break")

        self._build_layout()
        
        # CRITICAL: On macOS, update the window to finalize geometry before loading images
        # This prevents autorelease pool corruption
        if platform.system() == "Darwin":
            self.root.update_idletasks()
            self.root.update()
        
        self._load_single_image()

        self.remaining_seconds = assets.session_seconds
        self._start_countdown()

    # --- Layout -----------------------------------------------------------------

    def _build_layout(self) -> None:
        # Main container
        main = tk.Frame(self.root, bg="white")
        main.pack(fill=tk.BOTH, expand=True)

        # Top section with title - minimal design
        top_section = tk.Frame(main, bg="white", height=100)
        top_section.pack(fill=tk.X, side=tk.TOP)
        top_section.pack_propagate(False)

        # Accent line
        accent_line = tk.Frame(top_section, bg="#2ecc71", height=3)
        accent_line.pack(fill=tk.X, side=tk.TOP)

        title = tk.Label(
            top_section,
            text="Stretch Break Session",
            font=("Segoe UI", 28),
            bg="white",
            fg="#2c3e50",
        )
        title.pack(expand=True)

        # Image area (center) - with proper background
        image_container = tk.Frame(main, bg="white")
        image_container.pack(fill=tk.BOTH, expand=True, pady=30)

        # Image navigation container
        nav_container = tk.Frame(image_container, bg="white")
        nav_container.pack(expand=True)

        # Left arrow button
        self.left_arrow = tk.Button(
            nav_container,
            text="◀",
            command=self._prev_image,
            font=("Segoe UI", 20),
            bg="#ecf0f1",
            fg="#2c3e50",
            activebackground="#bdc3c7",
            activeforeground="#2c3e50",
            relief=tk.FLAT,
            bd=0,
            padx=15,
            pady=10,
            cursor="hand2",
        )
        self.left_arrow.pack(side=tk.LEFT, padx=20)

        # Image display
        self.image_label = tk.Label(nav_container, bg="white", bd=0)
        self.image_label.pack(side=tk.LEFT)

        # Right arrow button
        self.right_arrow = tk.Button(
            nav_container,
            text="▶",
            command=self._next_image,
            font=("Segoe UI", 20),
            bg="#ecf0f1",
            fg="#2c3e50",
            activebackground="#bdc3c7",
            activeforeground="#2c3e50",
            relief=tk.FLAT,
            bd=0,
            padx=15,
            pady=10,
            cursor="hand2",
        )
        self.right_arrow.pack(side=tk.LEFT, padx=20)

        # Bottom section with timer and button - clean layout
        bottom = tk.Frame(main, bg="white", height=120)
        bottom.pack(fill=tk.X, side=tk.BOTTOM, padx=60, pady=30)
        bottom.pack_propagate(False)

        timer_frame = tk.Frame(bottom, bg="white")
        timer_frame.pack(side=tk.LEFT)

        self.timer_label = tk.Label(
            timer_frame,
            text="03:00",
            font=("Segoe UI", 56),
            fg="#2ecc71",
            bg="white",
        )
        self.timer_label.pack()

        tk.Label(
            timer_frame,
            text="remaining",
            font=("Segoe UI", 11),
            fg="#95a5a6",
            bg="white",
        ).pack()

        # Button container on right
        btn_container = tk.Frame(bottom, bg="white")
        btn_container.pack(side=tk.RIGHT)

        # Extend button (initially hidden)
        self.extend_btn = tk.Button(
            btn_container,
            text="+ Extend 1 min",
            command=self._extend_session,
            font=("Segoe UI", 12, "bold"),
            bg="#3498db",
            fg="white",
            activebackground="#2980b9",
            activeforeground="white",
            relief=tk.FLAT,
            bd=0,
            padx=28,
            pady=14,
            cursor="hand2",
        )
        self.extend_btn.pack(side=tk.RIGHT, padx=(10, 0))
        self.extend_btn.pack_forget()  # Hide initially

        # Demo kill button (for testing only)
        self.kill_btn = tk.Button(
            btn_container,
            text="[DEMO] Close",
            command=self._finish,
            font=("Segoe UI", 9),
            bg="#ecf0f1",
            fg="#7f8c8d",
            activebackground="#bdc3c7",
            activeforeground="#7f8c8d",
            relief=tk.FLAT,
            bd=0,
            padx=20,
            pady=10,
            cursor="hand2",
        )
        self.kill_btn.pack(side=tk.RIGHT)

    # --- Images -----------------------------------------------------------------

    def _load_single_image(self) -> None:
        """Load first image immediately, then load rest in background.
        
        This prevents crashes on macOS by not loading all images at once.
        Images are loaded and can be navigated using arrow buttons.
        The initial image is selected based on the day of the week.
        """
        from datetime import datetime
        
        print(f"DEBUG: Loading images from {len(self.assets.image_paths) if self.assets.image_paths else 0} paths")
        print(f"DEBUG: PIL_AVAILABLE = {PIL_AVAILABLE}")
        
        if not self.assets.image_paths:
            print("DEBUG: No image paths provided")
            self._show_no_image_fallback()
            self.left_arrow.config(state=tk.DISABLED)
            self.right_arrow.config(state=tk.DISABLED)
            return

        # Select initial image based on day of week
        day_index = datetime.now().weekday() % len(self.assets.image_paths)
        self.current_image_index = day_index
        print(f"DEBUG: Selected initial image index: {day_index}")
        
        # Load ONLY the first image immediately
        first_path = self.assets.image_paths[day_index]
        if PIL_AVAILABLE and first_path.exists():
            try:
                img = Image.open(first_path)
                print(f"DEBUG: Opened first image {first_path}, size={img.size}")
                
                # Get screen dimensions
                screen_width = self.root.winfo_screenwidth()
                screen_height = self.root.winfo_screenheight()
                
                # Calculate maximum size
                max_width = int(screen_width * 0.65)
                max_height = int(screen_height * 0.6)
                
                # Get original image dimensions
                img_width, img_height = img.size
                
                # Only resize if image is larger than max dimensions
                if img_width > max_width or img_height > max_height:
                    scale = min(max_width / img_width, max_height / img_height)
                    new_width = int(img_width * scale)
                    new_height = int(img_height * scale)
                    img = img.resize((new_width, new_height), Image.Resampling.LANCZOS)
                    print(f"DEBUG: Resized to {new_width}x{new_height}")
                
                # Convert to Tkinter PhotoImage
                tk_img = ImageTk.PhotoImage(img)
                self._tk_images.append(tk_img)
                print(f"DEBUG: First image loaded successfully")
                
                # Display first image immediately
                self._update_image_display()
                
                # Load remaining images in background
                print("DEBUG: Starting background image loading...")
                self.root.after(100, self._load_remaining_images)
                
            except Exception as e:
                print(f"DEBUG: Error loading first image {first_path}: {e}")
                self._show_no_image_fallback()
        else:
            self._show_no_image_fallback()

    def _load_remaining_images(self) -> None:
        """Load remaining images in background after first image is displayed."""
        from datetime import datetime
        
        day_index = datetime.now().weekday() % len(self.assets.image_paths)
        
        # Get screen dimensions once
        screen_width = self.root.winfo_screenwidth()
        screen_height = self.root.winfo_screenheight()
        max_width = int(screen_width * 0.65)
        max_height = int(screen_height * 0.6)
        
        # Load all other images
        for i, path in enumerate(self.assets.image_paths):
            if i == day_index:
                # Skip the first image we already loaded
                continue
                
            if PIL_AVAILABLE and path.exists():
                try:
                    img = Image.open(path)
                    print(f"DEBUG: Background loading image {i}: {path.name}")
                    
                    img_width, img_height = img.size
                    
                    if img_width > max_width or img_height > max_height:
                        scale = min(max_width / img_width, max_height / img_height)
                        new_width = int(img_width * scale)
                        new_height = int(img_height * scale)
                        img = img.resize((new_width, new_height), Image.Resampling.LANCZOS)
                    
                    tk_img = ImageTk.PhotoImage(img)
                    self._tk_images.append(tk_img)
                    
                except Exception as e:
                    print(f"DEBUG: Error loading image {path}: {e}")
        
        print(f"DEBUG: Background loading complete. Total images: {len(self._tk_images)}")

    def _update_image_display(self) -> None:
        """Update the displayed image based on current index."""
        if self._tk_images:
            print(f"DEBUG: Displaying image {self.current_image_index} of {len(self._tk_images)}")
            self.image_label.config(image=self._tk_images[self.current_image_index], text="")
        else:
            print("DEBUG: No images to display")

    def _next_image(self) -> None:
        """Navigate to next image."""
        if self._tk_images:
            self.current_image_index = (self.current_image_index + 1) % len(self._tk_images)
            self._update_image_display()

    def _prev_image(self) -> None:
        """Navigate to previous image."""
        if self._tk_images:
            self.current_image_index = (self.current_image_index - 1) % len(self._tk_images)
            self._update_image_display
        from datetime import datetime
        
        if not self.assets.image_paths:
            self._show_no_image_fallback()
            return

        # Select image based on day of week
        day_index = datetime.now().weekday() % len(self.assets.image_paths)
        selected_path = self.assets.image_paths[day_index]

        if PIL_AVAILABLE and selected_path.exists():
            try:
                img = Image.open(selected_path)
                
                # Get screen dimensions
                screen_width = self.root.winfo_screenwidth()
                screen_height = self.root.winfo_screenheight()
                
                # Get original image dimensions
                img_width, img_height = img.size
                
                # Calculate maximum size (80% of screen to leave room for header/footer)
                max_width = int(screen_width * 0.8)
                max_height = int(screen_height * 0.65)
                
                # Only resize if image is larger than max dimensions
                if img_width > max_width or img_height > max_height:
                    # Calculate scaling factor while maintaining aspect ratio
                    scale = min(max_width / img_width, max_height / img_height)
                    new_width = int(img_width * scale)
                    new_height = int(img_height * scale)
                    img = img.resize((new_width, new_height), Image.Resampling.LANCZOS)
                
                # Convert to Tkinter PhotoImage
                self._tk_image = ImageTk.PhotoImage(img)
                self.image_label.config(image=self._tk_image, text="")
            except Exception as e:
                print(f"DEBUG: Error loading image: {e}")
                self._show_no_image_fallback()
        else:
            self._show_no_image_fallback()

    def _show_no_image_fallback(self) -> None:
        self.image_label.config(
            text="Stretch images are not available.\nInstall 'Pillow' or check the images folder.",
            font=("Segoe UI", 14),
            fg="#95a5a6",
            bg="white",
        )

    # --- Timer ------------------------------------------------------------------

    def _start_countdown(self) -> None:
        def tick() -> None:
            if self.remaining_seconds <= 0:
                self._finish()
                return

            # Show extend button when 30 seconds remaining (and not already extended)
            if self.remaining_seconds == 30 and not self.session_extended:
                self.extend_btn.pack(side=tk.RIGHT)

            mins, secs = divmod(self.remaining_seconds, 60)
            self.timer_label.config(text=f"{mins:01d}:{secs:02d}")
            self.remaining_seconds -= 1
            self.root.after(1000, tick)

        tick()

    def _extend_session(self) -> None:
        """Extend the session by 1 more minute."""
        self.remaining_seconds += 60
        self.session_extended = True
        self.extend_btn.pack_forget()  # Hide button after extending

    # --- Lifecycle --------------------------------------------------------------

    def _finish(self) -> None:
        if self.on_complete:
            try:
                self.on_complete()
            except Exception:
                pass
        self.root.destroy()

    def run(self) -> None:
        # Run Tkinter mainloop in the current thread
        self.root.mainloop()


def run_stretch_session(image_paths: Iterable[Path], session_minutes: int = 3) -> None:
    """Convenience function to launch a stretch session window.

    Used by the demo entrypoint; could be reused by a scheduler.
    """

    seconds = max(1, int(session_minutes) * 60)
    assets = StretchAssets(image_paths=list(image_paths), session_seconds=seconds)

    window = StretchSessionWindow(assets)
    window.run()


def run_pre_notification(delay_seconds: int = 120) -> tuple[bool, bool]:
    """Show a small pre-notification window and block until it closes.

    Returns:
        (proceed, delayed): proceed=True if user chose to start,
                           delayed=True if user chose to delay 30 mins
    """

    window = PreNotificationWindow(delay_seconds=delay_seconds)
    return window.run()