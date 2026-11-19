"""STEP 6 - Prompt caching: cache hits, cache misses, and "cache breakers".

Related: Question 4 (timestamps / tool order break the cache), Question 27, Question 40.
Cost: about $0.10-0.20 on Opus (~12K-token document x 4 calls); far less on Haiku.
"""
from datetime import datetime

from common import MODEL, client, get_text, header, note, show_usage

# A long, FIXED document (must exceed the minimum cacheable length: 512-4096 tokens depending on model)
DOC = "\n".join(
    f"Article {i}. Employees in department {i % 7 + 1} must follow internal procedure QT-{i:03d}, "
    f"report to their direct manager before day {i % 28 + 1} of each month and keep records "
    f"for at least {i % 5 + 1} years."
    for i in range(1, 301)
)
n = client.messages.count_tokens(model=MODEL, messages=[{"role": "user", "content": DOC}]).input_tokens
print(f"Document size ~ {n} tokens")


def ask(question: str, system_prefix: str = "") -> None:
    resp = client.messages.create(
        model=MODEL, max_tokens=1000, output_config={"effort": "low"},
        system=[
            {"type": "text", "text": system_prefix + "Answer based on the regulations below, in one short sentence."},
            {
                "type": "text",
                "text": f"<regulations>\n{DOC}\n</regulations>",
                "cache_control": {"type": "ephemeral"},  # breakpoint: cache everything up to here
            },
        ],
        messages=[{"role": "user", "content": question}],  # the changing part: AFTER the breakpoint
    )
    print("Answer:", get_text(resp))
    show_usage(resp)


header("CALL 1 - First time: cache WRITE (cache_write > 0)")
ask("How many years must records be kept under Article 42?")

header("CALL 2 - Same prefix, DIFFERENT question: cache READ (cache_read > 0)")
ask("Which department does Article 100 apply to?")
note("A different question does NOT affect the cache because it sits after the breakpoint.")

header("CALL 3 - Timestamp injected into the system prompt: CACHE MISS")
ask("Article 7 requires reporting before which day?")
note("Change 1 byte of the prefix -> everything after it is invalidated -> rewritten (costs 1.25x).")

header("CALL 4 - Back to the original prefix: HIT again")
ask("Which procedure code does Article 250 use?")

print("""
TAKEAWAYS:
  - Prefix order: tools -> system -> messages. STABLE content first, CHANGING content last.
  - Common cache breakers: datetime.now(), UUIDs, json.dumps without sort_keys, reordered tool lists.
  - Default TTL is 5 minutes (refreshed on every hit); optional "ttl": "1h". Max 4 breakpoints.
  - Monitor usage.cache_read_input_tokens in production (Question 40).
""")
