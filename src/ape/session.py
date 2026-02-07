"""Session management for apesh."""

import json
import os
import uuid
from pathlib import Path

from .config import APE_DIR, ensure_ape_dir

TTY_MAP_FILE = APE_DIR / "tty_map.json"
SESSIONS_DIR = APE_DIR / "sessions"


def get_tty() -> str:
    """Get current TTY path."""
    try:
        return os.ttyname(0)
    except OSError:
        # Fallback for non-TTY environments
        return f"/dev/pts/fallback"


def _load_tty_map() -> dict:
    """Load TTY -> Session mapping."""
    if TTY_MAP_FILE.exists():
        try:
            with open(TTY_MAP_FILE) as f:
                return json.load(f)
        except (json.JSONDecodeError, TypeError):
            pass
    return {}


def _save_tty_map(tty_map: dict) -> None:
    """Save TTY -> Session mapping."""
    ensure_ape_dir()
    with open(TTY_MAP_FILE, "w") as f:
        json.dump(tty_map, f, indent=2)


def _generate_session_id() -> str:
    """Generate a new session ID."""
    return uuid.uuid4().hex[:8]


def get_session_id() -> str:
    """Get current session ID, creating a new one if needed.

    Uses TTY alone for session identification. This ensures all commands
    in the same terminal share the same session, regardless of how ape
    is invoked (directly or via uv run).
    """
    ensure_ape_dir()
    tty = get_tty()
    tty_map = _load_tty_map()

    if tty in tty_map:
        return tty_map[tty]["session_id"]

    # Create new session
    session_id = _generate_session_id()
    tty_map[tty] = {"session_id": session_id}
    _save_tty_map(tty_map)
    return session_id


def create_new_session() -> str:
    """Force create a new session for current TTY."""
    ensure_ape_dir()
    tty = get_tty()
    tty_map = _load_tty_map()

    session_id = _generate_session_id()
    tty_map[tty] = {"session_id": session_id}
    _save_tty_map(tty_map)
    return session_id


def get_session_file(session_id: str) -> Path:
    """Get the path to a session's history file."""
    ensure_ape_dir()
    return SESSIONS_DIR / f"{session_id}.jsonl"
