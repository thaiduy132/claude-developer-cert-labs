"""BƯỚC 2 – API là STATELESS: phải tự gửi lại lịch sử hội thoại.

Liên quan: Câu 1, Câu 22 (session hygiene), Câu 10 (append nguyên response.content).
"""
from common import MODEL, client, get_text, header, note

SYSTEM = "Answer in one sentence."

header("PHẦN A – CÁCH SAI: mỗi lần chỉ gửi câu hỏi hiện tại")

r1 = client.messages.create(
    model=MODEL, max_tokens=1000, system=SYSTEM, output_config={"effort": "low"},
    messages=[{"role": "user", "content": "My name is Minh and I love Vietnamese iced milk coffee."}],
)
print("Lượt 1:", get_text(r1))

r2 = client.messages.create(
    model=MODEL, max_tokens=1000, system=SYSTEM, output_config={"effort": "low"},
    messages=[{"role": "user", "content": "What is my name and what do I like to drink?"}],
)
print("Lượt 2:", get_text(r2))
note("Claude không biết! Server không lưu gì giữa 2 request.")

header("PHẦN B – CÁCH ĐÚNG: tự quản lý mảng messages")

messages = []


def chat(user_text: str) -> None:
    messages.append({"role": "user", "content": user_text})
    resp = client.messages.create(
        model=MODEL, max_tokens=1000, system=SYSTEM,
        output_config={"effort": "low"}, messages=messages,
    )
    # Append NGUYÊN response.content (giữ cả thinking block), không chỉ text
    messages.append({"role": "assistant", "content": resp.content})
    print(f"User : {user_text}")
    print(f"Claude: {get_text(resp)}")
    print(f"   (input_tokens = {resp.usage.input_tokens}, số message gửi đi = {len(messages) - 1})\n")


chat("My name is Minh and I love Vietnamese iced milk coffee.")
chat("What is my name and what do I like to drink?")
chat("Suggest one type of cafe in Hanoi that fits that preference (a generic description is fine).")

note("input_tokens TĂNG dần mỗi lượt vì ta gửi lại toàn bộ lịch sử → chi phí tăng.")
note("Đó là lý do cần prompt caching (bước 6) và compaction cho hội thoại dài.")

header("PHẦN C – SESSION HYGIENE")
messages.clear()  # người dùng mới / task mới → context sạch
chat("What is my name?")
note("Sau khi reset, thông tin của 'Minh' không rò sang phiên mới (Câu 22).")
