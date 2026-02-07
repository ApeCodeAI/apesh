"""Shell hook installation for apesh."""

import os
from pathlib import Path

# Use seconds only (cross-platform compatible)
# All errors are silently suppressed to never interfere with user's shell
ZSH_HOOK = '''
# Ape Shell Hook
ape_preexec() {
  export APE_LAST_CMD="$1"
  export APE_LAST_CMD_START=$EPOCHSECONDS
}

ape_precmd() {
  local exit_code=$?
  if [[ -n "$APE_LAST_CMD" ]] && command -v ape &>/dev/null; then
    local duration=$((EPOCHSECONDS - APE_LAST_CMD_START))
    ape --record-cmd "$APE_LAST_CMD" --exit-code $exit_code --duration $((duration * 1000)) &>/dev/null
    unset APE_LAST_CMD APE_LAST_CMD_START
  fi
}

autoload -Uz add-zsh-hook
add-zsh-hook preexec ape_preexec
add-zsh-hook precmd ape_precmd
'''

BASH_HOOK = '''
# Ape Shell Hook
ape_preexec() {
  export APE_LAST_CMD="$BASH_COMMAND"
  export APE_LAST_CMD_START=$SECONDS
}

ape_precmd() {
  local exit_code=$?
  if [[ -n "$APE_LAST_CMD" ]] && command -v ape &>/dev/null; then
    local duration=$((SECONDS - APE_LAST_CMD_START))
    ape --record-cmd "$APE_LAST_CMD" --exit-code $exit_code --duration $((duration * 1000)) &>/dev/null
    unset APE_LAST_CMD APE_LAST_CMD_START
  fi
}

trap 'ape_preexec' DEBUG
PROMPT_COMMAND="ape_precmd${PROMPT_COMMAND:+; $PROMPT_COMMAND}"
'''

HOOK_MARKER = "# Ape Shell Hook"


def get_shell_type() -> str:
    """Detect the current shell type."""
    shell = os.environ.get("SHELL", "")
    if "zsh" in shell:
        return "zsh"
    elif "bash" in shell:
        return "bash"
    return "unknown"


def get_shell_rc_file(shell_type: str) -> Path:
    """Get the shell RC file path."""
    home = Path.home()
    if shell_type == "zsh":
        return home / ".zshrc"
    elif shell_type == "bash":
        return home / ".bashrc"
    return home / ".profile"


def is_hook_installed(rc_file: Path) -> bool:
    """Check if the hook is already installed."""
    if not rc_file.exists():
        return False
    content = rc_file.read_text()
    return HOOK_MARKER in content


def install_hook() -> tuple[bool, str]:
    """Install shell hook. Returns (success, message)."""
    shell_type = get_shell_type()
    if shell_type == "unknown":
        return False, "Could not detect shell type. Please manually add the hook."

    rc_file = get_shell_rc_file(shell_type)

    if is_hook_installed(rc_file):
        return True, f"Hook already installed in {rc_file}"

    hook_code = ZSH_HOOK if shell_type == "zsh" else BASH_HOOK

    with open(rc_file, "a") as f:
        f.write("\n" + hook_code)

    return True, f"Hook installed in {rc_file}. Run 'source {rc_file}' or restart your terminal."


def uninstall_hook() -> tuple[bool, str]:
    """Uninstall shell hook. Returns (success, message)."""
    shell_type = get_shell_type()
    if shell_type == "unknown":
        return False, "Could not detect shell type."

    rc_file = get_shell_rc_file(shell_type)

    if not is_hook_installed(rc_file):
        return True, "Hook not installed."

    content = rc_file.read_text()

    # Remove both old and new hook formats
    import re
    pattern = r'\n*# Ape Shell Hook\n.*?(?=\n[^\s]|\n*$)'
    new_content = re.sub(pattern, '', content, flags=re.DOTALL)
    rc_file.write_text(new_content)

    return True, f"Hook removed from {rc_file}. Restart your terminal to apply."
