"""History management for apesh."""

import json
import time
from dataclasses import dataclass, asdict
from pathlib import Path
from typing import Optional

from .session import get_session_id, get_session_file


@dataclass
class ShellRecord:
    """Shell command record."""
    type: str = "shell"
    timestamp: int = 0
    cmd: str = ""
    cwd: str = ""
    exit_code: int = 0
    duration_ms: int = 0


@dataclass
class ToolCall:
    """Tool call record."""
    tool: str = ""
    command: str = ""
    exit_code: int = 0
    stdout: str = ""
    stderr: str = ""


@dataclass
class ApeRecord:
    """Ape conversation record."""
    type: str = "ape"
    timestamp: int = 0
    user_input: str = ""
    assistant_response: str = ""
    tool_calls: list = None

    def __post_init__(self):
        if self.tool_calls is None:
            self.tool_calls = []


def record_shell_cmd(cmd: str, cwd: str, exit_code: int, duration_ms: int) -> None:
    """Record a shell command to history."""
    session_id = get_session_id()
    session_file = get_session_file(session_id)

    record = ShellRecord(
        timestamp=int(time.time()),
        cmd=cmd,
        cwd=cwd,
        exit_code=exit_code,
        duration_ms=duration_ms,
    )

    with open(session_file, "a") as f:
        f.write(json.dumps(asdict(record)) + "\n")


def record_ape_conversation(
    user_input: str,
    assistant_response: str,
    tool_calls: Optional[list[dict]] = None,
) -> None:
    """Record an ape conversation to history."""
    session_id = get_session_id()
    session_file = get_session_file(session_id)

    record = ApeRecord(
        timestamp=int(time.time()),
        user_input=user_input,
        assistant_response=assistant_response,
        tool_calls=tool_calls or [],
    )

    with open(session_file, "a") as f:
        f.write(json.dumps(asdict(record)) + "\n")


def get_recent_history(n: int = 10) -> list[dict]:
    """Get the most recent N records from current session."""
    session_id = get_session_id()
    session_file = get_session_file(session_id)

    if not session_file.exists():
        return []

    records = []
    with open(session_file) as f:
        for line in f:
            line = line.strip()
            if line:
                try:
                    records.append(json.loads(line))
                except json.JSONDecodeError:
                    pass

    return records[-n:]


def get_last_failed_command() -> Optional[dict]:
    """Get the last shell command that failed (exit_code != 0)."""
    history = get_recent_history(20)

    for record in reversed(history):
        if record.get("type") == "shell" and record.get("exit_code", 0) != 0:
            return record

    return None


def format_history_for_context(records: list[dict]) -> str:
    """Format history records for LLM context."""
    lines = []
    for record in records:
        if record.get("type") == "shell":
            status = "✓" if record.get("exit_code", 0) == 0 else f"✗ (exit {record.get('exit_code')})"
            lines.append(f"$ {record.get('cmd', '')} [{status}]")
        elif record.get("type") == "ape":
            lines.append(f"[ape] User: {record.get('user_input', '')}")
            if record.get("assistant_response"):
                resp = record["assistant_response"]
                if len(resp) > 200:
                    resp = resp[:200] + "..."
                lines.append(f"[ape] Assistant: {resp}")
            for tc in record.get("tool_calls", []):
                status = "✓" if tc.get("exit_code", 0) == 0 else f"✗ (exit {tc.get('exit_code')})"
                lines.append(f"[ape] Executed: {tc.get('command', '')} [{status}]")

    return "\n".join(lines)
