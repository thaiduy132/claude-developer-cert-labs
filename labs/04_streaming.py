"""BƯỚC 4 – Streaming (SSE): xem từng event và đo time-to-first-token.

Liên quan: Câu 2 (event nào chứa stop_reason), Câu 35 (TTFT).
"""
import time

from common import MODEL, client, header, note

PROMPT = "Briefly introduce Hanoi pho in 3 sentences."

header("PHẦN A – Xem các event SSE thô (stream=True)")
stream = client.messages.create(
    model=MODEL, max_tokens=2000, output_config={"effort": "low"},
    messages=[{"role": "user", "content": PROMPT}],
    stream=True,
)
delta_counts = {}
for event in stream:
    if event.type == "content_block_delta":
        delta_counts[event.delta.type] = delta_counts.get(event.delta.type, 0) + 1
        if event.delta.type == "text_delta":
            print(event.delta.text, end="", flush=True)
        continue
    # Các event không phải delta: in ra để thấy thứ tự
    print(f"\n<<{event.type}>>", end="")
    if event.type == "content_block_start":
        print(f" block #{event.index} type={event.content_block.type}", end="")
    elif event.type == "message_delta":
        print(f"  ← stop_reason={event.delta.stop_reason}, output_tokens={event.usage.output_tokens}", end="")
print("\n\nSố lượng delta theo loại:", delta_counts)
note("Thứ tự: message_start → [content_block_start → *_delta… → content_block_stop] × N")
note("        → message_delta (CHỨA stop_reason + usage) → message_stop.")

header("PHẦN B – Helper messages.stream() + đo TTFT")
start = time.perf_counter()
first_token_at = None
with client.messages.stream(
    model=MODEL, max_tokens=2000, output_config={"effort": "low"},
    messages=[{"role": "user", "content": PROMPT}],
) as s:
    for text in s.text_stream:
        if first_token_at is None:
            first_token_at = time.perf_counter() - start
        print(text, end="", flush=True)
    final = s.get_final_message()  # message hoàn chỉnh như messages.create()
total = time.perf_counter() - start
print(f"\n\nTime to first text token: {first_token_at:.2f}s | Tổng thời gian: {total:.2f}s")
print("stop_reason từ get_final_message():", final.stop_reason)

header("PHẦN C – So sánh: không streaming")
start = time.perf_counter()
client.messages.create(
    model=MODEL, max_tokens=2000, output_config={"effort": "low"},
    messages=[{"role": "user", "content": PROMPT}],
)
print(f"Người dùng phải chờ {time.perf_counter() - start:.2f}s mới thấy chữ đầu tiên.")
note("Streaming không làm tổng thời gian nhanh hơn, nhưng giảm độ trễ CẢM NHẬN (TTFT).")
note("Dùng streaming cho UI chat, output dài, max_tokens lớn (tránh HTTP timeout).")
