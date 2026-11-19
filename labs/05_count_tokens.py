"""BƯỚC 5 – Đếm token và ước tính chi phí TRƯỚC khi gọi.

Liên quan: Domain 5 (tokens, cost modelling). count_tokens miễn phí, không dùng tiktoken.
"""
from common import MODEL, PRICES, client, header, note

header("PHẦN A – Tiếng Việt vs tiếng Anh")
samples = {
    "Tiếng Anh": "Customers can request a refund within 30 days of purchase if the product is unused.",
    "Tiếng Việt": "Khách hàng có thể yêu cầu hoàn tiền trong vòng 30 ngày kể từ ngày mua nếu sản phẩm chưa sử dụng.",
}
for label, text in samples.items():
    n = client.messages.count_tokens(
        model=MODEL, messages=[{"role": "user", "content": text}]
    ).input_tokens
    print(f"{label:10}: {len(text):3} ký tự → {n} token")
note("Cùng nội dung, tiếng Việt thường tốn nhiều token hơn → chi phí cao hơn.")

header("PHẦN B – Tool definitions và system prompt cũng tốn token")
messages = [{"role": "user", "content": "What's the weather in Hanoi?"}]
tools = [{
    "name": "get_weather",
    "description": "Get the current weather for a city in Vietnam. Returns temperature in °C and a description.",
    "input_schema": {
        "type": "object",
        "properties": {"city": {"type": "string", "description": "City name"}},
        "required": ["city"],
    },
}]
base = client.messages.count_tokens(model=MODEL, messages=messages).input_tokens
with_system = client.messages.count_tokens(
    model=MODEL, messages=messages, system="You are a professional weather assistant. " * 20
).input_tokens
with_tools = client.messages.count_tokens(model=MODEL, messages=messages, tools=tools).input_tokens
print(f"Chỉ message      : {base}")
print(f"+ system dài     : {with_system}")
print(f"+ 1 tool         : {with_tools}")

header("PHẦN C – Mô hình chi phí: 100.000 request/tháng")
in_tok, out_tok, n_req = 2_000, 300, 100_000
print(f"Giả định mỗi request: {in_tok} input, {out_tok} output token\n")
for model, (p_in, p_out) in PRICES.items():
    realtime = n_req * (in_tok * p_in + out_tok * p_out) / 1e6
    print(f"{model:20} realtime: ${realtime:9,.2f}   batch (−50%): ${realtime / 2:9,.2f}")
note("Chọn model theo trade-off chất lượng/độ trễ/chi phí – đo bằng eval, không đoán.")
