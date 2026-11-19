"""STEP 1 - Your first API call, and a close look at the response.

Related: Question 3 (content[0] is not always text), stop_reason, usage.
"""
from common import MODEL, client, get_text, header, note, show_blocks, show_usage

header(f"STEP 1: First Messages API call (model={MODEL})")

response = client.messages.create(
    model=MODEL,
    max_tokens=5000,
    # system is a TOP-LEVEL parameter, not a message inside the messages array
    system="You are a concise assistant. Answer only in one sentence.",
    messages=[{"role": "user", "content": "If a train leaves at 3:40 PM going 87 km/h, and another leaves at 4:15 PM going 112 km/h, when does the second catch up to the first?"}],
    # thinking is adaptive on current models; display="summarized" shows a summary of the reasoning
    thinking={"type": "adaptive", "display": "summarized"},
    output_config={"effort": "high"},
)

print("id          :", response.id)
print("model       :", response.model)
print("role        :", response.role)
print("stop_reason :", response.stop_reason)
print("request id  :", response._request_id, "(log this when reporting issues to Anthropic)")
print()
show_blocks(response)
print()
print("Answer (text blocks only):", get_text(response))
print("Answer (all blocks):", response.content[0].thinking)
print()
show_usage(response)

print()
details = response.usage.output_tokens_details
thinking_tokens = details.thinking_tokens if details else None
print(f"usage.output_tokens_details.thinking_tokens = {thinking_tokens}")
note("response.content is an ARRAY of blocks. Block [0] MAY be 'thinking', not necessarily text.")
note("Thinking is ADAPTIVE: easy question + low effort -> the model may not think at all (0 thinking tokens).")
note("   Change effort 'low' -> 'high' and ask a harder question to see a thinking block appear.")
note("So `response.content[0].text` is unsafe -> always filter by block.type.")
note("Thinking tokens are billed as output tokens, even when hidden.")

print("\n--- Full response JSON (study the structure) ---")
print(response.to_json())
