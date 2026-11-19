"""BƯỚC 6 – Prompt caching: cache hit, cache miss và "kẻ phá cache".

Liên quan: Câu 4 (timestamp/thứ tự tool phá cache), Câu 27, Câu 40.
Chi phí: khoảng $0.10–0.20 với Opus (tài liệu ~12K token × 4 lần gọi).
"""
from datetime import datetime

from common import MODEL, client, get_text, header, note, show_usage

# Tài liệu dài, CỐ ĐỊNH (phải vượt độ dài tối thiểu để cache: 512–4096 token tùy model)
DOC = "\n".join(
    f"Article {i}. Employees in department {i % 7 + 1} must follow internal procedure QT-{i:03d}, "
    f"report to their direct manager before day {i % 28 + 1} of each month and keep records "
    f"for at least {i % 5 + 1} years."
    for i in range(1, 301)
)
n = client.messages.count_tokens(model=MODEL, messages=[{"role": "user", "content": DOC}]).input_tokens
print(f"Tài liệu dài ≈ {n} token")


def ask(question: str, system_prefix: str = "") -> None:
    resp = client.messages.create(
        model=MODEL, max_tokens=1000, output_config={"effort": "low"},
        system=[
            {"type": "text", "text": system_prefix + "Answer based on the regulations below, in one short sentence."},
            {
                "type": "text",
                "text": f"<regulations>\n{DOC}\n</regulations>",
                "cache_control": {"type": "ephemeral"},  # breakpoint: cache mọi thứ tới đây
            },
        ],
        messages=[{"role": "user", "content": question}],  # phần thay đổi: SAU breakpoint
    )
    print("Trả lời:", get_text(resp))
    show_usage(resp)


header("LẦN 1 – Lần đầu: GHI cache (cache_write > 0)")
ask("How many years must records be kept under Article 42?")

header("LẦN 2 – Cùng prefix, câu hỏi KHÁC: ĐỌC cache (cache_read > 0)")
ask("Which department does Article 100 apply to?")
note("Câu hỏi khác nhau KHÔNG ảnh hưởng cache vì nó nằm sau breakpoint.")

header("LẦN 3 – Chèn timestamp vào system: CACHE MISS")
ask("Article 7 requires reporting before which day?", system_prefix=f"Current time: {datetime.now()}. ")
note("Prefix đổi 1 byte → toàn bộ cache phía sau mất hiệu lực → phải ghi lại (tốn 1.25x).")

header("LẦN 4 – Quay lại prefix gốc: HIT lại")
ask("Which procedure code does Article 250 use?")

print("""
KẾT LUẬN:
  • Thứ tự prefix: tools → system → messages. Nội dung ỔN ĐỊNH đặt trước, THAY ĐỔI đặt sau.
  • Kẻ phá cache phổ biến: datetime.now(), UUID, json.dumps không sort_keys, tool list đổi thứ tự.
  • TTL mặc định 5 phút (làm mới khi hit); tùy chọn "ttl": "1h". Tối đa 4 breakpoint.
  • Theo dõi usage.cache_read_input_tokens trong production (Câu 40).
""")
