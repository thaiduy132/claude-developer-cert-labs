"""Tiện ích dùng chung cho các bài lab CCDV-F – Domain 2."""
import os
from pathlib import Path

import anthropic


def _load_env_file() -> None:
    """Đọc labs/.env vào biến môi trường (biến đã export trong terminal được ưu tiên)."""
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
    raise SystemExit("⚠️  Hãy dán API key thật vào file labs/.env (dòng ANTHROPIC_API_KEY=...)")

# Model lấy từ LAB_MODEL trong .env (mặc định Opus nếu không đặt)
MODEL = os.environ.get("LAB_MODEL", "claude-opus-5-5")

# Client tự đọc API key từ biến môi trường ANTHROPIC_API_KEY.
# KHÔNG BAO GIỜ hardcode key trong code.
client = anthropic.Anthropic()

# Giá tham khảo (USD / 1 triệu token: input, output), cập nhật 11/2026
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
    """Chỉ lấy các block type == 'text' (content[0] có thể là thinking!)."""
    return "".join(b.text for b in response.content if b.type == "text")


def show_blocks(response) -> None:
    print("Các content block trong response.content:")
    for i, b in enumerate(response.content):
        if b.type == "text":
            extra = f' text="{b.text[:70]}{"..." if len(b.text) > 70 else ""}"'
        elif b.type == "thinking":
            extra = f" (nội dung thinking hiển thị: {len(b.thinking)} ký tự)"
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
            + write * p_in * 1.25  # ghi cache (TTL 5 phút) ~1.25x giá input
            + read * p_in * 0.10  # đọc cache ~0.1x giá input
            + u.output_tokens * p_out
        ) / 1_000_000
        print(f"Chi phí ước tính: ${cost:.5f}")
