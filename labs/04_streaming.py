"""STEP 4 - Streaming (SSE): inspect each event and measure time-to-first-token.

Related: Question 2 (which event carries stop_reason), Question 35 (TTFT).
"""
import time

from common import MODEL, client, header, note

PROMPT = "Briefly introduce Hanoi pho in 3 sentences."

# header("PART A - Raw SSE events (stream=True)")
# stream = client.messages.create(
#     model=MODEL, max_tokens=2000, output_config={"effort": "low"},
#     messages=[{"role": "user", "content": PROMPT}],
#     stream=True,
# )
# delta_counts = {}
# for event in stream:
#     if event.type == "content_block_delta":
#         delta_counts[event.delta.type] = delta_counts.get(event.delta.type, 0) + 1
#         if event.delta.type == "text_delta":
#             print(event.delta.text, end="", flush=True)
#         continue
#     # Non-delta events: print them to see the order
#     print(f"\n<<{event.type}>>", end="")
#     if event.type == "content_block_start":
#         print(f" block #{event.index} type={event.content_block.type}", end="")
#     elif event.type == "message_delta":
#         print(f"  <- stop_reason={event.delta.stop_reason}, output_tokens={event.usage.output_tokens}", end="")
# print("\n\nDelta counts by type:", delta_counts)
# note("Order: message_start -> [content_block_start -> *_delta... -> content_block_stop] x N")
# note("       -> message_delta (CARRIES stop_reason + usage) -> message_stop.")

header("PART B - messages.stream() helper + measuring TTFT")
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
    final = s.get_final_message()  # complete message, same as messages.create()
total = time.perf_counter() - start
print(f"\n\nTime to first text token: {first_token_at:.2f}s | Total time: {total:.2f}s")
print("stop_reason from get_final_message():", final.stop_reason)

# header("PART C - Compare: no streaming")
# start = time.perf_counter()
# client.messages.create(
#     model=MODEL, max_tokens=2000, output_config={"effort": "low"},
#     messages=[{"role": "user", "content": PROMPT}],
# )
# print(f"The user waits {time.perf_counter() - start:.2f}s before seeing the first word.")
# note("Streaming doesn't make the TOTAL time faster, but it cuts PERCEIVED latency (TTFT).")
# note("Use streaming for chat UIs, long outputs, and large max_tokens (avoids HTTP timeouts).")
