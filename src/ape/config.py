"""Configuration management for apesh."""

import json
import os
from pathlib import Path
from dataclasses import dataclass, asdict

APE_DIR = Path.home() / ".ape"
CONFIG_FILE = APE_DIR / "config.json"


@dataclass
class Config:
    model: str = "deepseek-chat"
    base_url: str = "https://api.deepseek.com/v1"
    max_turns: int = 10
    auto_confirm_low_risk: bool = False
    api_key: str = ""

    @classmethod
    def load(cls) -> "Config":
        """Load config from file, using defaults for missing fields."""
        if CONFIG_FILE.exists():
            try:
                with open(CONFIG_FILE) as f:
                    data = json.load(f)
                return cls(**{k: v for k, v in data.items() if k in cls.__dataclass_fields__})
            except (json.JSONDecodeError, TypeError):
                pass
        return cls()

    def save(self) -> None:
        """Save config to file."""
        ensure_ape_dir()
        with open(CONFIG_FILE, "w") as f:
            json.dump(asdict(self), f, indent=2)

    def to_display_dict(self) -> dict[str, str]:
        """Return config as dict with sensitive values masked."""
        d = asdict(self)
        if d.get("api_key"):
            key = d["api_key"]
            d["api_key"] = key[:3] + "***" + key[-4:] if len(key) > 7 else "***"
        return d


def ensure_ape_dir() -> None:
    """Ensure ~/.ape directory exists."""
    APE_DIR.mkdir(parents=True, exist_ok=True)
    (APE_DIR / "sessions").mkdir(exist_ok=True)


def get_config() -> Config:
    """Get the current configuration."""
    return Config.load()
