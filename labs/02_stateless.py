"""STEP 2 - The API is STATELESS: you must resend the conversation history yourself.

Related: Question 1, Question 22 (session hygiene), Question 10 (append the full response.content).
"""
from common import MODEL, client, get_text, header, note

SYSTEM = "Answer in one sentence."

header("PART A - WRONG: send only the current question each time")

r1 = client.messages.create(
    model=MODEL, max_tokens=1000, system=SYSTEM, output_config={"effort": "low"},
    messages=[{"role": "user", "content": "My name is Minh and I love iced milk coffee."}],
)
print("Turn 1:", get_text(r1))

r2 = client.messages.create(
    model=MODEL, max_tokens=1000, system=SYSTEM, output_config={"effort": "low"},
    messages=[{"role": "user", "content": "What is my name and what do I like to drink?"}],
)
print("Turn 2:", get_text(r2))
note("Claude doesn't know! The server keeps nothing between the 2 requests.")

header("PART B - RIGHT: manage the messages array yourself")

messages = []


def chat(user_text: str) -> None:
    messages.append({"role": "user", "content": user_text})
    resp = client.messages.create(
        model=MODEL, max_tokens=1000, system=SYSTEM,
        output_config={"effort": "low"}, messages=messages,
    )
    # Append the FULL response.content (keeps thinking blocks), not just the text
    messages.append({"role": "assistant", "content": resp.content})
    print(f"User  : {user_text}")
    print(f"Claude: {get_text(resp)}")
    print(f"   (input_tokens = {resp.usage.input_tokens}, messages sent = {len(messages) - 1})\n")

    for m in messages:
        print(m["role"], "→", m["content"] if isinstance(m["content"], str) else [b.type for b in m["content"]])



chat("My name is Minh and I love iced milk coffee.")
chat("What is my name and what do I like to drink?")
chat("Suggest one type of cafe in Hanoi that fits that preference (a generic description is fine).")

note("input_tokens GROWS every turn because the whole history is resent -> cost grows.")
note("That's why you need prompt caching (step 6) and compaction for long conversations.")

header("PART C - SESSION HYGIENE")
messages.clear()  # new user / new task -> clean context
chat("What is my name?")
note("After the reset, Minh's information does not leak into the new session (Question 22).")
