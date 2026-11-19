"""BƯỚC 10 – Message Batches API: rẻ 50%, bất đồng bộ, map kết quả theo custom_id.

Liên quan: Câu 5, 6.
Chạy:   python 10_batch.py              → tạo batch mới và chờ kết quả
        python 10_batch.py <batch_id>   → lấy kết quả của batch đã tạo (nếu lần trước bị ngắt)
Batch thường xong trong vài phút (tối đa 24h).
"""
import sys
import time
from pathlib import Path

from anthropic.types.message_create_params import MessageCreateParamsNonStreaming
from anthropic.types.messages.batch_create_params import Request

from common import MODEL, client, get_text, header, note

REVIEWS = [
    "Fast delivery, carefully packed, will buy again!",
    "Product was defective and the shop hasn't replied in 3 days.",
    "It's okay, matches the description but a bit pricey.",
    "Amazing, quality exceeded my expectations.",
    "The color looks nothing like the photos, very disappointed.",
    "Average, nothing special.",
]
STATE_FILE = Path(__file__).with_name(".last_batch_id")

if len(sys.argv) > 1:
    batch_id = sys.argv[1]
else:
    header("TẠO BATCH")
    batch = client.messages.batches.create(requests=[
        Request(
            custom_id=f"review-{i:03d}",  # ID duy nhất để map kết quả
            params=MessageCreateParamsNonStreaming(
                model=MODEL, max_tokens=1000, output_config={"effort": "low"},
                messages=[{"role": "user", "content":
                           f"Classify the sentiment of this review. Answer with exactly one word: "
                           f"positive / negative / neutral.\n"
                           f"<review>{text}</review>"}],
            ),
        )
        for i, text in enumerate(REVIEWS)
    ])
    batch_id = batch.id
    STATE_FILE.write_text(batch_id)
    print("Batch ID:", batch_id, "| status:", batch.processing_status)

header("CHỜ BATCH XỬ LÝ (poll mỗi 15s, Ctrl+C để dừng rồi chạy lại với batch_id)")
while True:
    b = client.messages.batches.retrieve(batch_id)
    rc = b.request_counts
    print(f"  status={b.processing_status} processing={rc.processing} "
          f"succeeded={rc.succeeded} errored={rc.errored}")
    if b.processing_status == "ended":
        break
    time.sleep(15)

header("KẾT QUẢ")
order = []
labels = {}
for result in client.messages.batches.results(batch_id):
    order.append(result.custom_id)
    if result.result.type == "succeeded":
        labels[result.custom_id] = get_text(result.result.message).strip()
    else:
        labels[result.custom_id] = f"<{result.result.type}>"  # errored / canceled / expired

print("Thứ tự kết quả trả về:", order)
note("Thứ tự KHÔNG đảm bảo giống thứ tự gửi → luôn map theo custom_id (Câu 5).\n")
for i, text in enumerate(REVIEWS):
    cid = f"review-{i:03d}"
    print(f"{cid}: {labels.get(cid, '?'):10} ← {text}")
note("Batch: giảm 50% chi phí, phù hợp việc không cần realtime (eval, xử lý đêm) – Câu 6.")
