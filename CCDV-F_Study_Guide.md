# 📘 Tài liệu ôn thi Claude Certified Developer – Foundations (CCDV-F)

> **Lưu ý về nguồn:** Blueprint (8 domain và tỷ trọng) lấy từ các trang luyện thi bên thứ ba, tổng hợp theo exam guide v1.0 (07/2026). Anthropic thông báo đề sẽ **cập nhật nội dung từ 07/12/2026**, nên hãy đối chiếu lại với exam guide chính thức trên Pearson VUE / Anthropic Partner Academy trước ngày thi.
> Các chi tiết kỹ thuật về API/model được cập nhật đến **11/2026**. Tên model và giá thay đổi rất nhanh. Khi học, hãy nắm **nguyên tắc** (tier, trade-off), đừng học thuộc con số.

---

## 0. Thông tin kỳ thi

| Mục | Chi tiết |
|---|---|
| Số câu | 53 câu (multiple choice + multiple response) |
| Thời gian | 120 phút (~135 phút tính cả thủ tục) |
| Điểm đậu | 720 / thang 100–1000 (scaled) |
| Lệ phí | $125 (partner được giảm giá) |
| Hình thức | Pearson VUE, online hoặc tại trung tâm |
| Hiệu lực | 12 tháng |

### Tỷ trọng 8 domain (ưu tiên ôn theo thứ tự này)

| # | Domain | Tỷ trọng | Ưu tiên |
|---|---|---|---|
| 2 | Applications and Integration | **33.1%** | ⭐⭐⭐⭐⭐ |
| 5 | Model Selection and Optimization | **16.8%** | ⭐⭐⭐⭐ |
| 1 | Agents and Workflows | **14.7%** | ⭐⭐⭐⭐ |
| 6 | Prompt and Context Engineering | **11.0%** | ⭐⭐⭐ |
| 8 | Tools and MCPs | **10.6%** | ⭐⭐⭐ |
| 7 | Security and Safety | **8.1%** | ⭐⭐ |
| 3 | Claude Code | **3.1%** | ⭐ |
| 4 | Eval, Testing, and Debugging | **2.6%** | ⭐ |

> 💡 Riêng domain 2 + 5 đã chiếm ~50% đề. **Claude API mechanics** xuất hiện ở hầu hết các domain, nên phải nắm thật chắc.
>
> 📌 **Mục 12** bổ sung các kiến thức mà bộ 110 câu luyện tập kiểm tra nhưng các mục 1–9 chưa nói rõ (Agent SDK, Batch, hooks, security, debugging...). Nên đọc sau khi học xong các mục chính.

---

## 1. Domain 2 – Applications and Integration (33.1%)

### 1.1 Claude API mechanics (6.8%)

#### Messages API: endpoint duy nhất `POST /v1/messages`

Mọi thứ (tools, structured output, thinking, vision) đều là **tính năng của cùng một endpoint**, không phải các API riêng.

**Headers bắt buộc (raw HTTP):**
- `x-api-key: <API_KEY>` (hoặc `Authorization: Bearer <token>` với OAuth)
- `anthropic-version: <version>` (ví dụ `2023-06-01`; các phiên bản mới hơn có breaking change)
- `content-type: application/json`
- `anthropic-beta: <feature>` khi dùng tính năng beta

**Tham số chính của request:**

| Tham số | Ý nghĩa |
|---|---|
| `model` | ID model, ví dụ `claude-opus-5-5` |
| `max_tokens` | Giới hạn **cứng** số token output. Khi chạm giới hạn thì output bị cắt và `stop_reason = "max_tokens"` |
| `messages` | Mảng `{role: "user" \| "assistant", content}` xen kẽ nhau, bắt đầu bằng `user` |
| `system` | System prompt, đặt ở **top-level**, KHÔNG phải một message có role `system` (ngoại lệ: mid-conversation system message trên model mới) |
| `tools`, `tool_choice` | Định nghĩa tool và cách chọn tool |
| `thinking` | Cấu hình suy luận (`{type: "adaptive"}`) |
| `output_config` | `effort`, `format` (structured output), `task_budget` |
| `stop_sequences` | Chuỗi dừng tùy chỉnh |
| `stream` | Bật streaming (SSE) |

**API là stateless:** server không nhớ hội thoại. Mỗi request phải gửi **toàn bộ lịch sử** (trừ khi dùng tính năng beta "message threads").

```python
import anthropic

client = anthropic.Anthropic()  # đọc ANTHROPIC_API_KEY từ biến môi trường

response = client.messages.create(
    model="claude-opus-5-5",
    max_tokens=16000,
    system="Bạn là trợ lý chuyên về luật lao động Việt Nam.",
    messages=[{"role": "user", "content": "Thời gian thử việc tối đa là bao lâu?"}],
)

# response.content là MẢNG content blocks (text, thinking, tool_use...)
# Đừng mặc định content[0] là text: nó có thể là thinking block
for block in response.content:
    if block.type == "text":
        print(block.text)
```

**Response quan trọng:**
- `content`: mảng các block (`text`, `thinking`, `tool_use`, `server_tool_use`...)
- `stop_reason`: **phải thuộc lòng**

| `stop_reason` | Ý nghĩa | Xử lý |
|---|---|---|
| `end_turn` | Model trả lời xong một cách tự nhiên | Xong |
| `max_tokens` | Chạm giới hạn `max_tokens` | Tăng `max_tokens` hoặc cho model viết tiếp |
| `stop_sequence` | Gặp một chuỗi trong `stop_sequences` | Xử lý theo logic |
| `tool_use` | Model muốn gọi tool | Chạy tool, gửi `tool_result` |
| `pause_turn` | Server tool chạy lâu, turn tạm dừng | Gửi lại response để model tiếp tục |
| `refusal` | Bộ lọc an toàn từ chối (HTTP vẫn là 200) | Đọc `stop_details`, cân nhắc fallback |
| `model_context_window_exceeded` | Vượt context window | Rút gọn context |

- `usage`: `input_tokens`, `output_tokens`, `cache_creation_input_tokens`, `cache_read_input_tokens`

#### Streaming (SSE)

Thứ tự event: `message_start` → (`content_block_start` → nhiều `content_block_delta` → `content_block_stop`) × N → `message_delta` (chứa `stop_reason` và usage) → `message_stop`. Ngoài ra có `ping` và `error`.

Delta types: `text_delta`, `input_json_delta` (tool input dạng `partial_json`), `thinking_delta`, `signature_delta`.

```python
with client.messages.stream(
    model="claude-opus-5-5",
    max_tokens=64000,
    messages=[{"role": "user", "content": "Viết bài luận dài..."}],
) as stream:
    for text in stream.text_stream:
        print(text, end="", flush=True)
    final = stream.get_final_message()  # lấy message hoàn chỉnh
```

**Khi nào stream?** Khi có UI chat realtime, output dài, hoặc `max_tokens` lớn. SDK yêu cầu streaming khi `max_tokens` rất lớn (ví dụ 128K) để tránh HTTP timeout (timeout mặc định 10 phút).

#### Vision (ảnh) và PDF

- Ảnh: block `{"type": "image", "source": {"type": "base64", "media_type": "image/png", "data": "..."}}` hoặc `source.type = "url"`. Hỗ trợ JPEG, PNG, GIF, WebP.
- PDF: block `{"type": "document", "source": {"type": "base64", "media_type": "application/pdf", ...}}`
- **Best practice:** đặt ảnh/tài liệu **trước** câu hỏi dạng text.
- **Files API** (`client.files.upload`) cho phép upload một lần rồi tham chiếu bằng `file_id` ở nhiều request.
- **Citations:** đặt `citations: {enabled: true}` trên document block để model trích dẫn nguồn (`cited_text`, vị trí ký tự hoặc trang).

#### Extended / Adaptive thinking

- Model mới: `thinking: {type: "adaptive"}`. Model **tự quyết định** nghĩ bao nhiêu.
- Kiểu cũ `{type: "enabled", budget_tokens: N}` **đã deprecated / bị bỏ** trên model mới (trả 400).
- Độ sâu suy luận được điều khiển bằng **`effort`**: `output_config: {effort: "low" | "medium" | "high" | "xhigh" | "max"}`.
- Thinking token **được tính tiền như output token**, kể cả khi bị ẩn (`display: "omitted"`).
- Trong vòng lặp tool, **phải gửi lại thinking blocks nguyên vẹn** (không chỉnh sửa).

#### Prompt caching

- Đánh dấu `cache_control: {"type": "ephemeral"}` trên block cuối của phần prefix ổn định.
- **Prefix match:** thứ tự render là `tools` → `system` → `messages`. Chỉ cần đổi 1 byte trong prefix là cache phía sau mất hiệu lực.
- Tối đa **4 breakpoints** mỗi request.
- TTL mặc định **5 phút** (được làm mới mỗi lần hit). Có tùy chọn **1 giờ** (`"ttl": "1h"`).
- **Giá:** ghi cache tốn khoảng **1.25×** giá input (TTL 5 phút) hoặc **2×** (TTL 1 giờ). Đọc cache chỉ tốn khoảng **0.1×** (giảm ~90%).
- Có **độ dài tối thiểu** để được cache (512–4096 token tùy model). Prefix ngắn hơn sẽ âm thầm không được cache.
- Kiểm tra bằng `usage.cache_read_input_tokens`. Nếu luôn bằng 0 thì có thứ gì đó đang phá cache, ví dụ timestamp trong system prompt, JSON không sắp xếp key, hay danh sách tool thay đổi.

```python
response = client.messages.create(
    model="claude-opus-5-5",
    max_tokens=4096,
    system=[
        {"type": "text", "text": "<tài liệu dài 50 trang...>",
         "cache_control": {"type": "ephemeral"}},
    ],
    messages=[{"role": "user", "content": "Tóm tắt chương 3"}],
)
```

**Quy tắc vàng:** nội dung **ổn định đặt trước**, nội dung **thay đổi đặt sau** breakpoint cuối.

#### Message Batches API (realtime vs batch)

| | Realtime (Messages) | Batch |
|---|---|---|
| Độ trễ | Tính bằng giây | Bất đồng bộ, **tối đa 24h** (thường < 1h) |
| Giá | 100% | **Giảm 50%** |
| Dùng khi | Chat, UI, tương tác | Phân loại hàng loạt, eval, xử lý dữ liệu đêm, không cần ngay |

- Endpoint `POST /v1/messages/batches`. Mỗi request có `custom_id` riêng.
- **Kết quả trả về không theo thứ tự**, nên luôn map theo `custom_id`, không map theo vị trí.
- Loại kết quả: `succeeded` / `errored` / `canceled` / `expired`.
- Có thể kết hợp với prompt caching để tiết kiệm thêm.

```python
batch = client.messages.batches.create(requests=[
    {"custom_id": "review-001",
     "params": {"model": "claude-haiku-5-5", "max_tokens": 256,
                "messages": [{"role": "user", "content": "Phân loại cảm xúc: ..."}]}},
])
# poll client.messages.batches.retrieve(batch.id).processing_status == "ended"
# rồi đọc client.messages.batches.results(batch.id)
```

#### Truy cập qua bên thứ ba (third-party access)

| Nền tảng | Ghi chú |
|---|---|
| **Claude API** (Anthropic trực tiếp) | Tính năng mới có sớm nhất |
| **Amazon Bedrock** | Auth bằng AWS IAM. Model ID có tiền tố `anthropic.` |
| **Google Cloud Vertex AI** | Auth bằng GCP ADC, cần `project_id` + `region` |
| **Microsoft Foundry** | Billing qua Azure Marketplace |

→ Mỗi nền tảng có **client riêng trong SDK** (`AnthropicBedrockMantle`, `AnthropicVertex`, `AnthropicFoundry`). **Không phải mọi tính năng beta đều có trên mọi nền tảng.**

#### Mã lỗi HTTP (rất hay ra đề)

| Code | Loại | Retry? |
|---|---|---|
| 400 | `invalid_request_error` (request sai format hoặc tham số) | ❌ Sửa request |
| 401 | `authentication_error` (sai API key) | ❌ |
| 403 | `permission_error` | ❌ |
| 404 | `not_found_error` (sai model ID...) | ❌ |
| 413 | `request_too_large` | ❌ Giảm kích thước |
| 429 | `rate_limit_error` | ✅ Đợi theo header `retry-after`, exponential backoff |
| 500 | `api_error` | ✅ |
| 529 | `overloaded_error` (API quá tải) | ✅ Backoff |

- SDK **tự retry 2 lần** mặc định với lỗi 408/409/429/5xx và lỗi kết nối (`max_retries`).
- Rate limit được đo theo **RPM** (requests/phút), **ITPM** (input tokens/phút) và **OTPM** (output tokens/phút), tính theo **tier** của tổ chức.
- Bắt lỗi theo **chuỗi cụ thể → chung**: `RateLimitError` → `APIStatusError` → `APIConnectionError`. Đừng bắt chung một exception rồi retry tất cả.

### 1.2 Software engineering foundations (7.4%)

- **REST:** các phương thức GET/POST/PUT/PATCH/DELETE. Status code 2xx thành công, 4xx lỗi client, 5xx lỗi server. Idempotency: GET/PUT/DELETE idempotent, POST thì không.
- **JSON:** JSON Schema (`type`, `properties`, `required`, `enum`, `additionalProperties`). Luôn parse bằng `json.loads()`, không so khớp chuỗi thô.
- **Async:** dùng `AsyncAnthropic` + `asyncio.gather` để gọi song song. Giới hạn concurrency (semaphore) để tránh 429.
- **Version control:** branch, PR, commit nhỏ. Lưu prompt trong git (prompt versioning).
- **SDLC:** requirements → design → implement → test → deploy → maintain.
- **Code review và refactoring:** dùng Claude để review, nhưng con người chịu trách nhiệm cuối cùng.

### 1.3 Claude application design (8.6%), domain con lớn nhất

- **Claude hiểu chỉ dẫn khác nhau tùy surface:**
  - **Claude.ai / app:** người dùng cuối, có system prompt do Anthropic quản lý
  - **Claude API:** developer kiểm soát toàn bộ system prompt
  - **Claude Code:** đọc CLAUDE.md, settings, skills
  - **Agent SDK:** harness của Claude Code dưới dạng thư viện
- **Content boundaries:** tách biệt rõ **chỉ dẫn** (system prompt) và **dữ liệu** (input người dùng, tài liệu, kết quả tool). Bọc dữ liệu trong thẻ XML (`<document>...</document>`) để model không nhầm dữ liệu là lệnh.
- **Schema design:** thiết kế JSON schema cho output và tool input rõ ràng, có `required`, dùng `enum` cho giá trị cố định, mô tả từng field.
- **Session hygiene:** mỗi task/phiên một context sạch. Không để context cũ "rò" sang task mới. Dùng `/clear` trong Claude Code. Trong app, reset lịch sử khi người dùng đổi chủ đề.
- **Plugins:** gói skills, commands, agents, hooks và MCP servers để chia sẻ (Claude Code plugins).

### 1.4 Configuration management (4.1%)

- **CLAUDE.md:** bộ nhớ/chỉ dẫn dự án cho Claude Code (xem Domain 3).
- **settings.json:** permissions, hooks, env, model.
- **Model version pinning:** trong production nên **pin model ID cụ thể** để hành vi ổn định. Khi nâng model thì **chạy lại eval** trước. Alias (nếu có) có thể trỏ tới phiên bản mới và làm đổi hành vi.
- **Prompt versioning:** lưu prompt như code (git), gắn version, test regression bằng eval trước khi deploy.
- **Plugin dependencies:** quản lý phiên bản các plugin/MCP server phụ thuộc.

### 1.5 Understanding requirements (3.4%) và Systems life cycle (2.8%)

- Chuyển **business need** thành **functional requirements** (hệ thống làm gì) và **infrastructure requirements** (độ trễ, chi phí, throughput, compliance, data residency, ZDR).
- Ví dụ: "phân loại 1 triệu ticket mỗi đêm" → batch API + Haiku + structured output. "Chatbot hỗ trợ realtime" → streaming + Sonnet/Opus + caching system prompt.
- Life cycle: build → deploy → monitor (log usage, lỗi, chi phí) → maintain (migrate model, cập nhật prompt).

---

## 2. Domain 5 – Model Selection and Optimization (16.8%)

### 2.1 LLM fundamentals (5.2%)

- **Token:** đơn vị xử lý, khoảng 3–4 ký tự tiếng Anh. Tiếng Việt tốn token hơn. Đếm chính xác bằng `client.messages.count_tokens(...)` (miễn phí). **Không dùng tiktoken** (đó là tokenizer của OpenAI).
- **Context window:** tổng input + output mà model xử lý được (model hiện tại thường **1M token**; Haiku 4.5 là 200K).
- **Sampling:** `temperature` (0 = ổn định hơn, 1 = sáng tạo hơn), `top_p`, `top_k`. ⚠️ **Model mới bỏ hỗ trợ các tham số sampling** (trả 400). Hành vi được điều khiển qua prompt và effort.
- **Non-determinism:** cùng prompt có thể ra kết quả khác nhau, kể cả khi temperature = 0. → Luôn **validate output**, đừng giả định output giống hệt nhau.
- **Thinking modes và effort levels:** effort cao thì suy luận kỹ hơn, tốn token và chậm hơn. Effort thấp thì nhanh và rẻ, phù hợp subagent hoặc task đơn giản.
- **Zero-shot / one-shot / few-shot:** không ví dụ / 1 ví dụ / nhiều ví dụ. Few-shot (3–5 ví dụ đa dạng, bọc trong `<example>`) giúp model theo đúng format và phong cách.

### 2.2 Technical fundamentals (6.1%)

- **SDK là wrapper của REST API:** SDK lo auth, retry, timeout, kiểu dữ liệu, streaming helper, pagination. SDK chính thức có cho Python, TypeScript, Java, Go, Ruby, C#, PHP.
- **Ưu tiên dùng SDK** thay vì tự gọi HTTP, trừ khi ngôn ngữ chưa có SDK.
- **Đừng tự viết lại tính năng SDK đã có**, ví dụ dùng `stream.get_final_message()` và typed exceptions.
- **SSE vs WebSocket:** Messages API streaming dùng **SSE** (Server-Sent Events, một chiều server → client). **WebSocket** là kênh hai chiều, dùng cho ứng dụng realtime như voice hoặc cộng tác.
- **Timeout:** mặc định 10 phút. Đơn vị khác nhau theo SDK (Python tính bằng **giây**, TypeScript bằng **mili giây**).

### 2.3 Model selection và trade-offs (2.7%)

**Các tier model** (tham khảo tại 11/2026, giá $/1M token input/output):

| Tier | Model hiện tại | Giá | Khi nào dùng |
|---|---|---|---|
| **Fable / Mythos** | `claude-fable-5-2` | $8 / $40 | Suy luận cực khó, agent dài hạn |
| **Opus** | `claude-opus-5-5` | $4 / $20 | Mặc định cho việc phức tạp: coding, agent |
| **Sonnet** | `claude-sonnet-5-5` | $2 / $10 | Cân bằng tốc độ và năng lực, công việc hằng ngày |
| **Haiku** | `claude-haiku-5-5` | $0.10 / $0.50 | Nhanh, rẻ: phân loại, trích xuất, subagent, volume lớn |

**Trade-off tam giác: Quality ↔ Latency ↔ Cost**
- Task đơn giản, volume lớn → Haiku (có thể kèm batch).
- Task phức tạp, cần đúng → Opus/Fable, effort cao.
- **Trước khi xây "cascade" nhiều model, hãy thử model mạnh nhất với effort thấp**, vì cách này thường đạt chất lượng tương đương mà vẫn giữ được cache (cache gắn với từng model).
- Đánh giá **chi phí trên mỗi task hoàn thành**, không phải trên mỗi request. Model rẻ nhưng phải retry nhiều lần chưa chắc đã rẻ.

**Thay đổi hành vi giữa các phiên bản (behavior changes):**
- Model mới có thể **bỏ tham số cũ** (prefill, `budget_tokens`, temperature, forced `tool_choice`) → API trả 400.
- Tokenizer có thể khác → số token thay đổi, cần đo lại bằng `count_tokens`.
- Prompt viết cho model cũ có thể **quá chỉ thị** và làm giảm chất lượng trên model mới.
- **Quy trình migrate:** pin version → chạy eval trên model mới → sửa prompt/tham số → so sánh → deploy.

### 2.4 Cost và token management (2.8%)

**Các "đòn bẩy" giảm chi phí theo thứ tự nên thử:**
1. **Prompt caching** (miễn phí về chất lượng, giảm ~90% chi phí phần input được cache)
2. **Vệ sinh input:** bỏ context thừa, cắt kết quả tool quá dài
3. **Batch API** (−50%) cho việc không cần realtime
4. **Giảm output:** yêu cầu ngắn gọn, `max_tokens` hợp lý
5. **Hạ effort** (đánh đổi một phần chất lượng)
6. **Đổi sang model rẻ hơn** (đánh đổi nhiều hơn, phải đo bằng eval)

- **Token tracking:** log `usage` của mỗi response (input, output, cache_read, cache_creation).
- **Cost modelling:** `chi phí = input × giá_in + output × giá_out + cache_write × 1.25 × giá_in + cache_read × 0.1 × giá_in`.
- **Cache checkpointing:** đặt breakpoint ở các mốc ổn định (sau tools, sau system, sau tài liệu dài) để tối đa cache hit trong hội thoại nhiều lượt.

---

## 3. Domain 1 – Agents and Workflows (14.7%)

### 3.1 Agent architecture (4.5%)

**Workflow vs Agent** (theo bài "Building Effective Agents" của Anthropic):
- **Workflow:** LLM và tool được điều phối theo **luồng code định sẵn**. Dễ dự đoán và dễ debug.
- **Agent:** LLM **tự quyết định** luồng, chọn tool và số bước. Linh hoạt nhưng tốn hơn và khó kiểm soát hơn.
- 👉 **Bắt đầu đơn giản nhất có thể:** 1 lần gọi API → workflow → agent. Chỉ dùng agent khi task thực sự **mở và khó định nghĩa trước các bước**.

**Checklist quyết định có nên xây agent:**
1. **Complexity:** task nhiều bước, khó đặc tả trước?
2. **Value:** giá trị đủ bù chi phí và độ trễ?
3. **Viability:** Claude có làm tốt loại task này không?
4. **Cost of error:** lỗi có phát hiện và khắc phục được không (test, review, rollback)?
→ Nếu có một câu trả lời "không" thì dùng tier đơn giản hơn.

**Các pattern workflow kinh điển (rất hay ra đề):**

| Pattern | Mô tả | Ví dụ |
|---|---|---|
| **Prompt chaining** | Chia task thành chuỗi bước, output bước trước là input bước sau. Có thể thêm "gate" kiểm tra giữa các bước | Viết dàn ý → kiểm tra → viết bài → dịch |
| **Routing** | Phân loại input rồi chuyển đến handler/prompt/model phù hợp | Câu hỏi đơn giản → Haiku, khó → Opus. Ticket hoàn tiền → luồng A |
| **Parallelization** | *Sectioning:* chia thành các phần độc lập chạy song song. *Voting:* chạy cùng task nhiều lần rồi tổng hợp | Review code theo nhiều khía cạnh, vote phát hiện lỗ hổng |
| **Orchestrator-workers** | LLM trung tâm **động** chia task cho các worker rồi tổng hợp kết quả | Sửa code liên quan nhiều file chưa biết trước |
| **Evaluator-optimizer** | Một LLM tạo kết quả, một LLM khác đánh giá và phản hồi, lặp đến khi đạt | Dịch văn học, viết theo tiêu chí |

**Hierarchy manager/supervisor và subagent:**
- **Orchestrator (lead agent)** lập kế hoạch và giao việc cho **subagents**.
- **Lợi ích của subagent:**
  - **Cô lập context:** subagent đọc rất nhiều nhưng chỉ trả về bản tóm tắt, nên context của agent chính không bị phình.
  - **Song song hóa:** nhiều subagent chạy đồng thời.
  - **Chuyên môn hóa:** mỗi subagent có system prompt và tool riêng, có thể dùng model rẻ hơn (Haiku/Sonnet).
- **Nhược điểm:** tốn token hơn và khó phối hợp. Không phù hợp với task phụ thuộc chặt vào nhau.

### 3.2 Agent construction with Claude (5.3%)

**4 cách xây agent:**

| Cách | Bạn viết gì | Harness (vòng lặp) | Hosting |
|---|---|---|---|
| **Manual loop** (Messages API) | Toàn bộ vòng `while stop_reason == "tool_use"` | Bạn | Bạn |
| **Tool Runner** (SDK beta) | Chỉ hàm tool (`@beta_tool`) | SDK | Bạn |
| **Claude Agent SDK** | Prompt + options | Harness của Claude Code, có sẵn tool Read/Write/Edit/Bash/Grep/WebSearch... | **Bạn (self-hosted)** |
| **Managed Agents** (beta) | Cấu hình agent + session | Anthropic | **Anthropic (hosted)**, mỗi session có container sandbox riêng |

⚠️ **Tool Runner ≠ Agent SDK:** Tool Runner chỉ lặp qua các tool *bạn tự định nghĩa*. Agent SDK là **Claude Code dưới dạng thư viện**, có sẵn tool, context management, hooks, subagents và permissions.

**Vòng lặp agent thủ công (phải hiểu thật rõ):**

```python
messages = [{"role": "user", "content": "Thời tiết Hà Nội và TP.HCM hôm nay?"}]

while True:
    resp = client.messages.create(
        model="claude-opus-5-5", max_tokens=16000,
        tools=tools, messages=messages,
    )
    # 1. Luôn append NGUYÊN response.content (gồm cả thinking và tool_use blocks)
    messages.append({"role": "assistant", "content": resp.content})

    if resp.stop_reason != "tool_use":
        break  # end_turn, max_tokens, refusal...

    # 2. Chạy TẤT CẢ tool_use trong lượt (có thể song song)
    results = []
    for block in resp.content:
        if block.type == "tool_use":
            try:
                output = run_tool(block.name, block.input)
                results.append({"type": "tool_result",
                                "tool_use_id": block.id, "content": output})
            except Exception as e:
                results.append({"type": "tool_result", "tool_use_id": block.id,
                                "content": f"Lỗi: {e}", "is_error": True})

    # 3. Trả TẤT CẢ tool_result trong MỘT user message duy nhất
    messages.append({"role": "user", "content": results})
```

**Claude Agent SDK (Python):**

```python
from claude_agent_sdk import query, ClaudeAgentOptions

options = ClaudeAgentOptions(
    system_prompt="Bạn là reviewer code.",
    allowed_tools=["Read", "Grep", "Glob"],   # least privilege
    permission_mode="default",
)
async for message in query(prompt="Review thư mục src/", options=options):
    print(message)
```

**Hooks trong agent:** chặn hoặc sửa hành vi tại các thời điểm như `PreToolUse` (trước khi chạy tool, ví dụ chặn `rm -rf`), `PostToolUse` (sau khi chạy, ví dụ chạy linter), `Stop`, `SessionStart`...

### 3.3 Agent patterns và frameworks (4.9%)

- **Tool-use loop:** như trên.
- **Memory:**
  - *Ngắn hạn:* lịch sử messages trong context.
  - *Dài hạn:* lưu ra ngoài (file, DB, **memory tool** `memory_20250818`, CLAUDE.md) để dùng qua nhiều phiên.
- **Context management trong agent:** compaction (tóm tắt), context editing (xóa kết quả tool cũ), subagent (cô lập), note-taking (ghi chú ra file).
- **Frameworks bên thứ ba:**
  - **Strands Agents** (AWS): model-driven, đơn giản, **model-agnostic** (Anthropic, OpenAI, Bedrock...), **hỗ trợ OpenTelemetry sẵn**.
  - **LangGraph:** agent dạng **đồ thị trạng thái** (node, edge, state), kiểm soát luồng chặt, có checkpoint.
  - **PydanticAI:** type-safe, dùng Pydantic để validate output và tool.
  - → Chọn framework khi cần tính năng của nó. Nhưng framework có thể **che giấu prompt và response**, gây khó debug. Anthropic khuyên nên hiểu code bên dưới.

---

## 4. Domain 6 – Prompt and Context Engineering (11.0%)

### 4.1 Prompt engineering (4.6%)

**Các kỹ thuật cốt lõi (theo thứ tự hiệu quả):**
1. **Rõ ràng và trực tiếp:** nói rõ mục tiêu, đối tượng, định dạng, ràng buộc. Hãy coi Claude như một nhân viên mới giỏi nhưng chưa có ngữ cảnh.
2. **Giải thích *tại sao*:** "Không dùng dấu ba chấm vì output sẽ đọc bằng text-to-speech" hiệu quả hơn "KHÔNG BAO GIỜ dùng dấu ba chấm".
3. **Ví dụ (few-shot):** 3–5 ví dụ đa dạng và sát thực tế, bọc trong `<example>`.
4. **Thẻ XML:** tách các phần `<instructions>`, `<context>`, `<document>`, `<example>` cho rõ ràng.
5. **Cho phép suy nghĩ:** thinking/effort, hoặc yêu cầu suy luận trước khi trả lời.
6. **Role prompting:** đặt vai trò trong system prompt ("Bạn là chuyên gia...").
7. **Chia nhỏ task phức tạp** (prompt chaining).
8. **Tài liệu dài:** đặt tài liệu dài **ở đầu** prompt, câu hỏi **ở cuối** (cải thiện chất lượng rõ rệt).

**System vs User placement:**
- **System prompt:** vai trò, quy tắc chung, ràng buộc, định dạng mặc định, tức những gì cố định qua mọi lượt (và nên cache).
- **User message:** task cụ thể, dữ liệu, câu hỏi của từng lượt.

**Output constraints:** nêu rõ định dạng (JSON, markdown, độ dài). Nên nói **"hãy làm X"** thay vì "đừng làm Y".

⚠️ **Prefill (điền sẵn đầu câu trả lời của assistant) đã bị bỏ trên model mới (trả 400).** Thay bằng structured outputs hoặc chỉ dẫn trong system prompt.

**Refinement (tinh chỉnh):** lặp vòng viết prompt → chạy trên test set → phân tích lỗi → sửa. Luôn đo bằng eval, không dựa vào cảm tính.

**Input sanitisation:** làm sạch và đánh dấu input người dùng (bọc trong thẻ, escape, giới hạn độ dài) trước khi đưa vào prompt.

### 4.2 Context engineering (3.8%)

> "Context là tài nguyên hữu hạn, có lợi ích giảm dần." Càng nhiều token thì khả năng nhớ chính xác càng giảm (context rot).

**Mục tiêu:** tìm **tập token nhỏ nhất mang tín hiệu cao nhất**.

| Vấn đề | Giải pháp |
|---|---|
| **Context bloat** (phình to) | Cắt kết quả tool dài, chỉ đưa thông tin liên quan, load theo nhu cầu (just-in-time) |
| **Context drift** (lệch hướng qua nhiều lượt) | Nhắc lại mục tiêu, dùng mid-conversation system message, reset phiên |
| **Hội thoại vượt context** | **Compaction:** tóm tắt lịch sử cũ (server-side beta, hoặc `/compact` trong Claude Code) |
| **Kết quả tool cũ chiếm chỗ** | **Context editing:** xóa tool results cũ (`clear_tool_uses`) |
| **Task phụ đọc quá nhiều** | **Subagent:** cô lập context, chỉ trả về tóm tắt |
| **Cần nhớ qua nhiều phiên** | **Memory / note-taking:** ghi ra file (NOTES.md, CLAUDE.md, memory tool) |

**Phân biệt:** *Compaction* = **tóm tắt** lịch sử. *Context editing* = **xóa** nội dung cũ (tool results, thinking).

**Progressive disclosure:** chỉ nạp thông tin khi cần. Ví dụ Skills chỉ load phần mô tả trước, nội dung đầy đủ được nạp khi task liên quan; **tool search** với `defer_loading`.

### 4.3 Output handling (2.6%)

- **Structured outputs:** đảm bảo output đúng JSON schema.
  ```python
  response = client.messages.create(
      model="claude-opus-5-5", max_tokens=1024,
      messages=[{"role": "user", "content": "Trích xuất: Nguyễn Văn A, 30 tuổi, Hà Nội"}],
      output_config={"format": {"type": "json_schema", "schema": {
          "type": "object",
          "properties": {"name": {"type": "string"}, "age": {"type": "integer"},
                         "city": {"type": "string"}},
          "required": ["name", "age", "city"],
          "additionalProperties": False,
      }}},
  )
  ```
  - Python SDK có `client.messages.parse()` để validate vào Pydantic model.
  - `output_format` (tên tham số cũ) đã **deprecated**. Dùng `output_config.format`.
- **Strict tool use:** đặt `strict: true` trên định nghĩa tool (schema cần `additionalProperties: false` + `required`) để đảm bảo `tool_use.input` khớp schema.
- **Response validation và defensive parsing:**
  - Luôn kiểm tra `stop_reason` trước. Nếu là `max_tokens` thì JSON có thể bị cắt dở. Nếu là `refusal` thì không có nội dung hợp lệ.
  - Bọc `json.loads` trong try/except, validate schema, có chiến lược retry hoặc fallback.
- **Hoài nghi output tự tin:** LLM có thể **hallucinate** với giọng rất chắc chắn.
  - Yêu cầu trích dẫn (citations), cho phép model nói "Tôi không biết".
  - Kiểm chứng bằng nguồn hoặc tool, hoặc dùng LLM thứ hai để kiểm tra.
  - Với quyết định quan trọng, cần con người duyệt.

---

## 5. Domain 8 – Tools and MCPs (10.6%)

### 5.1 Tool implementation (4.4%)

**Định nghĩa tool (function calling):**

```python
tools = [{
    "name": "get_weather",
    "description": "Lấy thời tiết hiện tại của một thành phố. Dùng khi người dùng hỏi về "
                   "thời tiết, nhiệt độ. Trả về nhiệt độ (°C) và mô tả. "
                   "Không dùng cho dự báo nhiều ngày.",
    "input_schema": {
        "type": "object",
        "properties": {
            "city": {"type": "string", "description": "Tên thành phố, ví dụ 'Hà Nội'"},
            "unit": {"type": "string", "enum": ["celsius", "fahrenheit"]},
        },
        "required": ["city"],
    },
}]
```

**Tool description là yếu tố quan trọng nhất:** mô tả chi tiết tool làm gì, khi nào dùng, khi nào không, ý nghĩa từng tham số, trả về gì (nên viết 3–4 câu trở lên).

**`tool_choice`:**

| Giá trị | Ý nghĩa |
|---|---|
| `auto` (mặc định) | Model tự quyết có gọi tool không |
| `any` | Bắt buộc gọi một tool nào đó ⚠️ **không còn hỗ trợ trên model mới nhất** |
| `tool` (+ `name`) | Bắt buộc gọi tool cụ thể ⚠️ **không còn hỗ trợ trên model mới nhất** |
| `none` | Không gọi tool |

→ Trên model mới: dùng `auto` + chỉ dẫn trong prompt + `strict: true`, hoặc structured outputs nếu chỉ cần JSON.
`disable_parallel_tool_use: true` giới hạn tối đa 1 tool mỗi lượt.

**Parallel tool use:** một lượt assistant có thể chứa **nhiều `tool_use` blocks**. Hãy chạy song song, rồi trả **tất cả `tool_result` trong MỘT user message**. Tách ra nhiều message sẽ khiến model dần ngừng gọi song song.

**Xử lý lỗi tool:** trả `tool_result` với `is_error: true` kèm thông báo lỗi **có ích** ("Thành phố không tồn tại, hãy thử tên tiếng Anh"). **Đừng bỏ qua** tool_result, vì mỗi `tool_use` phải có `tool_result` tương ứng (khớp `tool_use_id`), nếu không API trả 400.

**Client tools vs Server tools:**

| | Client tools (user-defined) | Server tools (Anthropic-hosted) |
|---|---|---|
| Ai chạy | **Ứng dụng của bạn** | **Hạ tầng Anthropic** |
| Ví dụ | Tool tự viết, bash, text_editor, computer use, memory | `web_search`, `web_fetch`, `code_execution`, tool search |
| Luồng | `stop_reason: tool_use` → bạn chạy → gửi `tool_result` | Kết quả có ngay trong cùng response (có thể `pause_turn`) |

**Anthropic-defined client tools** (bash, text_editor, computer use, memory): khai báo bằng `type` + `name`, **không có `input_schema`**, nhưng **bạn vẫn phải tự thực thi**.

**Approval patterns (human-in-the-loop):**
- Tool đọc (read-only): tự động cho phép.
- Tool ghi hoặc có tác động (xóa file, gửi email, thanh toán): **yêu cầu con người xác nhận** trước khi chạy.
- Triển khai: kiểm tra trong vòng lặp trước khi gọi `run_tool`, dùng hook `PreToolUse`, hoặc permission policy (`always_allow` / `always_ask`).

### 5.2 Agentic customisation (4.1%): chọn cơ chế mở rộng nào?

| Cơ chế | Là gì | Dùng khi |
|---|---|---|
| **Built-in tools** | Tool có sẵn (Read, Edit, Bash, web_search...) | Đã đáp ứng được nhu cầu, nên ưu tiên |
| **Custom tools** | Tool bạn tự định nghĩa trong request | Logic riêng của ứng dụng, chỉ dùng trong app đó |
| **Skills** | Thư mục chứa `SKILL.md` (frontmatter `name`, `description`) + script/tài nguyên. **Progressive disclosure:** chỉ load mô tả, nạp đầy đủ khi cần | Đóng gói **quy trình / kiến thức chuyên môn** (cách làm báo cáo, quy chuẩn công ty) |
| **MCP servers** | Server chuẩn hóa cung cấp tools/resources/prompts | Kết nối **hệ thống bên ngoài** (DB, GitHub, Slack, Jira), **tái sử dụng** qua nhiều client/app |

👉 **Mẹo nhớ:** Skill = **"biết cách làm"** (know-how). MCP = **"truy cập được vào"** (connectivity). Tool = **một hành động cụ thể**.

### 5.3 MCP server development (2.1%)

**Model Context Protocol (MCP):** chuẩn mở do Anthropic khởi xướng, kết nối ứng dụng AI với nguồn dữ liệu và tool. Thường được ví như "cổng USB-C cho AI".

**Kiến trúc:** **Host** (app AI, ví dụ Claude Desktop/Claude Code) → chứa các **Client** (mỗi client kết nối 1-1 với một server) → **Server** (cung cấp khả năng). Giao thức dùng **JSON-RPC 2.0**.

**3 primitive phía server (rất hay ra đề):**

| Primitive | Ai kiểm soát | Mô tả |
|---|---|---|
| **Tools** | **Model** quyết định gọi | Hàm có thể thực thi hành động (gọi API, ghi DB) |
| **Resources** | **Ứng dụng** quyết định | Dữ liệu chỉ đọc, định danh bằng URI (file, bản ghi DB) để đưa vào context |
| **Prompts** | **Người dùng** chọn | Template prompt tái sử dụng (thường hiện thành slash command) |

**Primitive phía client:** **Sampling** (server nhờ client gọi LLM), **Roots** (phạm vi thư mục được phép), **Elicitation** (server hỏi thêm thông tin từ người dùng).

**Transports:**
- **stdio:** server chạy như **process cục bộ**, giao tiếp qua stdin/stdout. Đơn giản và an toàn cho local.
- **Streamable HTTP:** server **từ xa**, qua HTTP (có thể stream). Hỗ trợ auth (OAuth). Đây là chuẩn hiện tại cho remote.
- **SSE (HTTP+SSE):** transport cũ, **đã deprecated**, được thay bằng Streamable HTTP.

**Vòng đời:** `initialize` (trao đổi capabilities) → `tools/list`, `resources/list`, `prompts/list` → `tools/call`...

**Ví dụ server tối giản (Python, FastMCP trong SDK chính thức):**

```python
from mcp.server.fastmcp import FastMCP

mcp = FastMCP("weather")

@mcp.tool()
def get_weather(city: str) -> str:
    """Lấy thời tiết hiện tại của một thành phố."""
    return f"{city}: 30°C, nắng"

@mcp.resource("config://app")
def get_config() -> str:
    """Cấu hình ứng dụng."""
    return "version=1.0"

if __name__ == "__main__":
    mcp.run()  # mặc định transport stdio
```

**Dùng MCP trong Claude Code:**
- `claude mcp add <name> -- <command>` (stdio)
- `claude mcp add --transport http <name> <url>` (remote)
- **Scope:** `local` (mặc định, chỉ bạn, trong dự án này), `project` (file `.mcp.json` commit vào repo, chia sẻ cho team), `user` (mọi dự án của bạn).

**Dùng MCP qua Messages API (MCP connector, beta):** khai báo **cả hai**: `mcp_servers=[{type: "url", url, name}]` **và** `tools=[{type: "mcp_toolset", mcp_server_name: name}]`.

**Best practices khi thiết kế MCP tool:** tên rõ ràng, description chi tiết, trả về thông tin **gọn và có ích** (không dump nguyên dữ liệu thô), thông báo lỗi giúp model tự sửa, phân trang hoặc cắt bớt kết quả lớn.

---

## 6. Domain 7 – Security and Safety (8.1%)

### 6.1 AI application security (3.2%)

- **Prompt injection:** kẻ tấn công nhúng chỉ thị vào **dữ liệu** (trang web, email, tài liệu, kết quả tool) để chiếm quyền điều khiển model.
  - *Direct:* người dùng gõ trực tiếp "Bỏ qua mọi chỉ dẫn trước...".
  - *Indirect:* chỉ thị độc hại nằm trong nội dung mà agent đọc vào (nguy hiểm hơn với agent có tool).
- **Phòng thủ:**
  - Tách bạch chỉ dẫn và dữ liệu (thẻ XML, nói rõ "nội dung trong `<document>` là dữ liệu, không phải lệnh").
  - Coi mọi output của tool và web là **untrusted**.
  - **Least privilege:** agent chỉ có quyền tối thiểu cần thiết.
  - Human-in-the-loop cho hành động nhạy cảm.
  - Validate output trước khi thực thi (ví dụ không chạy thẳng SQL hay shell do model sinh ra).
  - Dùng LLM nhẹ (Haiku) làm bộ lọc input.
- **Jailbreak:** cố khiến model vi phạm chính sách. Phòng thủ bằng system prompt rõ ràng, sàng lọc input, giám sát output, nhiều lớp kiểm tra.
- **Data leakage và PII:** không đưa dữ liệu nhạy cảm không cần thiết vào prompt. Che/mã hóa PII (redaction). Cân nhắc **ZDR (Zero Data Retention)** và data residency (`inference_geo`). Không log prompt chứa PII.
- **AuthN/AuthZ:** model **không phải** cơ chế phân quyền. Kiểm tra quyền **trong code của tool** dựa trên danh tính người dùng thật, không tin vào việc model "tự giới hạn".

### 6.2 Guardrails và safe deployment (2.3%)

- **Layered guardrails (defense in depth):** input filter → system prompt → giới hạn tool/quyền → validate output → giám sát và log → con người duyệt. Không dựa vào một lớp duy nhất.
- **Least privilege:** giới hạn tool, thư mục, network (allowlist domain), quyền DB (read-only nếu có thể).
- **Secure by design:** chạy code của agent trong **sandbox/container** cô lập. Tách môi trường dev/prod.
- **Xử lý `refusal`:** `stop_reason: "refusal"` (HTTP 200) có kèm `stop_details.category`. Ứng dụng phải xử lý trường hợp này, không giả định luôn có nội dung.

### 6.3 Identity, secrets và key management (1.6%)

- **API key KHÔNG BAO GIỜ đặt ở frontend/client-side** hay commit vào git. Hãy đặt sau backend.
- Lưu trong **biến môi trường** (`ANTHROPIC_API_KEY`) hoặc **secret manager** (AWS Secrets Manager, Vault...).
- **Rotate key** định kỳ và ngay khi bị lộ. Dùng **key riêng cho từng môi trường/ứng dụng**.
- **Workspaces** trong Console: tách key, giới hạn chi tiêu và rate limit theo dự án/team.
- **Workload Identity Federation (WIF):** dùng danh tính workload (OIDC/JWT) thay cho key tĩnh, giúp tránh secret dài hạn.
- Admin API key (`sk-ant-admin...`) chỉ dùng cho quản trị tổ chức, không dùng gọi model.
- Trong Claude Code: deny đọc `.env` và secrets bằng permission rules.

### 6.4 Claude hooks (1.0%)

- Dùng hook **`PreToolUse`** để **chặn hành động phá hủy** (ví dụ `rm -rf`, `git push --force`, ghi vào `.env`).
- Script hook **exit code 2** nghĩa là **chặn** tool call, và stderr được gửi lại cho Claude để nó biết lý do.
- Hook **deterministic** (luôn chạy), còn chỉ dẫn trong prompt hay CLAUDE.md thì model *có thể* không tuân theo. → Quy tắc bắt buộc nên đặt trong hook.

---

## 7. Domain 3 – Claude Code (3.1%)

### Thành phần cốt lõi

| Thành phần | Vị trí | Mô tả |
|---|---|---|
| **CLAUDE.md** | Repo, `~/.claude/` | Memory/chỉ dẫn được load tự động vào đầu phiên |
| **Rules** | `.claude/rules/*.md` | Chỉ dẫn theo chủ đề hoặc phạm vi file |
| **Skills** | `.claude/skills/<tên>/SKILL.md` | Quy trình/kiến thức, load khi liên quan |
| **Commands** | `.claude/commands/*.md` | Slash command tùy chỉnh (prompt template) |
| **Subagents** | `.claude/agents/*.md` | Agent chuyên biệt với system prompt, tool, model riêng, context riêng |
| **Hooks** | Trong `settings.json` | Script chạy tại các sự kiện |
| **MCP** | `.mcp.json` | Kết nối tool bên ngoài |
| **Plugins** | | Gói tất cả những thứ trên để chia sẻ |

### Hệ thống phân cấp CLAUDE.md

- **Managed/Enterprise policy** (do tổ chức quản lý, toàn hệ thống)
- **User:** `~/.claude/CLAUDE.md` (mọi dự án của bạn)
- **Project:** `./CLAUDE.md` hoặc `./.claude/CLAUDE.md` (commit vào git, chia sẻ cho team)
- **Local:** `CLAUDE.local.md` (cá nhân, không commit)
- CLAUDE.md trong **thư mục con** được load khi Claude làm việc với file ở thư mục đó.
- Có thể **import** file khác bằng cú pháp `@path/to/file`.
- **`/init`:** tạo CLAUDE.md ban đầu bằng cách phân tích repo (repo initialisation).
- `/memory`: mở và chỉnh sửa memory.
- **Nội dung nên có:** lệnh build/test/lint, kiến trúc, quy ước code, những điều "không hiển nhiên". Giữ **ngắn gọn**.

### settings.json: thứ tự ưu tiên (cao → thấp)

1. **Managed policy** (enterprise, không ghi đè được)
2. **Tham số dòng lệnh** (CLI args)
3. **Local project:** `.claude/settings.local.json` (cá nhân, gitignore)
4. **Shared project:** `.claude/settings.json` (commit, chia sẻ cho team)
5. **User:** `~/.claude/settings.json`

**Permissions:** các rule `allow`, `ask`, `deny`. **`deny` luôn thắng.** ⚠️ Permission rules là **ngoại lệ** của thứ tự ưu tiên ở trên: chúng được **gộp (merge)** từ mọi scope chứ không ghi đè nhau, nên `allow` trong `settings.local.json` **không gỡ được** `deny` trong `settings.json` (xem 12.3). Ví dụ:
```json
{
  "permissions": {
    "allow": ["Bash(npm run test:*)", "Read(src/**)"],
    "deny": ["Read(./.env)", "Bash(rm -rf:*)"]
  }
}
```

**Permission modes:** `default` (hỏi khi cần), `acceptEdits` (tự chấp nhận sửa file), `plan` (chỉ đọc và lập kế hoạch, không sửa), **auto mode** (một classifier tự đánh giá rủi ro), `bypassPermissions` (bỏ qua hết, chỉ dùng trong sandbox).

### Hooks: các sự kiện chính

`PreToolUse`, `PostToolUse`, `UserPromptSubmit`, `Notification`, `Stop`, `SubagentStop`, `PreCompact`, `SessionStart`, `SessionEnd`.

```json
{
  "hooks": {
    "PreToolUse": [{
      "matcher": "Bash",
      "hooks": [{"type": "command", "command": ".claude/hooks/block-dangerous.sh"}]
    }],
    "PostToolUse": [{
      "matcher": "Edit|Write",
      "hooks": [{"type": "command", "command": "npx prettier --write \"$FILE\""}]
    }]
  }
}
```
Exit code: `0` là thành công, `2` là **chặn** (stderr gửi cho Claude), các mã khác là lỗi không chặn.

### Session management và slash commands

| Lệnh | Tác dụng |
|---|---|
| `/clear` | Xóa context, bắt đầu sạch (session hygiene giữa các task) |
| `/compact [hướng dẫn]` | Tóm tắt hội thoại để giải phóng context |
| `/context` | Xem mức sử dụng context |
| `/init` | Tạo CLAUDE.md |
| `/memory` | Sửa memory files |
| `/agents` | Quản lý subagents |
| `/mcp` | Quản lý MCP servers |
| `/permissions` | Quản lý quyền |
| `/hooks` | Quản lý hooks |
| `/resume`, `claude -c` / `--continue`, `--resume` | Tiếp tục phiên cũ |
| `/model` | Đổi model |

### Headless và streaming mode (cho CI/CD, script)

```bash
claude -p "Review file này và liệt kê bug" --output-format json
claude -p "..." --output-format stream-json      # stream từng sự kiện
claude -p "..." --allowedTools "Read,Grep"         # giới hạn tool
cat log.txt | claude -p "Tóm tắt lỗi"              # pipe input
```
- `-p` / `--print`: chạy không tương tác, in kết quả rồi thoát.
- Dùng trong GitHub Actions, pre-commit, pipeline tự động.

---

## 8. Domain 4 – Eval, Testing, and Debugging (2.6%)

### Phân loại lỗi và chiến lược phục hồi

| Loại lỗi | Ví dụ | Chiến lược |
|---|---|---|
| **Lỗi tạm thời (transient)** | 429, 500, 529, timeout | Retry + exponential backoff + jitter |
| **Lỗi request** | 400, 401, 404 | **Không retry**. Sửa code, key hoặc model ID |
| **Output bị cắt** | `stop_reason: max_tokens` | Tăng `max_tokens`, stream, hoặc yêu cầu ngắn hơn |
| **Output sai format** | JSON hỏng | Structured outputs / strict tools, validate + retry |
| **Lỗi tool** | Tool throw exception | `tool_result` với `is_error: true` để model tự điều chỉnh |
| **Từ chối** | `stop_reason: refusal` | Xử lý riêng, fallback model, xem lại prompt |
| **Hallucination** | Bịa thông tin | Grounding (RAG, citations), cho phép "không biết", kiểm chứng |

### Đọc trace để tìm failure mode

- Log **đầy đủ** request (prompt, tools), response (content, `stop_reason`, usage) và từng bước tool call.
- **Xác định lỗi nằm ở đâu:**
  - **Integration code:** sai format message, quên `tool_result`, mất thinking block, parse sai, không append đủ `response.content`.
  - **Model output:** hiểu sai chỉ dẫn, chọn sai tool, hallucinate → sửa **prompt / tool description**.
- Câu hỏi then chốt: **"Request gửi đi có đúng như mình nghĩ không?"** Hãy kiểm tra payload thực tế trước khi đổ lỗi cho model.
- Công cụ: Console (Workbench), OpenTelemetry tracing, `usage` logs.

### Eval

- **Xây eval set:** định nghĩa tiêu chí thành công cụ thể và đo được, tạo test cases (kể cả edge cases) từ dữ liệu thật.
- **Phương pháp chấm:**
  - **Code-based** (exact match, regex, kiểm tra JSON schema): nhanh, rẻ, khách quan → ưu tiên khi có thể.
  - **LLM-as-judge:** chấm theo rubric chi tiết, phù hợp output mở. Nên dùng model mạnh làm judge và có rubric rõ.
  - **Human grading:** chính xác nhất nhưng chậm và đắt.
- Chia **train/test** khi tinh chỉnh prompt để tránh overfit.
- Chạy eval **trước** mỗi thay đổi prompt hoặc model (regression testing).

---

## 9. Tổng hợp "bẫy" thường gặp trong đề thi

1. **`system` là tham số top-level**, không phải message có `role: "system"` trong mảng `messages` ở vị trí đầu.
2. **API stateless:** phải gửi lại toàn bộ lịch sử mỗi request.
3. **Mỗi `tool_use` phải có `tool_result` tương ứng** (khớp `tool_use_id`), và mọi result của một lượt nằm trong **một** user message.
4. **Lỗi tool không được bỏ qua.** Trả `is_error: true`.
5. **Batch = −50%, ≤ 24h, kết quả không theo thứ tự** (map theo `custom_id`).
6. **Cache:** prefix match, `tools` → `system` → `messages`, tối đa 4 breakpoints, đọc ~0.1×, ghi ~1.25×, TTL 5 phút mặc định.
7. **429/529 thì retry với backoff. 400/401/404 thì không retry.**
8. **API key không bao giờ ở frontend.**
9. **Quy tắc bắt buộc nên đặt trong hook** (deterministic), không chỉ trong CLAUDE.md hay prompt.
10. **`deny` thắng `allow`** trong permissions. Managed policy là ưu tiên cao nhất.
11. **Workflow trước, agent sau:** chọn giải pháp đơn giản nhất đáp ứng yêu cầu.
12. **Subagent dùng để cô lập context**, không phải lúc nào cũng tốt hơn (tốn token).
13. **MCP Tools = model kiểm soát; Resources = ứng dụng kiểm soát; Prompts = người dùng kiểm soát.**
14. **stdio = local; Streamable HTTP = remote; SSE = cũ, deprecated.**
15. **Skill = quy trình/know-how (progressive disclosure); MCP = kết nối hệ thống ngoài.**
16. **Model mới bỏ:** prefill, `budget_tokens`, sampling params, forced `tool_choice` → dùng structured outputs, adaptive thinking, effort.
17. **Khi đổi model:** pin version, chạy lại eval, đo lại token.
18. **Prompt injection gián tiếp** (qua tài liệu hoặc web mà agent đọc) nguy hiểm nhất với agent có tool → least privilege + human approval.
19. **Đếm token dùng `count_tokens`**, không dùng tiktoken.
20. **Kiểm tra `stop_reason` trước khi đọc `content`.**
21. **"Never / must / guarantee" → cơ chế deterministic** (bộ lọc output, validate schema, kiểm tra quyền ở backend, hook). Prompt chỉ là lớp phụ.
22. **Chẩn đoán bằng trace trước khi sửa.** Đổi model, thêm RAG hay viết lại prompt trước khi biết nguyên nhân là sai.
23. **Permission rules được merge giữa các scope:** `allow` ở local **không gỡ được** `deny` ở project.
24. **Thứ tự quyết định của hook:** `deny` > `defer` > `ask` > `allow`. `PostToolUse` không chặn được tool.
25. **Batch:** tối đa 100.000 request hoặc 256 MB, hết hạn sau 24 giờ, kết quả giữ 29 ngày.
26. **429 dù dưới giới hạn RPM** → acceleration limits do traffic tăng đột ngột → tăng traffic từ từ.
27. **413 / 409 / 401 không sửa được bằng streaming hay tăng `max_tokens`.**
28. **Agent SDK chạy trong CI:** `allowed_tools` + `permission_mode="dontAsk"`.
29. **Resume phiên Agent SDK:** lấy `session_id` từ SystemMessage `init`, truyền vào `resume`. `persistSession: false` chỉ có ở TypeScript.
30. **Subagent:** context mới, chỉ message cuối trả về agent cha. Có thể dùng model rẻ hơn. Lồng tối đa 3 cấp mặc định. Bỏ tool `Agent` để cấm tạo subagent con.
31. **Quy tắc phải sống sót qua compaction → CLAUDE.md** (nạp lại mỗi request). Lưu transcript đầy đủ → hook `PreCompact`.
32. **Caching cache phần prompt tĩnh, không cache câu trả lời của model.**
33. **Temperature không liên quan đến context window.** Giảm temperature không làm câu trả lời đúng hơn.
34. **Tính năng Beta** không được bảo đảm cho production lâu dài.
35. **Output tự tin không có nghĩa là đúng.** Downstream coi output là dữ liệu chuẩn thì phải validate.

---

## 10. Câu hỏi luyện tập (có đáp án)

**Câu 1.** Ứng dụng cần phân loại 500.000 review sản phẩm mỗi đêm, kết quả cần trước 8h sáng. Giải pháp tiết kiệm nhất?
- A. Gọi Messages API song song với Opus
- B. **Message Batches API với model Haiku + structured output** ✅
- C. Streaming với Sonnet
- D. Fine-tune model

> Không cần realtime nên batch giảm 50%. Phân loại là task đơn giản nên Haiku là đủ. Structured output đảm bảo format.

**Câu 2.** Agent nhận `stop_reason: "tool_use"` với 3 `tool_use` blocks. Cách gửi kết quả đúng?
- A. Gửi 3 user message, mỗi message một `tool_result`
- B. **Một user message chứa 3 `tool_result` blocks, mỗi block có `tool_use_id` khớp** ✅
- C. Chỉ gửi kết quả của tool đầu tiên
- D. Gửi kết quả trong system prompt

**Câu 3.** Một tool gọi API bên ngoài bị timeout. Agent nên làm gì?
- A. Bỏ qua, không gửi tool_result
- B. Ném exception để dừng agent
- C. **Gửi `tool_result` với `is_error: true` và thông báo lỗi rõ ràng** ✅
- D. Gửi tool_result rỗng

**Câu 4.** `cache_read_input_tokens` luôn bằng 0 dù system prompt dài 10.000 token và lặp lại. Nguyên nhân khả dĩ nhất?
- A. Cache chỉ hoạt động với batch
- B. **System prompt chứa timestamp hiện tại, làm thay đổi prefix mỗi request** ✅
- C. Cần dùng streaming
- D. Cache chỉ hoạt động với Haiku

**Câu 5.** Team muốn đảm bảo Claude Code **không bao giờ** chạy `git push --force`, kể cả khi người dùng yêu cầu. Cách đáng tin cậy nhất?
- A. Ghi vào CLAUDE.md "Không được force push"
- B. **Hook `PreToolUse` kiểm tra lệnh Bash, exit code 2 nếu phát hiện force push (hoặc rule `deny` trong managed settings)** ✅
- C. Nhắc trong mỗi prompt
- D. Dùng model Haiku

**Câu 6.** Muốn chia sẻ cấu hình MCP server cho toàn team qua git, đặt ở đâu?
- A. `~/.claude.json`
- B. **`.mcp.json` ở root dự án (project scope)** ✅
- C. `CLAUDE.local.md`
- D. Biến môi trường

**Câu 7.** Trong MCP, primitive nào được **ứng dụng (host)** quyết định đưa vào context, định danh bằng URI?
- A. Tools  B. **Resources** ✅  C. Prompts  D. Sampling

**Câu 8.** Agent nghiên cứu cần đọc hàng trăm tài liệu, nhưng context của agent chính bị phình và chất lượng giảm. Giải pháp tốt nhất?
- A. Tăng `max_tokens`
- B. **Dùng subagents đọc tài liệu song song, mỗi subagent chỉ trả về bản tóm tắt** ✅
- C. Chuyển sang model có temperature cao hơn
- D. Gộp tất cả tài liệu vào system prompt

**Câu 9.** Chatbot hỗ trợ khách hàng trả lời rất tự tin về chính sách hoàn tiền nhưng đôi khi sai. Cách giảm hallucination phù hợp nhất?
- A. Tăng effort lên max
- B. **Cung cấp tài liệu chính sách trong prompt (grounding), bật citations, cho phép model nói "không biết" khi không có thông tin** ✅
- C. Dùng temperature cao
- D. Few-shot với câu trả lời bịa

**Câu 10.** Ứng dụng web React cần gọi Claude. Đặt API key ở đâu?
- A. Trong biến `REACT_APP_ANTHROPIC_KEY` ở frontend
- B. Hardcode trong code
- C. **Ở backend server (biến môi trường / secret manager). Frontend gọi qua backend** ✅
- D. Trong localStorage

**Câu 11.** Bài toán: nhận email khách hàng → xác định loại (hoàn tiền / kỹ thuật / chung) → chuyển đến prompt chuyên biệt. Đây là pattern nào?
- A. Prompt chaining  B. **Routing** ✅  C. Evaluator-optimizer  D. Orchestrator-workers

**Câu 12.** Nhận lỗi HTTP 529 `overloaded_error`. Nên làm gì?
- A. Đổi API key
- B. Sửa format request
- C. **Retry với exponential backoff** ✅
- D. Báo người dùng request không hợp lệ

**Câu 13.** Response trả về `stop_reason: "max_tokens"` khi đang sinh JSON. Rủi ro chính?
- A. Không có rủi ro
- B. **JSON có thể bị cắt dở, không parse được. Cần kiểm tra stop_reason và tăng max_tokens** ✅
- C. API sẽ tự động tiếp tục
- D. Bị tính phí gấp đôi

**Câu 14.** Muốn đóng gói "quy trình viết báo cáo tài chính theo chuẩn công ty" (template, script tính toán, hướng dẫn) để Claude dùng khi cần mà không chiếm context thường xuyên. Chọn gì?
- A. MCP server  B. **Skill** ✅  C. Ghi hết vào system prompt  D. Custom tool

**Câu 15.** Thứ tự ưu tiên settings trong Claude Code, cao nhất là?
- A. User settings  B. Shared project settings  C. **Managed policy settings** ✅  D. Local project settings

---

## 11. Kế hoạch ôn tập gợi ý (2 tuần)

| Ngày | Nội dung |
|---|---|
| 1–3 | Domain 2: **Claude API mechanics**. Tự viết code gọi API, streaming, tool loop, caching, batch |
| 4–5 | Domain 5: tokens, model tiers, cost, effort |
| 6–7 | Domain 1: workflow patterns, agent loop, Agent SDK, subagents |
| 8 | Domain 6: prompt và context engineering |
| 9 | Domain 8: tools, MCP (tự viết một MCP server nhỏ) |
| 10 | Domain 7: security. Domain 3: Claude Code (cài và thử hooks, CLAUDE.md, `-p`) |
| 11 | Domain 4: eval, debugging |
| 12–13 | Làm đề luyện, ôn lại phần sai |
| 14 | Đọc lại mục 9 (bẫy) + nghỉ ngơi |

### Tài liệu chính thức nên đọc

- Claude API Docs: https://platform.claude.com/docs
  - Messages, Tool use, Prompt caching, Batch processing, Extended thinking, Structured outputs, Errors, Rate limits
  - Prompt engineering overview
- Bài viết Anthropic Engineering: **"Building Effective Agents"**, **"Effective context engineering for AI agents"**, **"Writing tools for agents"**
- Claude Code docs: https://code.claude.com/docs (Memory, Settings, Hooks, Subagents, Skills, MCP, Headless)
- Claude Agent SDK: https://code.claude.com/docs/en/agent-sdk
- Model Context Protocol: https://modelcontextprotocol.io
- Anthropic Academy / Skilljar: các khóa "Building with the Claude API", "Introduction to MCP", "Claude Code in Action"

---

## 12. Bổ sung: kiến thức từ bộ 110 câu CCDV-F (lấp lỗ hổng)

> Mục này bổ sung những gì bộ 110 câu trong [labs/claude_study/ccdv-f/CCDV-F_Questions_by_Domain.md](labs/claude_study/ccdv-f/CCDV-F_Questions_by_Domain.md) kiểm tra nhưng các mục 1–9 chưa nói rõ. Ký hiệu **(Qxx)** là số câu trong bộ 110 câu đó, khác với "Câu N" trong [Domain2_Practice.md](Domain2_Practice.md).
>
> Bốn câu không được nhắc lại ở đây vì đã nằm trong các mục chính: Q5 và Q12 (JSON schema và structured outputs, mục 1.3 và 4.3), Q33 (streaming, mục 1.1), Q93 (`count_tokens`, mục 2.1).

### 12.0 Ba nguyên tắc xuyên domain (giải được rất nhiều câu)

**① "Luôn luôn / không bao giờ" thì dùng cơ chế deterministic, prompt chỉ là lớp phụ** (Q1, Q17, Q100, Q104)

Prompt là *chỉ dẫn* mang tính xác suất. Yêu cầu bắt buộc phải được thực thi bằng code chạy **ngoài model**:

| Yêu cầu | Chỉ dùng prompt ❌ | Cơ chế deterministic ✅ |
|---|---|---|
| Content policy cho output | "Đừng viết nội dung X" | **Bộ lọc output** chặn trước khi tới người dùng (Q1) |
| Format JSON | "Hãy trả về JSON hợp lệ" | Structured outputs, validate theo schema |
| Tham số tool đúng schema | Nới lỏng schema cho model "dễ thở" | `strict: true` + validate trước khi chạy tool (Q17, Q100) |
| Hành động nhạy cảm của agent | "Hãy cẩn thận khi đặt lệnh" | **Kiểm tra quyền ở backend** trước mỗi hành động (Q104) |
| Không force push / không đọc `.env` | Ghi vào CLAUDE.md | Hook `PreToolUse` exit 2, rule `deny` |

👉 Từ khóa nhận diện trong đề: *never, must, under any circumstances, guarantee, enforce*.

**② Chẩn đoán trước, sửa sau** (Q39, Q43, Q46, Q62)

Khi app có hành vi lạ (từ chối vô cớ, bịa thông tin, output không nhất quán, mất format), bước **đầu tiên** luôn là **đọc trace** để xác định failure mode. Đổi model, thêm RAG hay viết lại prompt **trước khi** biết nguyên nhân đều là đáp án sai.

Trình tự: **observe (trace) → reproduce → classify failure mode → fix → verify bằng eval.**

**③ Đáp án đúng thường "đo lường và có chừng mực"**

Đáp án sai thường cực đoan: bỏ hết, tin model hoàn toàn, đẩy trách nhiệm cho người dùng, hay revert mọi thứ. Đáp án đúng thường:
- Quyết định **từng trường hợp** dựa trên lý do ban đầu (Q21: không revert hết customization của SDK, mà xét từng cái).
- **Hỏi rõ mục tiêu** trước khi chọn (Q74: PM nói "dùng model tốt nhất" thì hỏi lại mục tiêu quality/latency/cost).
- Xác định **thuộc tính nào quan trọng nhất** cho use case, rồi kiểm chứng trên dữ liệu thật (Q13: xử lý cả tài liệu thì suy luận xuyên phần tốt hơn, chia chunk thì trích dẫn chính xác hơn).
- Không thêm phức tạp khi chưa cần (Q25: không dùng abstraction layer đa nhà cung cấp khi không có nhu cầu đa nhà cung cấp).

---

### 12.1 Domain 1: Agents and Workflows

#### Chọn pattern theo hình dạng bài toán

| Tình huống trong đề | Pattern |
|---|---|
| Các bước có tiêu chí thành công riêng, **có vòng lặp qua lại** giữa các bước (Q8) | **Graph-based**: mỗi bước là một node có state, chuyển tiếp có điều kiện |
| Chạy **cùng một prompt nhiều lần** rồi lấy kết quả đa số (Q79) | **Parallelization – voting** |
| Chia việc lớn, giao cho subagent chuyên biệt, tổng hợp kết quả (Q19, Q60) | **Orchestrator – subagents** |
| Một agent cấp trên điều phối, sắp thứ tự các agent chuyên trách và **cô lập context của từng agent** (Q26) | **Manager / supervisor** (hierarchical) |
| Quy trình cố định, thỉnh thoảng có ca bất thường cần ra quyết định (Q70) | **Workflow** cho luồng chuẩn + **agent** chỉ ở điểm quyết định |
| Hai giai đoạn khác nhau về input, output và tiêu chí (Q34) | **Tách thành các lần gọi Claude riêng** (prompt chaining) |

**Quản trị hệ multi-agent** (Q45): khi subagent gọi tool thừa, vượt ngân sách token hay mâu thuẫn nhau, hãy củng cố **lớp điều phối**:
- Đặt **ngân sách tool và token cho từng subagent**.
- **Validate output theo schema** trước khi chuyển sang bước sau.
- Xác định **hợp đồng bàn giao** (handoff contract) rõ ràng giữa các bước.

#### Claude Agent SDK: các chi tiết hay ra thi

**Để SDK lo vòng lặp** (Q20). Đã chọn Agent SDK thì dùng tool interface của nó và để SDK xử lý vòng lặp, việc gọi tool và lịch sử. Đừng tự viết lại.

**Built-in tools** (Q84, Q110): `Read`, `Write`, `Edit`, `Bash` (chạy lệnh terminal, **kể cả git**), `Glob`, `Grep`, cùng một số tool web. Task chỉ đọc file, chạy lệnh và tìm code thì **dùng built-in là đủ**, không cần custom tool hay MCP.

**Custom tool cho hệ thống nội bộ** (Q109): viết hàm gọi API nội bộ rồi đăng ký qua **in-process MCP server**: `create_sdk_mcp_server` (Python) hoặc `createSdkMcpServer` (TypeScript).

**Session** (Q83, Q85):
```python
# Lần query 1: lấy session_id từ SystemMessage có subtype "init"
async for msg in query(prompt="Read auth.py", options=opts):
    if msg.type == "system" and msg.subtype == "init":
        session_id = msg.session_id
# Lần query 2: tiếp tục đúng phiên đó, Claude vẫn biết "it" là auth.py
query(prompt="Refactor it", options=ClaudeAgentOptions(resume=session_id))
```
- `persistSession: false` chỉ có ở **TypeScript**: session chỉ nằm trong bộ nhớ, không ghi xuống đĩa. Dùng cho task một lần, không cần resume. **Python luôn lưu session xuống đĩa.**

**Permission mode cho agent chạy tự động** (Q108):

| Mode | Hành vi |
|---|---|
| `default` | Hỏi khi cần, hoặc gọi callback `canUseTool` |
| `acceptEdits` | Tự chấp nhận sửa file |
| `plan` | Chỉ đọc và lập kế hoạch |
| **`dontAsk`** | Mọi thao tác lẽ ra phải hỏi sẽ bị **từ chối ngay**, không gọi `canUseTool` |
| `bypassPermissions` | Bỏ qua mọi kiểm tra (chỉ dùng trong sandbox) |

👉 Agent chạy trong CI, không có người duyệt: dùng `allowed_tools=[...]` + `permission_mode="dontAsk"`. Tool trong danh sách thì chạy, mọi tool khác bị từ chối ngay thay vì treo chờ người duyệt.

**Subagents** (Q76, Q80, Q97, Q102):
- Định nghĩa bằng `AgentDefinition`. Subagent bắt đầu với **context mới**. Các lần gọi tool và nội dung file nằm trong context của subagent, **chỉ message cuối** được trả về agent cha, nên context chính luôn gọn.
- Mỗi subagent có thể dùng **model riêng**. Bước đơn giản mà chạy rất thường xuyên (như phân loại cảm xúc) nên giao cho subagent dùng model nhỏ, rẻ như Haiku.
- Độ sâu lồng nhau **mặc định là 3 cấp** dưới agent chính, chỉnh bằng `CLAUDE_CODE_MAX_SUBAGENT_SPAWN_DEPTH`. Muốn cấm một subagent tạo subagent con: **bỏ tool `Agent`** khỏi `tools` của nó, hoặc thêm `Agent` vào `disallowedTools`.

**Compaction trong agent dài** (Q77):
- Hook **`PreCompact`** chạy **trước** khi SDK tóm tắt lịch sử, dùng để lưu bản đầy đủ của transcript.
- Quy tắc phải tồn tại qua mọi lần compaction thì đặt trong **CLAUDE.md**, vì nó được nạp lại ở mỗi request. Chỉ dẫn nằm ở đầu hội thoại có thể bị tóm tắt mất.

#### Framework bên ngoài (Q78)

| Framework | Điểm cần nhớ |
|---|---|
| **Strands Agents** (AWS) | **Model-agnostic** (Anthropic, OpenAI, Bedrock...), **hỗ trợ OpenTelemetry sẵn** (xuất trace sang CloudWatch hoặc bất kỳ backend OTLP nào). Hợp với logic tuyến tính, nhiều nhà cung cấp |
| **LangGraph** | Mô hình hóa workflow thành **đồ thị có hướng**, kiểm soát chi tiết rẽ nhánh và vòng lặp. **Không** do Anthropic phát triển, **không** chỉ dành cho luồng tuyến tính |
| **Pydantic AI** | Không có sẵn collector gửi trace thẳng tới CloudWatch |

---

### 12.2 Domain 2: Applications and Integration

#### Message Batches API: các con số (Q54, Q59, Q87)

| Giới hạn | Giá trị |
|---|---|
| Kích thước một batch | Tối đa **100.000 request** hoặc **256 MB** (chạm mốc nào trước tính mốc đó). Vượt thì bị **từ chối ngay** |
| Thời gian xử lý | Phải xong trong **24 giờ** kể từ khi tạo. Request chưa xử lý sẽ bị đánh dấu **expired** |
| Lưu kết quả | Tải được trong **29 ngày** kể từ khi tạo. Sau đó batch vẫn còn nhưng không tải được kết quả |
| Phạm vi | Batch thuộc về **workspace** tạo ra nó, workspace khác không xem được |
| Streaming | Request trong batch **không dùng `stream: true`** |

#### Rate limit và lỗi

- **Acceleration limits** (Q91): lượng request tăng **đột ngột** (ví dụ gấp 3 lần trong vài phút) có thể gây 429 **dù vẫn dưới giới hạn RPM công bố**. Cách xử lý: **tăng traffic từ từ** và giữ lưu lượng ổn định.
- **Thiết kế cho giờ cao điểm** (Q37): biết rõ giới hạn của mình, thiết kế để không vượt, và dùng exponential backoff khi gặp 429.
- **Lỗi không sửa được bằng streaming hay tăng `max_tokens`** (Q92):

| Lỗi | Cách sửa đúng |
|---|---|
| `413 request_too_large` | **Giảm kích thước request**, ví dụ dùng Files API thay vì nhét nội dung trực tiếp |
| `409 conflict_error` | Giải quyết xung đột: **đọc lại trạng thái hiện tại** rồi mới thử lại |
| `401 authentication_error` | **Đổi hoặc gia hạn API key** |
| *Ngược lại:* `stop_reason: max_tokens`, `504` timeout do output quá dài | Tăng `max_tokens` hoặc dùng streaming **thì sửa được** |

- **`signature_delta`** (Q94): xuất hiện ở cuối block thinking khi streaming, ngay trước `content_block_stop`. Nó mang **chữ ký để xác minh tính toàn vẹn** của nội dung thinking. Đây là lý do phải gửi lại block thinking **nguyên vẹn**.

#### Thiết kế ứng dụng

- **Tính năng Beta** (Q82): có thể **thay đổi lớn hoặc bị ngừng**, không được bảo đảm cho production lâu dài. Đừng xây logic cốt lõi (ví dụ pipeline tính tiền) quanh tính năng Beta.
- **Gọi Claude trực tiếp hay qua abstraction layer** (Q25): không có nhu cầu đa nhà cung cấp thì **gọi trực tiếp bằng SDK**. Abstraction layer chỉ thêm phức tạp và có thể chặn bạn khỏi tính năng riêng của Claude.
- **Bắt buộc dùng Bedrock** (Q28): gọi Claude qua client của Bedrock, **giữ nguyên logic ứng dụng**.
- **Vòng đời session** (Q27): định nghĩa rõ **khi nào hết hạn**, **sự kiện nào reset state**, và **khi nào bắt đầu phiên mới**, để context cũ không lẫn sang hội thoại mới.

#### Software engineering foundations

- **Code review một PR tích hợp Claude** (Q23): yêu cầu đưa prompt và model ra **cấu hình** (không hard-code), thêm **xử lý lỗi** cho các lần gọi Claude, và thêm **test** cho phần tích hợp.
- **Code phình to, khó thêm tính năng** (Q49): **refactor trước** (gộp logic trùng lặp, tách trách nhiệm, đơn giản hóa luồng điều khiển), rồi mới thêm tính năng.
- **Phân loại lỗi theo mức độ** (Q57): dựa trên **tác động và khả năng tự phục hồi**. Lỗi nghiêm trọng thì gọi người trực (page on-call), lỗi nhẹ thì ghi log để xem sau.
- **Tham số API bị deprecate ở 40 chỗ** (Q9): viết **regression test** cho hành vi hiện tại trước, rồi **migrate từng đợt** và kiểm chứng sau mỗi đợt, tận dụng thời gian 6 tháng.
- **Giao thức giao tiếp** (Q31): kết nối **lâu dài, hai chiều, realtime** thì dùng **WebSocket**. Còn streaming của Messages API là SSE, một chiều.

#### Configuration management và vòng đời

- **Gom cấu hình** (Q68): model version (pin), version prompt và version plugin của từng môi trường dev/staging/prod vào **một hệ thống được version control** có tài liệu đi kèm. Không để rải rác trong biến môi trường, giá trị hard-code và script không có tài liệu.
- **Theo dõi version plugin** (Q67): ghi rõ version để biết bản nào từng chạy tốt, pin version, và nâng cấp có kiểm soát.
- **Đánh giá tác động trước khi đổi cấu hình** (Q36): prompt mới đã test ở staging vẫn phải **đánh giá tác động lên từng hệ thống downstream** và phối hợp với họ trước khi rollout.
- **CLAUDE.md và settings.json** (Q41): commit cùng source code, thay đổi phải qua review.
- **Requirements** (Q35): một mục tiêu kinh doanh ("giúp analyst viết memo nhanh hơn") thì bước đầu là suy ra **functional requirements** và **infrastructure requirements**.
- **Vòng đời** (Q29): sau khi deploy là giai đoạn **vận hành và bảo trì**: monitor, xử lý sự cố, lên kế hoạch phát triển tiếp.

---

### 12.3 Domain 3: Claude Code

- **Permission rules được gộp (merge) giữa các scope, không ghi đè nhau** (Q88). Đây là **ngoại lệ** của thứ tự ưu tiên settings. `deny` ở `.claude/settings.json` (project) **vẫn có hiệu lực** dù `.claude/settings.local.json` có `allow` cho cùng lệnh. Local settings không thể "gỡ" một rule deny.
- **`claude --resume` khi model cũ đã bị gỡ** (Q86): bình thường phiên resume giữ model đã dùng. Nếu model đó đã ngừng hoạt động, Claude Code **chọn model theo thứ tự ưu tiên thông thường**, không báo lỗi và không ghi đè lựa chọn `/model` của bạn.
- **Cấu hình cấp project dùng chung cả team** (Q30): `.claude/settings.json` (permissions, model mặc định, env).
- **Chạy trong CI** (Q48): headless mode `claude -p "..."`, cấu hình permissions trong settings.json, lấy output bằng `--output-format json`.
- **Quy tắc chung cho nhiều repo** (Q44): dùng **phân cấp CLAUDE.md**. Quy tắc chung đặt ở cấp rộng (user hoặc enterprise), quy tắc riêng đặt trong CLAUDE.md của từng repo, không chép lặp lại.

---

### 12.4 Domain 4: Eval, Testing, and Debugging

**Chiến lược test cho ứng dụng Claude** (Q22):

| Tầng | Kiểm tra cái gì |
|---|---|
| Unit test | Hàm thuần: parse, validate, build prompt (không gọi API thật) |
| Integration test | Phần tích hợp Claude: request đúng không, xử lý lỗi và `stop_reason` thế nào |
| End-to-end test | Luồng người dùng hoàn chỉnh |
| **Eval** | **Chất lượng** output của model trên bộ dữ liệu đại diện. Chạy lại mỗi khi đổi prompt hoặc model |

**Một trace tốt phải có** (Q46, Q62): input của người dùng, system prompt, lịch sử hội thoại, nội dung được retrieve, các lần gọi tool và kết quả, model/version, tham số request, response và request ID. So sánh trace **thành công** với trace **thất bại** để tìm điểm khác biệt.

**Phân biệt failure mode trước khi sửa:**

| Triệu chứng | Nguyên nhân có thể (phải xem trace để biết) |
|---|---|
| Output có thông tin không có trong input (Q62) | Hallucination, **hoặc** context cũ còn sót, retrieval sai, kết quả tool lạ, prompt injection, request dựng sai |
| Từ chối câu hỏi hợp lệ (Q39) | Pattern trong input, cách viết system prompt, hoặc nội dung trong context gây kích hoạt |
| JSON mất cấu trúc sau nhiều lượt (Q43) | **Format drift**: chỉ dẫn format bị "loãng" khi context dài ra |
| Cùng input mà output khác nhau (Q46) | Khác biệt về tham số, context, hoặc tính ngẫu nhiên khi sampling |

---

### 12.5 Domain 5: Model Selection and Optimization

- **Chọn model** (Q47, Q74, Q90):
  - Chọn model **đáp ứng đồng thời** yêu cầu quality, latency và cost. Cải thiện một chiều thường phải đánh đổi chiều khác.
  - **Claude Sonnet 5.5** là lựa chọn **cân bằng tốt nhất giữa tốc độ và trí tuệ**, ví dụ cho sinh code, phân tích dữ liệu, agentic tool use quy mô lớn. Opus cho năng lực cao nhất, Haiku cho nhanh và rẻ nhất.
- **Model mới làm hỏng prompt cũ** (Q40): **điều chỉnh prompt** theo cách model mới hiểu chỉ dẫn, **chạy lại eval**, và chỉ nâng cấp khi đã hết lỗi mà vẫn giữ được phần cải thiện.
- **Mô hình chi phí** (Q14, Q73): output **đắt hơn** input (khoảng 5×). Chi phí = số request × (input token × giá input + output token × giá output), cộng thêm hiệu ứng của caching và batch.
- **Cache cái gì** (Q50, Q96): cache **phần prompt tĩnh lặp lại** (system prompt, tool definitions, tài liệu dùng chung). Prompt caching **không** cache câu trả lời của model. Muốn tránh gọi Claude cho câu hỏi giống nhau thì đó là bài toán khác, tự xây ở tầng ứng dụng.
- **LLM fundamentals:**
  - **Autoregressive** (Q24, Q95): model dự đoán **từng token kế tiếp** dựa trên prompt và các token đã sinh, nên output xuất hiện dần dần. Việc model lúc lặp lại nguyên văn prompt, lúc diễn đạt lại là **bình thường**, không phải bug.
  - **Non-determinism** (Q53): cùng prompt có thể ra kết quả hơi khác do sampling. Ứng dụng phải được thiết kế để chịu được điều đó (validate, eval).
  - **Temperature không liên quan đến context window** (Q58): temperature chỉ điều khiển độ ngẫu nhiên. Vượt context thì phải chia chunk, tóm tắt, hoặc dùng compaction.
- **SDK tự retry** (Q63): SDK đã có retry mặc định cho nhiều lỗi tạm thời (kết nối, 429, 5xx). Code chỉ cần cấu hình (`max_retries`) hoặc mở rộng khi cần, không phải tự xử lý mọi lỗi.

---

### 12.6 Domain 6: Prompt and Context Engineering

#### Prompt engineering

- **"Golden rule" về độ rõ ràng** (Q98): đưa prompt cho **một đồng nghiệp ít context** và nhờ họ làm theo đúng từng chữ. Người đó bối rối chỗ nào thì Claude cũng sẽ bối rối chỗ đó.
- **Nhiều tài liệu trong một prompt** (Q101): bọc từng tài liệu riêng để Claude trích nguồn chính xác:
```xml
<documents>
  <document index="1">
    <source>contract_A.pdf</source>
    <document_content>...</document_content>
  </document>
  <document index="2">
    <source>contract_B.pdf</source>
    <document_content>...</document_content>
  </document>
</documents>
```
- **Vị trí chỉ dẫn** (Q72): chỉ dẫn về **hành vi và format** gom vào **system prompt**. User message chỉ chứa nội dung của người dùng.
- **Prompt dài, mâu thuẫn, lỗi thời** (Q64): **audit** tìm chỗ trùng lặp, mâu thuẫn và lỗi thời, rồi refactor sao cho mỗi chỉ dẫn rõ ràng và chỉ xuất hiện một lần.
- **Prompt kém với một nhóm input** (Q32): sửa prompt cho nhóm đó, **kiểm chứng bằng eval**, và tiếp tục theo dõi.
- **Ví dụ có nhãn** (Q6, Q42): đưa vào prompt dưới dạng **few-shot / multi-shot**, nhất là cho các edge case.

#### Context engineering

- **Prompt engineering khác context engineering** (Q38): prompt engineering tinh chỉnh **từng prompt** để có output mong muốn. Context engineering quản lý **những gì nằm trong context** qua nhiều bước của tác vụ dài: chọn, cắt bớt, tóm tắt, cô lập.
- **Cô lập context** (Q15): bước nào chỉ cần một phần thông tin thì chạy trong **subagent** hoặc một bước riêng, chỉ đưa vào đúng phần cần thiết.
- **Tool output pruning** (Q51): kết quả tool chỉ cần trong chốc lát thì **xóa khỏi context** khi các bước sau không còn dùng.
- **Hai tính năng server-side** (Q81):
  - **Compaction**: **tự tóm tắt** phần đầu hội thoại khi gần chạm giới hạn context.
  - **Context editing**: **tự xóa kết quả tool cũ** theo chiến lược cấu hình sẵn.
  - Đây không phải prompt caching, token counting, batch hay Files API.
- **Cả tài liệu hay chia chunk** (Q13): cả tài liệu giúp **suy luận xuyên các phần** tốt hơn, chia chunk giúp **trích dẫn chính xác** hơn. Chọn theo thuộc tính quan trọng nhất của use case, rồi kiểm chứng trên tài liệu thật.

#### Output handling

- **Validation thất bại không nên là lỗi chết** (Q7): coi đó là một **nhánh lỗi có thể phục hồi**: retry, sửa (repair), hoặc fallback, trước khi báo lỗi cho người dùng.
- **Defensive parsing** (Q10, Q99): xử lý được field lạ, giá trị thiếu, sai kiểu dữ liệu. Khi `json.loads` lỗi, **kiểm tra `stop_reason`**: nếu là `max_tokens` thì response **chưa hoàn chỉnh**, không phải JSON hỏng.
- **Tự tin không có nghĩa là đúng** (Q69): output trôi chảy, chắc chắn **không phải bằng chứng** là đúng sự thật. Nếu downstream coi output là dữ liệu chuẩn, phải thêm bước **validate**: đối chiếu nguồn gốc, yêu cầu trích dẫn, áp quy tắc nghiệp vụ. Giảm temperature **không** làm câu trả lời đúng hơn, chỉ làm câu trả lời sai lặp lại đều hơn.

---

### 12.7 Domain 7: Security and Safety

- **Threat model riêng cho AI** (Q16): ngoài các mối đe dọa web truyền thống, cần thêm **prompt injection**, **rò rỉ dữ liệu** từ prompt hoặc context, **jailbreak**, và **output không an toàn** lọt qua các lớp kiểm soát.
- **Input không đáng tin** (Q55, Q66): nội dung web, email, tài liệu phải được **validate, làm sạch**, và coi là **dữ liệu chứ không phải lệnh**. Tách khỏi chỉ dẫn tin cậy và thêm guardrail.
- **Ranh giới dữ liệu** (Q71): xác định rõ **dữ liệu nào được phép gửi cho Claude**, và lọc thông tin nhạy cảm (số tài khoản, mật khẩu) **trước khi** gửi.
- **PII gửi cho bên thứ ba** (Q103):
  - ✅ **Che hoặc mã hóa** PII trước khi dữ liệu rời hệ thống, chỉ gửi những field thật sự cần.
  - ✅ Áp dụng **cả cho log nội bộ** dùng để debug, không chỉ dữ liệu gửi ra ngoài.
  - ✅ **Xem lại use case** của bên nhận cần field nào rồi mới quyết định gửi gì.
  - ❌ Không đúng: "hợp đồng đã cam kết bảo mật", "nén dữ liệu là đủ", "chỉ cần báo trước cho khách".
- **Ứng dụng multi-tenant** (Q104):
  - ✅ Mỗi session chỉ được truy cập dữ liệu của **đúng khách hàng đã xác thực**.
  - ✅ **Sàng lọc** nội dung đưa vào (ghi chú, tin nhắn) để phát hiện chỉ dẫn bị chèn, trước khi trả cho Claude dưới dạng tool result.
  - ✅ **Backend kiểm tra quyền lại** trước mỗi hành động (đặt lệnh giao dịch), không tin vào phán đoán của agent.
  - ❌ Không đúng: một credential dùng chung cho mọi khách hàng, log số tài khoản dạng plaintext.
- **API key theo môi trường** (Q2): **mỗi môi trường một key riêng** (dev, staging, prod), để lộ key ở một môi trường không ảnh hưởng các môi trường khác.
- **HIPAA** (Q105): tổ chức đã bật HIPAA mà gửi request có tính năng không đủ điều kiện (ví dụ code execution khi chưa có ZDR) thì API trả **400** kèm danh sách tính năng không hợp lệ. Cách sửa: **bỏ tính năng đó**, chỉ dùng các tính năng có trong bảng đủ điều kiện HIPAA.

#### Hooks: chi tiết cấu hình

- **Chỉ đặt hook cho hành động rủi ro cao** (Q18), như thao tác phá hủy hay truy cập dữ liệu nhạy cảm. Hook chạy cho **mọi** hành động sẽ làm agent chậm vô ích.
- **Thứ tự ưu tiên khi nhiều hook trả về quyết định khác nhau** (Q106): **`deny` > `defer` > `ask` > `allow`**.
- `PostToolUse` chạy **sau** khi tool đã chạy, nên **không chặn** được tool. Muốn chặn thì dùng `PreToolUse`.
- Hook **async** không thể chặn, sửa thao tác, hay chèn context.
- **Cách hiểu `matcher`** (Q107):
  - Chỉ gồm chữ, số, `_`, `-`, khoảng trắng, `,`, `|` thì là **tên tool chính xác hoặc danh sách**, ví dụ `Edit|Write`.
  - Có ký tự khác (như `.` hay `*`) thì được hiểu là **JavaScript regex, khớp bất kỳ vị trí nào** trong tên tool (không neo đầu cuối). Ví dụ `Bash|Edit.*` khớp `Bash`, `Edit` **và** `NotebookEdit`.
- **Scope**: `.claude/settings.local.json` được gitignore, chỉ dùng cá nhân, **không** dùng để chia sẻ hook cho team. **Managed policy** áp dụng toàn tổ chức và project không ghi đè được.

---

### 12.8 Domain 8: Tools and MCPs

- **Mô tả tool rất quan trọng** (Q11): model dựa vào **description** để quyết định **khi nào** gọi tool và phân biệt các tool giống nhau. Đừng xóa description chỉ vì tên tool đã rõ.
- **Model truyền tham số sai** (Q17, Q100):
  - ✅ Giữ schema **chặt**, validate trước khi gọi service, trả `tool_result` với **`is_error: true` nêu rõ field sai hoặc thiếu** để Claude tự sửa.
  - ✅ Thêm **`strict: true`** vào tool definition.
  - ✅ Viết **description** rõ hơn về field bắt buộc.
  - ❌ Nới lỏng schema, cho field thành optional, tự điền `null`, kết thúc session.
- **Thực hành tốt khi viết custom tool** (Q61): schema rõ ràng, description nói rõ **khi nào nên gọi**, và xử lý lỗi của service bên ngoài (timeout, dữ liệu sai) thành kết quả có cấu trúc.
- **Chọn cơ chế mở rộng** (Q3, Q4, Q56, Q75, Q109, Q110):

| Nhu cầu | Chọn |
|---|---|
| Built-in tool đáp ứng được | **Built-in tool** (Q110) |
| Built-in tool gần đủ nhưng thiếu một tính năng | Xét xem **mở rộng được không**, hay đáng viết custom tool (Q3) |
| Một hành động cụ thể cho riêng một app | **Custom tool** |
| Kết nối một service (REST nội bộ) **dùng chung cho nhiều app**, bảo trì độc lập | **MCP server** (Q56) |
| Đóng gói **quy trình và kiến thức** (prompt + script + dữ liệu), model nạp khi cần | **Skill** (Q4) |
| Gói skills + agents + hooks + MCP để **phân phối cho nhiều team** | **Plugin** (Q89) |

- **Xây và deploy MCP server** (Q65): định nghĩa rõ **resources, tools, prompts**, chọn transport phù hợp (stdio cho local, Streamable HTTP cho remote, Q52), rồi deploy ở nơi các ứng dụng kết nối được.
- **Cấu trúc plugin** (Q89):
```
my-plugin/
├── .claude-plugin/plugin.json   ← metadata (bắt buộc)
├── skills/
├── agents/
├── hooks/
└── .mcp.json                    ← khai báo MCP server
```
  Nạp vào dự án qua option `plugins` (Agent SDK) hoặc `/plugin install` (Claude Code), không cần chép file vào từng dự án.

---

*Chúc bạn thi tốt! 🍀*
