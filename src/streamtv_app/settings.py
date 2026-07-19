from __future__ import annotations

import json
from dataclasses import asdict, dataclass
from pathlib import Path

CONFIG_DIR = Path.home() / "AppData" / "Local" / "StreamTVLocal"
CONFIG_PATH = CONFIG_DIR / "settings.json"


@dataclass(slots=True)
class Settings:
    host: str = "0.0.0.0"
    port: int = 8080
    width: int = 1280
    height: int = 720
    fps: int = 30
    quality: int = 70
    monitor: int = 1
    capture_backend: str = "auto"

    def clamp(self) -> Settings:
        self.port = min(max(int(self.port), 1024), 65535)
        self.width = min(max(int(self.width), 320), 3840)
        self.height = min(max(int(self.height), 180), 2160)
        self.fps = min(max(int(self.fps), 5), 60)
        self.quality = min(max(int(self.quality), 35), 95)
        self.monitor = max(int(self.monitor), 1)
        if self.capture_backend not in {"auto", "dxcam", "mss"}:
            self.capture_backend = "auto"
        return self


def load_settings() -> Settings:
    if not CONFIG_PATH.exists():
        return Settings()
    try:
        data = json.loads(CONFIG_PATH.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return Settings()
    allowed = {field: data[field] for field in Settings.__dataclass_fields__ if field in data}
    return Settings(**allowed).clamp()


def save_settings(settings: Settings) -> None:
    CONFIG_DIR.mkdir(parents=True, exist_ok=True)
    CONFIG_PATH.write_text(json.dumps(asdict(settings), indent=2), encoding="utf-8")
