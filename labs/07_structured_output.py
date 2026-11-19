"""BƯỚC 7 – Structured outputs & schema design (enum, nullable, additionalProperties).

Liên quan: Câu 18, 20, 21.
"""
import json
from typing import Literal, Optional

from pydantic import BaseModel

from common import MODEL, client, get_text, header, note

TICKETS = [
    "Hi, I'm Tran Thi Lan, phone 0912345678. I was charged TWICE this month for the same order!!! Please fix this urgently.",
    "Hey, this is Hoang. The app crashes every time I tap login, reinstalling didn't help. Not very urgent.",
]

SCHEMA = {
    "type": "object",
    "properties": {
        "customer_name": {"type": "string"},
        # nullable: cho phép "không có thông tin" → giảm hallucination (Câu 20)
        "phone": {"type": ["string", "null"], "description": "null if the ticket has no phone number"},
        # enum: giá trị luôn hợp lệ (Câu 21)
        "category": {"type": "string", "enum": ["billing", "technical", "general"]},
        "priority": {"type": "string", "enum": ["low", "medium", "high"]},
        "summary": {"type": "string", "description": "One-sentence summary"},
    },
    "required": ["customer_name", "phone", "category", "priority", "summary"],
    "additionalProperties": False,  # không cho thêm field lạ (Câu 18)
}

header("PHẦN A – JSON Schema thô với output_config.format")
for t in TICKETS:
    resp = client.messages.create(
        model=MODEL, max_tokens=2000, output_config={
            "effort": "low",
            "format": {"type": "json_schema", "schema": SCHEMA},
        },
        messages=[{"role": "user", "content": f"Extract the information from this support ticket:\n<ticket>{t}</ticket>"}],
    )
    if resp.stop_reason != "end_turn":  # defensive: kiểm tra trước khi parse
        print("⚠️ stop_reason =", resp.stop_reason)
        continue
    data = json.loads(get_text(resp))
    print(json.dumps(data, ensure_ascii=False, indent=2))
note("Ticket 2 không có SĐT → phone = null thay vì bịa số.")


header("PHẦN B – Pydantic + client.messages.parse() (validate tự động)")


class Ticket(BaseModel):
    customer_name: str
    phone: Optional[str]
    category: Literal["billing", "technical", "general"]
    priority: Literal["low", "medium", "high"]
    summary: str


resp = client.messages.parse(
    model=MODEL, max_tokens=2000, output_config={"effort": "low"},
    messages=[{"role": "user", "content": f"Extract the information from this support ticket:\n<ticket>{TICKETS[0]}</ticket>"}],
    output_format=Ticket,
)
ticket: Ticket = resp.parsed_output
print(type(ticket).__name__, "→", ticket)
print("ticket.category =", ticket.category, "| ticket.priority =", ticket.priority)

print("""
BÀI TẬP TỰ LÀM:
  1. Bỏ "null" khỏi type của phone rồi chạy ticket 2 → model điền gì?
  2. Bỏ enum của category → quan sát giá trị có còn nhất quán không.
""")
