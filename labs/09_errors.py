"""STEP 9 - Trigger errors on purpose to learn error codes & retry strategy.

Related: Questions 9, 12, 14. 4xx (except 408/409/429) -> fix the request; 429/5xx -> retry + backoff.
"""
import anthropic

from common import MODEL, client, header, note

# max_retries=0 so errors surface immediately (by default the SDK retries 408/409/429/5xx twice)
c = client.with_options(max_retries=0)


def try_call(label: str, fn) -> None:
    print(f"\n▶ {label}")
    try:
        fn()
        print("  ✅ No error (this model accepts the request)")
    # Catch from MOST SPECIFIC to MOST GENERAL
    except anthropic.AuthenticationError as e:
        print(f"  401 AuthenticationError -> ❌ don't retry, check the API key\n     {e.message}")
    except anthropic.NotFoundError as e:
        print(f"  404 NotFoundError -> ❌ don't retry, fix the model ID / endpoint\n     {e.message}")
    except anthropic.BadRequestError as e:
        print(f"  400 BadRequestError -> ❌ don't retry, FIX THE REQUEST\n     {e.message}")
    except anthropic.RateLimitError as e:
        print(f"  429 RateLimitError -> ✅ retry after {e.response.headers.get('retry-after')}s with backoff")
    except anthropic.APIStatusError as e:
        hint = "✅ retry + backoff" if e.status_code >= 500 else "❌ fix the request"
        print(f"  {e.status_code} APIStatusError -> {hint}\n     {e.message}")
    except anthropic.APIConnectionError:
        print("  Network error -> ✅ retry")


header("COMMON ERRORS")

try_call("Wrong API key", lambda: anthropic.Anthropic(api_key="sk-ant-wrong-key", max_retries=0).messages.create(
    model=MODEL, max_tokens=100, messages=[{"role": "user", "content": "hi"}]))

try_call("Model does not exist", lambda: c.messages.create(
    model="claude-does-not-exist", max_tokens=100, messages=[{"role": "user", "content": "hi"}]))

try_call("Empty messages array", lambda: c.messages.create(
    model=MODEL, max_tokens=100, messages=[]))

WEATHER_TOOL = {
    "name": "get_weather", "description": "Get the current weather for a city",
    "input_schema": {"type": "object", "properties": {"city": {"type": "string"}}, "required": ["city"]},
}

try_call("tool_choice 'any' (forced tool) on a current model (Question 9)", lambda: c.messages.create(
    model=MODEL, max_tokens=500, tools=[WEATHER_TOOL], tool_choice={"type": "any"},
    messages=[{"role": "user", "content": "What's the weather in Hanoi?"}]))

try_call("tool_use WITHOUT a matching tool_result", lambda: c.messages.create(
    model=MODEL, max_tokens=500, tools=[WEATHER_TOOL],
    messages=[
        {"role": "user", "content": "What's the weather in Hanoi?"},
        {"role": "assistant", "content": [
            {"type": "tool_use", "id": "toolu_lab_001", "name": "get_weather", "input": {"city": "Hanoi"}}]},
        {"role": "user", "content": "Why so quiet?"},  # missing tool_result!
    ]))

print("""
SUMMARY
  400 invalid_request_error  -> fix the request         (don't retry)
  401 authentication_error   -> fix the key             (don't retry)
  403 permission_error       -> check permissions       (don't retry)
  404 not_found_error        -> fix model / endpoint    (don't retry)
  413 request_too_large      -> reduce the size         (don't retry)
  429 rate_limit_error       -> retry after retry-after + exponential backoff
  500 api_error              -> retry + backoff
  529 overloaded_error       -> retry + backoff
""")
note("The SDK already retries 408/409/429/5xx and connection errors twice (max_retries).")
note("If the tool_choice 'any' call succeeded, your model still supports it -> behavior differs by model.")
