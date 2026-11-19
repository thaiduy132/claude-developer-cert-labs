"""BƯỚC 9 – Cố tình gây lỗi để hiểu mã lỗi & chiến lược retry.

Liên quan: Câu 9, 12, 14. 4xx (trừ 408/409/429) → sửa request; 429/5xx → retry + backoff.
"""
import anthropic

from common import MODEL, client, header, note

# max_retries=0 để thấy lỗi ngay (mặc định SDK tự retry 2 lần với 408/409/429/5xx)
c = client.with_options(max_retries=0)


def try_call(label: str, fn) -> None:
    print(f"\n▶ {label}")
    try:
        fn()
        print("  ✅ Không lỗi (model này chấp nhận request)")
    # Bắt theo chuỗi CỤ THỂ → CHUNG
    except anthropic.AuthenticationError as e:
        print(f"  401 AuthenticationError → ❌ không retry, kiểm tra API key\n     {e.message}")
    except anthropic.NotFoundError as e:
        print(f"  404 NotFoundError → ❌ không retry, sửa model ID / endpoint\n     {e.message}")
    except anthropic.BadRequestError as e:
        print(f"  400 BadRequestError → ❌ không retry, SỬA REQUEST\n     {e.message}")
    except anthropic.RateLimitError as e:
        print(f"  429 RateLimitError → ✅ retry sau {e.response.headers.get('retry-after')}s, backoff")
    except anthropic.APIStatusError as e:
        hint = "✅ retry + backoff" if e.status_code >= 500 else "❌ sửa request"
        print(f"  {e.status_code} APIStatusError → {hint}\n     {e.message}")
    except anthropic.APIConnectionError:
        print("  Lỗi kết nối mạng → ✅ retry")


header("CÁC LỖI THƯỜNG GẶP")

try_call("Sai API key", lambda: anthropic.Anthropic(api_key="sk-ant-sai-key", max_retries=0).messages.create(
    model=MODEL, max_tokens=100, messages=[{"role": "user", "content": "hi"}]))

try_call("Model không tồn tại", lambda: c.messages.create(
    model="claude-khong-ton-tai", max_tokens=100, messages=[{"role": "user", "content": "hi"}]))

try_call("Mảng messages rỗng", lambda: c.messages.create(
    model=MODEL, max_tokens=100, messages=[]))

WEATHER_TOOL = {
    "name": "get_weather", "description": "Get the current weather for a city",
    "input_schema": {"type": "object", "properties": {"city": {"type": "string"}}, "required": ["city"]},
}

try_call("tool_choice 'any' (forced tool) trên model mới (Câu 9)", lambda: c.messages.create(
    model=MODEL, max_tokens=500, tools=[WEATHER_TOOL], tool_choice={"type": "any"},
    messages=[{"role": "user", "content": "What's the weather in Hanoi?"}]))

try_call("tool_use KHÔNG có tool_result tương ứng", lambda: c.messages.create(
    model=MODEL, max_tokens=500, tools=[WEATHER_TOOL],
    messages=[
        {"role": "user", "content": "What's the weather in Hanoi?"},
        {"role": "assistant", "content": [
            {"type": "tool_use", "id": "toolu_lab_001", "name": "get_weather", "input": {"city": "Hanoi"}}]},
        {"role": "user", "content": "Why so quiet?"},  # thiếu tool_result!
    ]))

print("""
BẢNG TÓM TẮT
  400 invalid_request_error  → sửa request          (không retry)
  401 authentication_error   → sửa key              (không retry)
  403 permission_error       → kiểm tra quyền       (không retry)
  404 not_found_error        → sửa model/endpoint   (không retry)
  413 request_too_large      → giảm kích thước      (không retry)
  429 rate_limit_error       → retry theo retry-after + exponential backoff
  500 api_error              → retry + backoff
  529 overloaded_error       → retry + backoff
""")
note("SDK đã tự retry 2 lần (max_retries) cho 408/409/429/5xx và lỗi kết nối.")
