"""STEP 3 - stop_reason values: end_turn, max_tokens, stop_sequence.

Related: Question 13 (JSON truncated at max_tokens). Always check stop_reason before using content.
"""
import json

from common import MODEL, client, get_text, header, note

header("CASE 1 - end_turn: the model finished naturally")
r = client.messages.create(
    model=MODEL, max_tokens=2000, output_config={"effort": "low"},
    messages=[{"role": "user", "content": "What is 1 + 1? Answer with one word."}],
)
print("stop_reason:", r.stop_reason, "| text:", get_text(r))

header("CASE 2 - max_tokens: output is CUT OFF mid-way")
r = client.messages.create(
    model=MODEL, max_tokens=10000, output_config={"effort": "low"},
    messages=[{
        "role": "user",
        "content": "Return JSON only (no markdown): an array of 2 provinces of Vietnam, "
                   'each element shaped like {"name": ..., "region": ..., "specialty": ...}.',
    }],
)
text = get_text(r)
print("stop_reason:", r.stop_reason)
print("End of output:", repr(text[-120:]))
try:
    json.loads(text)
    print("Valid JSON")
except json.JSONDecodeError as e:
    print("❌ json.loads failed:", e)
note("Note: thinking tokens also count toward max_tokens.")
note("Rule: check `stop_reason == 'max_tokens'` BEFORE parsing -> raise max_tokens / stream.")

header("CASE 3 - stop_sequence: stop at a custom string")
r = client.messages.create(
    model=MODEL, max_tokens=2000, output_config={"effort": "low"},
    stop_sequences=["NUMBER 5"],
    messages=[{"role": "user", "content": "Write 10 lines: 'NUMBER 1', 'NUMBER 2', ... up to 'NUMBER 10', one per line."}],
)
print("stop_reason  :", r.stop_reason)
print("stop_sequence:", r.stop_sequence)
print("text         :", repr(get_text(r)))
note("The stop sequence is NOT included in the output; response.stop_sequence tells you which one matched.")

print("""
stop_reason CHEAT SHEET (memorize):
  end_turn      -> done
  max_tokens    -> output truncated: raise max_tokens / use streaming
  stop_sequence -> hit a custom stop string
  tool_use      -> run the tool, send tool_result (step 8)
  pause_turn    -> long-running server tool paused: send it back so the model continues
  refusal       -> safety refusal (HTTP is still 200): read stop_details
""")
