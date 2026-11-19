"""STEP 8 - Manual tool-use (agentic) loop - THE MOST IMPORTANT LAB.

Related: parallel tool use, is_error, tool_use_id, strict tools, good descriptions (Question 28).
⚠️ Weather and exchange-rate data here are FAKE practice data.
"""
import json

from common import MODEL, client, get_text, header, note

# ---------- Tool implementations (YOUR code runs these, not Claude) ----------
FAKE_WEATHER = {"hanoi": (24, "light drizzle"), "ho chi minh city": (33, "hot and sunny"), "da nang": (28, "cloudy")}
ALIASES = {"ha noi": "hanoi", "hcmc": "ho chi minh city", "saigon": "ho chi minh city", "danang": "da nang"}


def get_weather(city: str) -> str:
    key = city.strip().lower()
    key = ALIASES.get(key, key)
    if key not in FAKE_WEATHER:
        raise ValueError(f"No data for '{city}'. Supported cities: Hanoi, Ho Chi Minh City, Da Nang.")
    t, desc = FAKE_WEATHER[key]
    return json.dumps({"city": city, "temp_c": t, "description": desc})


def convert_currency(amount: float, from_currency: str, to_currency: str) -> str:
    rates_to_vnd = {"USD": 25_000, "EUR": 27_000, "VND": 1}
    value = amount * rates_to_vnd[from_currency] / rates_to_vnd[to_currency]
    return json.dumps({"result": round(value, 2), "currency": to_currency})


TOOL_FUNCS = {"get_weather": get_weather, "convert_currency": convert_currency}

# ---------- Tool definitions sent to Claude ----------
TOOLS = [
    {
        "name": "get_weather",
        "description": (
            "Get the CURRENT weather for a city in Vietnam. Use it when the user asks about today's "
            "weather or temperature. Do not use it for multi-day forecasts. Returns JSON with temp_c "
            "and description. One city per call; for several cities, make several calls in parallel."
        ),
        "strict": True,
        "input_schema": {
            "type": "object",
            "properties": {"city": {"type": "string", "description": "City name, e.g. 'Hanoi', 'Ho Chi Minh City'"}},
            "required": ["city"],
            "additionalProperties": False,
        },
    },
    {
        "name": "convert_currency",
        "description": "Convert an amount between currencies at the current rate. Supports USD, EUR and VND.",
        "strict": True,
        "input_schema": {
            "type": "object",
            "properties": {
                "amount": {"type": "number"},
                "from_currency": {"type": "string", "enum": ["USD", "EUR", "VND"]},
                "to_currency": {"type": "string", "enum": ["USD", "EUR", "VND"]},
            },
            "required": ["amount", "from_currency", "to_currency"],
            "additionalProperties": False,
        },
    },
]

header("AGENT LOOP")
messages = [{
    "role": "user",
    "content": "What's the weather like today in Hanoi, Ho Chi Minh City and Atlantis? And how much is 150 USD in VND?",
}]

for turn in range(1, 11):  # always cap the number of turns to avoid infinite loops
    resp = client.messages.create(
        model=MODEL, max_tokens=4000, tools=TOOLS, messages=messages,
        output_config={"effort": "low"},
    )
    print(f"\n--- Turn {turn}: stop_reason = {resp.stop_reason} ---")

    # (1) Append the FULL response.content (thinking + text + tool_use)
    messages.append({"role": "assistant", "content": resp.content})

    if resp.stop_reason != "tool_use":
        print("\n✅ FINAL ANSWER:\n" + get_text(resp))
        break

    # (2) Run ALL tool_use blocks from this turn
    tool_results = []
    for block in resp.content:
        if block.type != "tool_use":
            continue
        print(f"  🔧 Claude calls {block.name}({block.input})  [id={block.id}]")
        try:
            output = TOOL_FUNCS[block.name](**block.input)
            tool_results.append({"type": "tool_result", "tool_use_id": block.id, "content": output})
            print(f"     -> OK: {output}")
        except Exception as e:
            # Tool error: DON'T drop it - return is_error with a helpful message so Claude can adapt
            tool_results.append({
                "type": "tool_result", "tool_use_id": block.id,
                "content": str(e), "is_error": True,
            })
            print(f"     -> ❌ is_error: {e}")

    # (3) ALL tool_result blocks go in ONE user message
    messages.append({"role": "user", "content": tool_results})
else:
    print("⚠️ Reached the maximum number of turns")

note("Turn 1 usually contains SEVERAL parallel tool_use blocks -> return all results in 1 user message.")
note("Atlantis fails -> is_error=True -> Claude explains it to the user instead of crashing.")
note(f"Total messages in history: {len(messages)}")

print("""
EXERCISES:
  1. Split tool_results into several separate user messages -> observe the error/difference.
  2. Skip (don't send) the tool_result for Atlantis -> what error does the API return? (hint: 400)
  3. Shorten get_weather's description to just "weather" -> does Claude still call it in parallel?
""")
