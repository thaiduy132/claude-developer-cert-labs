"""Shared helpers for the CCDV-F Domain 2 labs."""
import os
from pathlib import Path

import anthropic


def _load_env_file() -> None:
    """Load labs/.env into environment variables (variables already exported in the shell win)."""
    env_path = Path(__file__).with_name(".env")
    if not env_path.exists():
        return
    for line in env_path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        os.environ.setdefault(key.strip(), value.strip().strip('"').strip("'"))


_load_env_file()

if os.environ.get("ANTHROPIC_API_KEY", "").startswith("sk-ant-..."):
    raise SystemExit("⚠️  Paste your real API key into labs/.env (the ANTHROPIC_API_KEY=... line)")

# Model comes from LAB_MODEL in .env (defaults to Opus if unset)
MODEL = os.environ.get("LAB_MODEL", "claude-opus-5-5")

# The client reads the API key from the ANTHROPIC_API_KEY environment variable.
# NEVER hardcode a key in source code.
client = anthropic.Anthropic()

# Reference prices (USD per 1M tokens: input, output), as of 11/2026
PRICES = {
    "claude-opus-5-5": (4.00, 20.00),
    "claude-sonnet-5-5": (2.00, 10.00),
    "claude-haiku-5-5": (0.10, 0.50),
}


def header(title: str) -> None:
    print("\n" + "=" * 72)
    print(title)
    print("=" * 72)


def note(text: str) -> None:
    print(f"👉 {text}")


def get_text(response) -> str:
    """Return only blocks with type == 'text' (content[0] may be a thinking block!)."""
    return "".join(b.text for b in response.content if b.type == "text")


def show_blocks(response) -> None:
    print("Content blocks in response.content:")
    for i, b in enumerate(response.content):
        if b.type == "text":
            extra = f' text="{b.text[:70]}{"..." if len(b.text) > 70 else ""}"'
        elif b.type == "thinking":
            extra = f" (visible thinking text: {len(b.thinking)} chars)"
        elif b.type == "tool_use":
            extra = f" id={b.id} name={b.name} input={b.input}"
        else:
            extra = ""
        print(f"  [{i}] type={b.type}{extra}")


def show_usage(response, model: str = MODEL) -> None:
    u = response.usage
    write = u.cache_creation_input_tokens or 0
    read = u.cache_read_input_tokens or 0
    print(
        f"Usage: input={u.input_tokens}, output={u.output_tokens}, "
        f"cache_write={write}, cache_read={read}"
    )
    price = PRICES.get(model)
    if price:
        p_in, p_out = price
        cost = (
            u.input_tokens * p_in
            + write * p_in * 1.25  # cache write (5-minute TTL) ~1.25x input price
            + read * p_in * 0.10  # cache read ~0.1x input price
            + u.output_tokens * p_out
        ) / 1_000_000
        print(f"Estimated cost: ${cost:.5f}")
