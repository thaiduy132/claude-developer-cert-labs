"""BƯỚC 12 – Async + giới hạn concurrency bằng Semaphore (tránh 429).

Liên quan: Câu 12. Domain 2.2 (async).
"""
import asyncio
import time

import anthropic

from common import MODEL, get_text, header, note

QUESTIONS = [f"Write exactly one short sentence about the number {i} (a fun fact)."
             for i in range(1, 11)]
MAX_CONCURRENCY = 3

aclient = anthropic.AsyncAnthropic()
sem = asyncio.Semaphore(MAX_CONCURRENCY)
active = 0
start = time.perf_counter()


async def ask(i: int, q: str) -> str:
    global active
    async with sem:  # tối đa MAX_CONCURRENCY request chạy đồng thời
        active += 1
        print(f"[{time.perf_counter() - start:5.1f}s] ▶ bắt đầu #{i:02d} (đang chạy: {active})")
        try:
            resp = await aclient.messages.create(
                model=MODEL, max_tokens=1000, output_config={"effort": "low"},
                messages=[{"role": "user", "content": q}],
            )
        finally:
            active -= 1
        print(f"[{time.perf_counter() - start:5.1f}s] ✓ xong     #{i:02d}")
        return get_text(resp)


async def main() -> None:
    header(f"10 request, tối đa {MAX_CONCURRENCY} đồng thời")
    results = await asyncio.gather(*(ask(i, q) for i, q in enumerate(QUESTIONS, 1)))
    print()
    for i, r in enumerate(results, 1):  # gather giữ đúng thứ tự input
        print(f"#{i:02d}: {r}")
    print(f"\nTổng thời gian: {time.perf_counter() - start:.1f}s")
    note("Số 'đang chạy' không bao giờ vượt MAX_CONCURRENCY → kiểm soát RPM/ITPM, tránh 429.")
    note("Kết hợp: SDK tự retry 429 (max_retries) + tôn trọng header retry-after.")
    note("Nếu không cần kết quả ngay → Batch API (bước 10) rẻ hơn 50%.")


asyncio.run(main())
