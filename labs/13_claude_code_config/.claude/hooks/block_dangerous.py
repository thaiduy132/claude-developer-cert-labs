#!/usr/bin/env python3
"""Hook PreToolUse: chặn lệnh Bash nguy hiểm.

Claude Code gửi JSON qua stdin, ví dụ:
  {"tool_name": "Bash", "tool_input": {"command": "rm -rf build"}, ...}
Exit code 0 = cho phép; exit code 2 = CHẶN (stderr được gửi lại cho Claude).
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
            f"BLOCKED bởi hook PreToolUse: lệnh `{command}` bị cấm theo chính sách dự án. "
            "Hãy đề xuất cách an toàn hơn cho người dùng.",
            file=sys.stderr,
        )
        sys.exit(2)

sys.exit(0)
