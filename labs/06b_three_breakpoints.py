"""STEP 6b - Three cache breakpoints: layers that change at different rates.

Request layout (prefix order is always tools -> system -> messages):

  [system: instructions + HANDBOOK]  <- BP1  never changes
  [system: POLICY]                   <- BP2  changes sometimes (e.g. policy update)
  [messages: chat history]           <- BP3  grows every turn (always on the LAST message)

Each breakpoint caches everything from the START of the request up to that block.
Cost: well under $0.01 on Haiku.
"""
from common import MODEL, client, get_text, header, note, show_usage

HANDBOOK = "\n".join(
    f"Handbook rule {i}: staff in team {i % 9 + 1} must complete training module M-{i:03d} "
    f"within {i % 6 + 1} weeks of joining and renew it every {i % 3 + 1} years."
    for i in range(1, 151)
)


def make_policy(version: str, leave_days: int) -> str:
    return "\n".join(
        f"Leave policy {version}, clause {i}: employees in grade {i % 5 + 1} receive "
        f"{leave_days + i % 4} days of annual leave and may carry over {i % 3} days."
        for i in range(1, 41)
    )


def count(text: str) -> int:
    return client.messages.count_tokens(
        model=MODEL, messages=[{"role": "user", "content": text}]
    ).input_tokens


policy = make_policy("v1", 12)
history: list[dict] = []  # user turns stored as plain strings, assistant turns as resp.content


def build_system() -> list[dict]:
    return [
        {
            "type": "text",
            "text": "You are an HR assistant. Answer in one short sentence.\n"
                    f"<handbook>\n{HANDBOOK}\n</handbook>",
            "cache_control": {"type": "ephemeral"},  # BP1: caches instructions + handbook
        },
        {
            "type": "text",
            "text": f"<policy>\n{policy}\n</policy>",
            "cache_control": {"type": "ephemeral"},  # BP2: caches everything up to the policy
        },
    ]


def build_messages() -> list[dict]:
    # Put BP3 on the LAST message only. If every old message kept its cache_control,
    # the request would soon exceed 4 breakpoints and return a 400 error.
    msgs = list(history)
    last = msgs[-1]
    msgs[-1] = {
        "role": last["role"],
        "content": [{"type": "text", "text": last["content"], "cache_control": {"type": "ephemeral"}}],
    }
    return msgs


def ask(question: str) -> None:
    history.append({"role": "user", "content": question})
    resp = client.messages.create(
        model=MODEL, max_tokens=1000, output_config={"effort": "low"},
        system=build_system(), messages=build_messages(),
    )
    history.append({"role": "assistant", "content": resp.content})
    print("Q:", question)
    print("A:", get_text(resp))
    show_usage(resp)


print(f"Handbook ~ {count(HANDBOOK)} tokens | Policy ~ {count(policy)} tokens")

header("CALL 1 - Everything is new: WRITE handbook + policy + history")
ask("Within how many weeks must handbook rule 20 training be completed?")

header("CALL 2 - New chat turn: READ handbook + policy + old turn, WRITE only the new turn")
ask("And how often must it be renewed?")
note("BP3 moved to the new last message; the previous turn's cached prefix is found and reused.")

header("CALL 3 - Policy updated (v2): READ handbook (BP1), WRITE policy + history")
policy = make_policy("v2", 15)
ask("Under the current policy, how many leave days does grade 2 get in clause 1?")
note("Only what comes AFTER the change is rewritten; BP1 still hits.")

header("CALL 4 - Next turn after the update: READ almost everything again")
ask("How many days can they carry over?")

print("""
TAKEAWAYS:
  - One breakpoint per layer that changes at a different rate: stable -> sometimes -> every turn.
  - A change only invalidates the cache from that point onward; layers BEFORE it still hit.
  - Keep the history breakpoint on the LAST message only (max 4 breakpoints per request).
""")
