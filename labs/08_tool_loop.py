"""BƯỚC 8 – Vòng lặp tool use thủ công (agentic loop) – BÀI QUAN TRỌNG NHẤT.

Liên quan: parallel tool use, is_error, tool_use_id, strict tools, description tốt (Câu 28).
⚠️ Dữ liệu thời tiết/tỷ giá là DỮ LIỆU GIẢ để luyện tập.
"""
import json

from common import MODEL, client, get_text, header, note

# ---------- Cài đặt tool (code CỦA BẠN chạy, không phải Claude) ----------
FAKE_WEATHER = {"hanoi": (24, "light drizzle"), "ho chi minh city": (33, "hot and sunny"), "da nang": (28, "cloudy")}
ALIASES = {"ha noi": "hanoi", "hcmc": "ho chi minh city", "saigon": "ho chi minh city", "danang": "da nang"}


def get_weather(city: str) -> str:
    key = city.strip().lower()
    key = ALIASES.get(key, key)
    if key not in FAKE_WEATHER:
        raise ValueError(f"No data for '{city}'. Supported cities: Hanoi, Ho Chi Minh City, Da Nang.")
    t, desc = FAKE_WEATHER[key]
    return json.dumps({"city": city, "temp_c": t, "description": desc}, ensure_ascii=False)


def convert_currency(amount: float, from_currency: str, to_currency: str) -> str:
    rates_to_vnd = {"USD": 25_000, "EUR": 27_000, "VND": 1}
    value = amount * rates_to_vnd[from_currency] / rates_to_vnd[to_currency]
    return json.dumps({"result": round(value, 2), "currency": to_currency})


TOOL_FUNCS = {"get_weather": get_weather, "convert_currency": convert_currency}

# ---------- Định nghĩa tool gửi cho Claude ----------
TOOLS = [
    {
        "name": "get_weather",
        "description": (
            "Get the CURRENT weather for a city in Vietnam. Use it when the user asks about today's "
            "weather or temperature. Do not use it for multi-day forecasts. Returns JSON with temp_c "
            "and description. One city per call; for several cities, make several calls in parallel."
        ),
        "strict": True,
        "input_schema": {
            "type": "object",
            "properties": {"city": {"type": "string", "description": "City name, e.g. 'Hanoi', 'Ho Chi Minh City'"}},
            "required": ["city"],
            "additionalProperties": False,
        },
    },
    {
        "name": "convert_currency",
        "description": "Convert an amount between currencies at the current rate. Supports USD, EUR and VND.",
        "strict": True,
        "input_schema": {
            "type": "object",
            "properties": {
                "amount": {"type": "number"},
                "from_currency": {"type": "string", "enum": ["USD", "EUR", "VND"]},
                "to_currency": {"type": "string", "enum": ["USD", "EUR", "VND"]},
            },
            "required": ["amount", "from_currency", "to_currency"],
            "additionalProperties": False,
        },
    },
]

header("VÒNG LẶP AGENT")
messages = [{
    "role": "user",
    "content": "What's the weather like today in Hanoi, Ho Chi Minh City and Atlantis? And how much is 150 USD in VND?",
}]

for turn in range(1, 11):  # luôn có giới hạn số vòng để tránh lặp vô hạn
    resp = client.messages.create(
        model=MODEL, max_tokens=4000, tools=TOOLS, messages=messages,
        output_config={"effort": "low"},
    )
    print(f"\n--- Lượt {turn}: stop_reason = {resp.stop_reason} ---")

    # (1) Append NGUYÊN response.content (thinking + text + tool_use)
    messages.append({"role": "assistant", "content": resp.content})

    if resp.stop_reason != "tool_use":
        print("\n✅ CÂU TRẢ LỜI CUỐI:\n" + get_text(resp))
        break

    # (2) Chạy TẤT CẢ tool_use trong lượt này
    tool_results = []
    for block in resp.content:
        if block.type != "tool_use":
            continue
        print(f"  🔧 Claude gọi {block.name}({block.input})  [id={block.id}]")
        try:
            output = TOOL_FUNCS[block.name](**block.input)
            tool_results.append({"type": "tool_result", "tool_use_id": block.id, "content": output})
            print(f"     ↳ OK: {output}")
        except Exception as e:
            # Lỗi tool: KHÔNG bỏ qua – trả is_error kèm thông báo hữu ích để Claude tự xử lý
            tool_results.append({
                "type": "tool_result", "tool_use_id": block.id,
                "content": str(e), "is_error": True,
            })
            print(f"     ↳ ❌ is_error: {e}")

    # (3) Tất cả tool_result trong MỘT user message
    messages.append({"role": "user", "content": tool_results})
else:
    print("⚠️ Hết số vòng cho phép")

note("Lượt 1 thường có NHIỀU tool_use song song → trả tất cả kết quả trong 1 user message.")
note("Atlantis lỗi → is_error=True → Claude giải thích cho người dùng thay vì crash.")
note(f"Tổng số message trong lịch sử: {len(messages)}")

print("""
BÀI TẬP TỰ LÀM:
  1. Thử tách tool_results thành nhiều user message riêng → quan sát lỗi/khác biệt.
  2. Thử bỏ qua (không gửi) tool_result của Atlantis → API trả lỗi gì? (gợi ý: 400)
  3. Rút gọn description của get_weather còn "weather" → Claude còn gọi song song không?
""")
