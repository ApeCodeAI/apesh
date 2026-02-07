"""Command execution for apesh."""

import subprocess
import shlex
from dataclasses import dataclass


@dataclass
class ExecutionResult:
    """Result of command execution."""
    stdout: str
    stderr: str
    exit_code: int


def execute_command(command: str, timeout: int = 300) -> ExecutionResult:
    """Execute a shell command and return the result.

    Args:
        command: The shell command to execute
        timeout: Timeout in seconds (default 5 minutes)

    Returns:
        ExecutionResult with stdout, stderr, and exit_code
    """
    try:
        result = subprocess.run(
            command,
            shell=True,
            capture_output=True,
            text=True,
            timeout=timeout,
        )
        return ExecutionResult(
            stdout=result.stdout,
            stderr=result.stderr,
            exit_code=result.returncode,
        )
    except subprocess.TimeoutExpired:
        return ExecutionResult(
            stdout="",
            stderr=f"Command timed out after {timeout} seconds",
            exit_code=124,
        )
    except Exception as e:
        return ExecutionResult(
            stdout="",
            stderr=str(e),
            exit_code=1,
        )
