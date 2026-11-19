"""STEP 5 - Count tokens and estimate cost BEFORE calling.

Related: Domain 5 (tokens, cost modelling). count_tokens is free; do not use tiktoken.
"""
from common import MODEL, PRICES, client, header, note

header("PART A - Same meaning, different token counts")
samples = {
    "English": "Customers can request a refund within 30 days of purchase if the product is unused.",
    "Spanish": "Los clientes pueden solicitar un reembolso dentro de los 30 días posteriores a la compra si el producto no se ha usado.",
    "Verbose English": (
        "I would like to kindly inform you that, as per our policy, it is possible for customers to "
        "submit a request for a refund, provided that this happens within a period of thirty (30) days "
        "following the date of purchase, and on the condition that the product has not been used."
    ),
}
for label, text in samples.items():
    n = client.messages.count_tokens(
        model=MODEL, messages=[{"role": "user", "content": text}]
    ).input_tokens
    print(f"{label:16}: {len(text):3} chars -> {n} tokens")
note("Non-English text usually costs more tokens for the same meaning.")
note("Verbose prompts cost more on EVERY request -> keep prompts tight.")

header("PART B - Tool definitions and the system prompt cost tokens too")
messages = [{"role": "user", "content": "What's the weather in Hanoi?"}]
tools = [{
    "name": "get_weather",
    "description": "Get the current weather for a city in Vietnam. Returns temperature in °C and a description.",
    "input_schema": {
        "type": "object",
        "properties": {"city": {"type": "string", "description": "City name"}},
        "required": ["city"],
    },
}]
base = client.messages.count_tokens(model=MODEL, messages=messages).input_tokens
with_system = client.messages.count_tokens(
    model=MODEL, messages=messages, system="You are a professional weather assistant. " * 20
).input_tokens
with_tools = client.messages.count_tokens(model=MODEL, messages=messages, tools=tools).input_tokens
print(f"Message only      : {base}")
print(f"+ long system     : {with_system}")
print(f"+ 1 tool          : {with_tools}")

header("PART C - Cost model: 100,000 requests/month")
in_tok, out_tok, n_req = 2_000, 300, 100_000
print(f"Assume each request: {in_tok} input, {out_tok} output tokens\n")
for model, (p_in, p_out) in PRICES.items():
    realtime = n_req * (in_tok * p_in + out_tok * p_out) / 1e6
    print(f"{model:20} realtime: ${realtime:9,.2f}   batch (-50%): ${realtime / 2:9,.2f}")
note("Pick a model by the quality/latency/cost trade-off - measure with evals, don't guess.")
