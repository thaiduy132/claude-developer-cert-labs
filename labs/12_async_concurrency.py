"""STEP 12 - Async + limiting concurrency with a Semaphore (avoid 429s).

Related: Question 12. Domain 2.2 (async).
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
    async with sem:  # at most MAX_CONCURRENCY requests in flight
        active += 1
        print(f"[{time.perf_counter() - start:5.1f}s] ▶ start  #{i:02d} (in flight: {active})")
        try:
            resp = await aclient.messages.create(
                model=MODEL, max_tokens=1000, output_config={"effort": "low"},
                messages=[{"role": "user", "content": q}],
            )
        finally:
            active -= 1
        print(f"[{time.perf_counter() - start:5.1f}s] ✓ done   #{i:02d}")
        return get_text(resp)


async def main() -> None:
    header(f"10 requests, at most {MAX_CONCURRENCY} at a time")
    results = await asyncio.gather(*(ask(i, q) for i, q in enumerate(QUESTIONS, 1)))
    print()
    for i, r in enumerate(results, 1):  # gather preserves input order
        print(f"#{i:02d}: {r}")
    print(f"\nTotal time: {time.perf_counter() - start:.1f}s")
    note("'in flight' never exceeds MAX_CONCURRENCY -> keeps RPM/ITPM under control, avoids 429.")
    note("Combine with: SDK auto-retry on 429 (max_retries) + honoring the retry-after header.")
    note("If you don't need results right away -> the Batch API (step 10) is 50% cheaper.")


asyncio.run(main())
