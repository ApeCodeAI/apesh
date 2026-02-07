"""Rich Console singleton for apesh."""

from rich.console import Console
from rich.theme import Theme

theme = Theme({
    "command": "cyan",
    "warning": "bold red",
    "success": "green",
    "error": "red",
    "dimmed": "dim",
})

console = Console(theme=theme)
err_console = Console(theme=theme, stderr=True)
