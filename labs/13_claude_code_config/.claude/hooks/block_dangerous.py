#!/usr/bin/env python3
"""PreToolUse hook: block dangerous Bash commands.

Claude Code sends JSON on stdin, for example:
  {"tool_name": "Bash", "tool_input": {"command": "rm -rf build"}, ...}
Exit code 0 = allow; exit code 2 = BLOCK (stderr is sent back to Claude).
"""
import json
import re
import sys

data = json.load(sys.stdin)
command = data.get("tool_input", {}).get("command", "")

BLOCKED_PATTERNS = [
    r"\brm\s+-[a-zA-Z]*r[a-zA-Z]*f",  # rm -rf, rm -Rf, rm -drf...
    r"\brm\s+-[a-zA-Z]*f[a-zA-Z]*r",  # rm -fr
    r"\bgit\s+push\b.*(--force|-f\b)",  # git push --force / -f
]

for pattern in BLOCKED_PATTERNS:
    if re.search(pattern, command):
        print(
            f"BLOCKED by PreToolUse hook: `{command}` is forbidden by project policy. "
            "Suggest a safer alternative to the user.",
            file=sys.stderr,
        )
        sys.exit(2)

sys.exit(0)
