"""BƯỚC 3 – Các stop_reason: end_turn, max_tokens, stop_sequence.

Liên quan: Câu 13 (JSON bị cắt khi max_tokens), luôn kiểm tra stop_reason trước khi dùng content.
"""
import json

from common import MODEL, client, get_text, header, note

header("CASE 1 – end_turn: model trả lời xong tự nhiên")
r = client.messages.create(
    model=MODEL, max_tokens=2000, output_config={"effort": "low"},
    messages=[{"role": "user", "content": "What is 1 + 1? Answer with one word."}],
)
print("stop_reason:", r.stop_reason, "| text:", get_text(r))

header("CASE 2 – max_tokens: output bị CẮT GIỮA CHỪNG")
r = client.messages.create(
    model=MODEL, max_tokens=400, output_config={"effort": "low"},
    messages=[{
        "role": "user",
        "content": "Return JSON only (no markdown): an array of 40 provinces of Vietnam, "
                   'each element shaped like {"name": ..., "region": ..., "specialty": ...}.',
    }],
)
text = get_text(r)
print("stop_reason:", r.stop_reason)
print("Đuôi output:", repr(text[-120:]))
try:
    json.loads(text)
    print("JSON hợp lệ")
except json.JSONDecodeError as e:
    print("❌ json.loads lỗi:", e)
note("Lưu ý: thinking token cũng tính vào max_tokens.")
note("Quy tắc: kiểm tra `stop_reason == 'max_tokens'` TRƯỚC khi parse → tăng max_tokens/stream.")

header("CASE 3 – stop_sequence: dừng khi gặp chuỗi tùy chỉnh")
r = client.messages.create(
    model=MODEL, max_tokens=2000, output_config={"effort": "low"},
    stop_sequences=["NUMBER 5"],
    messages=[{"role": "user", "content": "Write 10 lines: 'NUMBER 1', 'NUMBER 2', ... up to 'NUMBER 10', one per line."}],
)
print("stop_reason  :", r.stop_reason)
print("stop_sequence:", r.stop_sequence)
print("text         :", repr(get_text(r)))
note("Chuỗi dừng KHÔNG xuất hiện trong output; response.stop_sequence cho biết chuỗi nào đã khớp.")

print("""
TÓM TẮT XỬ LÝ stop_reason (thuộc lòng):
  end_turn      → xong
  max_tokens    → output bị cắt: tăng max_tokens / streaming
  stop_sequence → gặp chuỗi dừng
  tool_use      → chạy tool, gửi tool_result (bước 8)
  pause_turn    → server tool chạy lâu: gửi lại để model tiếp tục
  refusal       → bị từ chối an toàn (HTTP vẫn 200): đọc stop_details
""")
