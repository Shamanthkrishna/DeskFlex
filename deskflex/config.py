from __future__ import annotations

import json
import os
from dataclasses import dataclass
from datetime import time
from pathlib import Path
from typing import List


ROOT_DIR = Path(__file__).resolve().parents[1]
IMAGES_DIR = ROOT_DIR / "images"


@dataclass
class DeskFlexConfig:
    """Runtime configuration for the DeskFlex demo.

    For the demo we keep configuration local and simple, but the
    structure mirrors what a centralized config could provide.
    """

    daily_time: time = time(hour=15, minute=0)  # 3:00 PM
    session_minutes: int = 3
    snooze_minutes: int = 30
    max_snoozes_per_day: int = 3
    image_paths: List[Path] | None = None

    @classmethod
    def load(cls, path: os.PathLike | str | None = None) -> "DeskFlexConfig":
        """Load configuration from JSON if present, otherwise use defaults.

        The JSON structure is expected to use keys:
        - daily_time: "HH:MM" (24h)
        - session_minutes: int
        - snooze_minutes: int
        - max_snoozes_per_day: int
        - images: ["relative/path1.jpg", ...]
        """

        default = cls()

        if path is None:
            path = ROOT_DIR / "deskflex_config.json"
        else:
            path = Path(path)

        if not path.exists():
            return cls._with_default_images(default)

        try:
            data = json.loads(path.read_text(encoding="utf-8"))
        except Exception:
            # Fall back to defaults on any parse error
            return cls._with_default_images(default)

        # Parse daily_time if present
        daily_time_str = data.get("daily_time")
        if isinstance(daily_time_str, str):
            try:
                hour_str, minute_str = daily_time_str.split(":", 1)
                default.daily_time = time(hour=int(hour_str), minute=int(minute_str))
            except Exception:
                pass

        default.session_minutes = int(data.get("session_minutes", default.session_minutes))
        default.snooze_minutes = int(data.get("snooze_minutes", default.snooze_minutes))
        default.max_snoozes_per_day = int(data.get("max_snoozes_per_day", default.max_snoozes_per_day))

        images = data.get("images")
        if isinstance(images, list) and images:
            default.image_paths = [ROOT_DIR / str(p) for p in images]
        else:
            default = cls._with_default_images(default)

        return default

    @staticmethod
    def _with_default_images(cfg: "DeskFlexConfig") -> "DeskFlexConfig":
        """Attach default demo images if they exist."""

        # Dynamically find all image files in the images directory
        if IMAGES_DIR.exists():
            # Look for common image extensions
            image_extensions = ['.jpg', '.jpeg', '.png', '.gif', '.bmp']
            image_files = []
            
            for ext in image_extensions:
                image_files.extend(IMAGES_DIR.glob(f'*{ext}'))
                image_files.extend(IMAGES_DIR.glob(f'*{ext.upper()}'))
            
            # Sort for consistent ordering
            image_files = sorted(set(image_files))
            
            if image_files:
                cfg.image_paths = image_files
                print(f"DEBUG: Found {len(image_files)} images in {IMAGES_DIR}")
                for img in image_files:
                    print(f"  - {img.name}")
            else:
                print(f"DEBUG: No images found in {IMAGES_DIR}")
                cfg.image_paths = []
        else:
            print(f"DEBUG: Images directory does not exist: {IMAGES_DIR}")
            cfg.image_paths = []
        
        return cfg
