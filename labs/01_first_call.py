"""BƯỚC 1 – Gọi API lần đầu và mổ xẻ response.

Liên quan: Câu 3 (content[0] không phải lúc nào cũng là text), stop_reason, usage.
"""
from common import MODEL, client, get_text, header, note, show_blocks, show_usage

header(f"BƯỚC 1: Gọi Messages API lần đầu (model={MODEL})")

response = client.messages.create(
    model=MODEL,
    max_tokens=2000,
    # system là tham số TOP-LEVEL, không phải một message trong mảng messages
    system="You are a concise assistant. Answer in at most 2 sentences.",
    messages=[{"role": "user", "content": "Which province of Vietnam is Ha Long Bay located in?"}],
    # thinking luôn bật trên model mới; display="summarized" để thấy bản tóm tắt suy luận
    thinking={"type": "adaptive", "display": "summarized"},
    output_config={"effort": "low"},
)

print("id          :", response.id)
print("model       :", response.model)
print("role        :", response.role)
print("stop_reason :", response.stop_reason)
print("request id  :", response._request_id, "(log cái này khi báo lỗi cho Anthropic)")
print()
show_blocks(response)
print()
print("Câu trả lời (chỉ lấy block text):", get_text(response))
print()
show_usage(response)

print()
thinking_tokens = response.usage.output_tokens_details.thinking_tokens if response.usage.output_tokens_details else None
print(f"usage.output_tokens_details.thinking_tokens = {thinking_tokens}")
note("response.content là MẢNG block. Block [0] CÓ THỂ là 'thinking', không chắc là text.")
note("Thinking là ADAPTIVE: câu dễ + effort thấp → model có thể KHÔNG nghĩ (0 thinking token).")
note("   Thử đổi effort 'low' → 'high' và hỏi câu khó hơn → sẽ thấy block thinking xuất hiện.")
note("Vì vậy code `response.content[0].text` không an toàn → luôn lọc theo block.type.")
note("Thinking token được tính tiền như output token, kể cả khi bị ẩn.")

print("\n--- JSON đầy đủ của response (đọc kỹ cấu trúc) ---")
print(response.to_json())
