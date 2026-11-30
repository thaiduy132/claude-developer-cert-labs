# DOMAIN 1: AGENTIC ARCHITECTURE & ORCHESTRATION — Kiến thức đầy đủ (CCAR-F, Exam Guide v1.1)

> Nguồn: Exam Guide CCAR-F v1.1 (Domain 1 ở trang 5–9, Sample Questions ở trang 28–35), phụ lục ở mục 17 của `exam-overview.md`. Mọi trích dẫn ghi theo dạng `TS 1.x`, `Sample Qn`, `Exercise n`. Nội dung không có trong Exam Guide được ghi rõ **(ngoài Exam Guide)**.
>
> Quy ước đánh số: **K1.x.n** = Knowledge bullet thứ n của TS 1.x; **S1.x.n** = Skills bullet thứ n của TS 1.x.

---

## PHẦN 1. TỔNG QUAN DOMAIN

### 1.1. Trọng số và vị trí
- **Domain 1 chiếm 27% số câu tính điểm, là domain lớn nhất** (Domain 2: 18%, Domain 3: 20%, Domain 4: 20%, Domain 5: 15%).
- Thang điểm 100–1.000, điểm đỗ **720**. Kết quả là pass/fail tính trên tổng điểm scaled. Tỷ lệ đúng theo từng domain chỉ để tham khảo, nhưng Domain 1 nặng nhất nên làm sai nhiều ở đây rất khó bù lại.
- Mỗi đề thi có **4 trong 6 scenario**, chọn ngẫu nhiên. Domain 1 là domain chính (primary) ở 2 scenario và phụ ở 1 scenario. Vì vậy gần như chắc chắn đề của bạn sẽ có ít nhất một scenario nặng về Domain 1.

### 1.2. Các scenario có Domain 1

| # | Scenario | Bối cảnh | Domain 1 xuất hiện thế nào |
|---|---|---|---|
| **1** | **Customer Support Resolution Agent** | Agent viết bằng Claude Agent SDK, xử lý trả hàng (returns), tranh chấp hóa đơn (billing disputes) và vấn đề tài khoản. Có các MCP tool `get_customer`, `lookup_order`, `process_refund`, `escalate_to_human`. Mục tiêu là **80%+ first-contact resolution** và vẫn biết khi nào phải escalate. Domain chính: 1, 2, 5. | Agentic loop (TS 1.1), prerequisite gate trước khi hoàn tiền (TS 1.4, Sample Q1), hook chặn refund vượt ngưỡng (TS 1.5), handoff có cấu trúc khi escalate (TS 1.4), tách yêu cầu nhiều vấn đề (TS 1.4). |
| **3** | **Multi-Agent Research System** | Một coordinator giao việc cho các subagent: web search, document analysis, synthesis, report generation. Đầu ra là báo cáo có trích dẫn nguồn (cited reports). Domain chính: 1, 2, 5. | Hub-and-spoke, task decomposition (TS 1.2, Sample Q7), Task tool, truyền context tường minh, chạy subagent song song (TS 1.3), vòng iterative refinement (TS 1.2). |
| **4** | **Developer Productivity with Claude** | Dùng Agent SDK để khám phá codebase lạ, hệ thống legacy, sinh boilerplate, tự động hóa. Có built-in tools (Read, Write, Bash, Grep, Glob) và MCP servers. Domain chính: 2, 3, 1 (Domain 1 là phụ). | Dynamic decomposition cho việc mở (TS 1.6, ví dụ "add comprehensive tests to a legacy codebase"), `--resume` / `fork_session` (TS 1.7), model-driven tool selection (TS 1.1). |

Ngoài ra, ý tưởng prompt chaining (TS 1.6) còn xuất hiện ở **Scenario 5 (Claude Code for CI)** qua Sample Q12. Câu đó thuộc Domain 4 nhưng dùng đúng pattern của TS 1.6.

### 1.3. Danh sách Task Statement

| TS | Tên | Câu hỏi cốt lõi |
|---|---|---|
| 1.1 | Design and implement agentic loops for autonomous task execution | Vòng lặp chạy và dừng thế nào cho đúng? |
| 1.2 | Orchestrate multi-agent systems with coordinator-subagent patterns | Coordinator chia việc, điều phối và tổng hợp thế nào? |
| 1.3 | Configure subagent invocation, context passing, and spawning | Spawn subagent và truyền context ra sao? |
| 1.4 | Implement multi-step workflows with enforcement and handoff patterns | Khi nào phải ép thứ tự bằng code, và handoff cho người thế nào? |
| 1.5 | Apply Agent SDK hooks for tool call interception and data normalization | Dùng hook để chặn hoặc biến đổi tool call / tool result ra sao? |
| 1.6 | Design task decomposition strategies for complex workflows | Khi nào dùng prompt chaining cố định, khi nào dùng dynamic decomposition? |
| 1.7 | Manage session state, resumption, and forking | Khi nào `--resume`, khi nào `fork_session`, khi nào mở session mới kèm summary? |

### 1.4. Ý tưởng xuyên suốt (phần tổng hợp của người soạn, rút ra từ các TS)
Domain 1 xoay quanh **ranh giới giữa phần việc để model suy luận và phần việc phải do code bảo đảm**:
1. **Model quyết định "làm gì tiếp"**: chọn tool, chọn subagent, điều chỉnh kế hoạch theo kết quả trung gian (TS 1.1, 1.2, 1.6).
2. **Code quyết định "khi nào dừng" và "điều gì không được phép"**: dừng theo `stop_reason` có cấu trúc, ép thứ tự bằng prerequisite gate, ép chính sách bằng hook (TS 1.1, 1.4, 1.5).
3. **Context không tự chảy đi đâu cả**: subagent không thừa hưởng history, người nhận escalation không đọc được transcript, session cũ có thể chứa kết quả đã cũ. Vì vậy context luôn phải được **truyền tường minh và có cấu trúc** (TS 1.3, 1.4, 1.7).
4. **Coordinator là trung tâm**: mọi luồng thông tin đi qua coordinator để quan sát được, xử lý lỗi nhất quán và kiểm soát được (TS 1.2).

---

## PHẦN 2. CHI TIẾT TỪNG TASK STATEMENT

---

## TS 1.1: Design and implement agentic loops for autonomous task execution

### Knowledge

#### K1.1.1
> The agentic loop lifecycle: sending requests to Claude, inspecting stop_reason ("tool_use" vs "end_turn"), executing requested tools, and returning results for the next iteration

- **Ý nghĩa:** Một agentic loop gồm 4 bước lặp lại:
  1. **Gửi request** tới Claude, gồm system prompt, toàn bộ messages và danh sách tools.
  2. **Đọc `stop_reason`** trong response.
  3. Nếu `stop_reason == "tool_use"`: **chạy các tool** mà Claude yêu cầu (Claude chỉ *yêu cầu* gọi tool, việc chạy tool là của ứng dụng).
  4. **Gửi kết quả tool lại** cho Claude và quay về bước 1. Nếu `stop_reason == "end_turn"`, Claude đã xong lượt và vòng lặp kết thúc.
- **Vì sao:** Claude không tự chạy được hàm nào trong hệ thống của bạn. Nó chỉ trả về một khối `tool_use` (tên tool và input). Ứng dụng cần một tín hiệu **có cấu trúc, rõ ràng** để biết nên chạy tool hay đã xong, và `stop_reason` chính là tín hiệu đó. Không có vòng lặp này thì agent chỉ là một lần gọi API, không làm được việc nhiều bước.
- **Ví dụ (Scenario 1):** Khách nhắn "Tôi muốn hoàn tiền đơn #A123".
  - Vòng 1: Claude trả `tool_use: get_customer(...)`, `stop_reason = "tool_use"`. App chạy `get_customer` và gửi kết quả lại.
  - Vòng 2: Claude trả `tool_use: lookup_order(order_id="A123")`. App chạy và gửi kết quả lại.
  - Vòng 3: Claude trả `tool_use: process_refund(...)`. App chạy và gửi kết quả lại.
  - Vòng 4: Claude trả lời khách bằng text, `stop_reason = "end_turn"`. Vòng lặp kết thúc.
- **Đề thi hỏi thế nào:** Câu hỏi thường mô tả một vòng lặp chạy sai (dừng sớm, chạy mãi, bỏ sót kết quả tool) và hỏi cách sửa. **Đáp án đúng** luôn dựa vào `stop_reason`. **Đáp án sai hấp dẫn:** "kiểm tra xem response có text không", "tìm cụm từ 'task complete'", "giới hạn 10 vòng".

#### K1.1.2
> How tool results are appended to conversation history so the model can reason about the next action

- **Ý nghĩa:** Sau mỗi vòng có tool:
  - Append **assistant message** của Claude (gồm cả khối text và khối `tool_use`) vào `messages`.
  - Append tiếp một **user message** chứa các khối `tool_result`, mỗi khối mang `tool_use_id` khớp với khối `tool_use` tương ứng.
  - Lần gọi kế tiếp gửi **toàn bộ history** này.
- **Vì sao:** Mỗi lần gọi API, model chỉ biết những gì có trong history được gửi lên (API không giữ trạng thái giữa các lần gọi; đây là kiến thức chung về Messages API, **ngoài Exam Guide**). Nếu không append tool result, model không biết tool đã trả về gì. Khi đó nó sẽ gọi lại cùng tool, đoán bừa kết quả (hallucinate), hoặc không suy luận được bước kế tiếp.
- **Ví dụ (Scenario 1):** `lookup_order` trả về `{"status": "delivered", "delivered_at": "2026-11-20", "amount": 129.00}`. Nhờ kết quả này nằm trong history, Claude suy luận được: "đã giao 10 ngày, vẫn trong hạn 30 ngày, hoàn 129 USD". Nếu kết quả không được append, Claude không biết đơn đã giao hay chưa.
- **Đề thi hỏi thế nào:** Triệu chứng kiểu "agent gọi `lookup_order` lặp đi lặp lại với cùng tham số" hoặc "agent trả lời như thể chưa từng tra đơn" có nguyên nhân là **tool result không được append vào history**. Đáp án sai thường đổ lỗi cho tool description hoặc đề xuất thêm câu "đừng gọi lại tool" vào prompt.

#### K1.1.3
> The distinction between model-driven decision-making (Claude reasons about which tool to call next based on context) and pre-configured decision trees or tool sequences

- **Ý nghĩa:**
  - **Model-driven:** Claude đọc context (yêu cầu của người dùng và các tool result trước đó) rồi **tự chọn** tool tiếp theo và tham số của nó.
  - **Pre-configured decision tree / tool sequence:** lập trình viên viết sẵn `if/else` hoặc một chuỗi tool cố định (A rồi B rồi C), và model chỉ điền nội dung.
- **Vì sao:** Agentic loop có giá trị nhờ **khả năng thích ứng** với những tình huống không lường trước, chẳng hạn khách hỏi cùng lúc ba việc hoặc đơn hàng có trạng thái lạ. Cây quyết định cứng thì vỡ khi gặp case ngoài cây. Tuy vậy, model-driven **không có nghĩa là bỏ mọi ràng buộc**: với những bước bắt buộc về nghiệp vụ, ta thêm guardrail bằng code (TS 1.4, TS 1.5). Model vẫn tự quyết định trong vùng còn lại.
- **Ví dụ (Scenario 4):** Dev hỏi "Hàm `calculateTax` được gọi ở đâu và vì sao sai với đơn quốc tế?". Claude tự quyết định chạy `Grep "calculateTax"`, rồi `Read` file tìm được, rồi phát hiện có import từ `intl/rates.ts` nên `Read` tiếp file đó. Chuỗi này không thể viết sẵn vì phụ thuộc vào thứ tìm thấy ở mỗi bước.
- **Đề thi hỏi thế nào:**
  - Với tác vụ mở, cần thích ứng: **đáp án đúng** là để model tự chọn tool dựa trên context. **Đáp án sai:** "hard-code chuỗi tool cố định cho mọi request".
  - **Bẫy ngược:** với ràng buộc nghiệp vụ quan trọng (xác minh danh tính trước khi hoàn tiền), đáp án đúng **không phải** "cứ để model tự quyết" mà là thêm prerequisite gate (Sample Q1). Gate chỉ ép **thứ tự tối thiểu bắt buộc**, không biến toàn bộ agent thành decision tree.

### Skills

#### S1.1.1
> Implementing agentic loop control flow that continues when stop_reason is "tool_use" and terminates when stop_reason is "end_turn"

- **Ý nghĩa:** Điều kiện của vòng lặp được viết **trực tiếp theo `stop_reason`**: `"tool_use"` thì chạy tool và lặp tiếp, `"end_turn"` thì trả câu trả lời cuối và thoát.
- **Vì sao:** `stop_reason` là tín hiệu do API sinh ra, có cấu trúc và tất định, không phụ thuộc cách model diễn đạt. Đây là cách duy nhất biết chắc model đang chờ kết quả tool hay đã hoàn thành.
- **Ví dụ (Exercise 1, bước 2):** "Implement an agentic loop that checks stop_reason to decide whether to continue tool execution or present the final response; handle both 'tool_use' and 'end_turn'."
- **Đề thi hỏi thế nào:** Đáp án đúng nêu đúng cặp `tool_use → continue` và `end_turn → terminate`. Phụ lục còn liệt kê `max_tokens`; xử lý các `stop_reason` khác (ví dụ `max_tokens` nghĩa là response bị cắt) là kiến thức API chung, **ngoài phạm vi chi tiết của TS 1.1**. Khi gặp, chỉ cần biết đó **không phải** tín hiệu "hoàn thành".

#### S1.1.2
> Adding tool results to conversation context between iterations so the model can incorporate new information into its reasoning

- **Ý nghĩa:** Giữa hai lần gọi, code phải append assistant message (có `tool_use`) và user message (có `tool_result` với `tool_use_id` khớp). Nếu Claude yêu cầu nhiều tool trong một response, phải trả **đủ** tool_result cho từng tool.
- **Vì sao:** Đây là cách model "học" được thông tin mới trong lúc chạy. Kể cả khi tool **lỗi**, vẫn phải trả về tool_result mô tả lỗi (liên quan `isError` và structured errors ở Domain 2 TS 2.2) để model quyết định retry, đổi hướng hay giải thích cho người dùng. Nuốt lỗi im lặng khiến model mù thông tin.
- **Ví dụ (Scenario 1):** `process_refund` trả lỗi `{"errorCategory": "business", "isRetryable": false, "description": "Order outside 30-day return window"}` (vi phạm policy là lỗi **business** theo TS 2.2, không phải validation). Lỗi này được append thành tool_result, nên Claude giải thích cho khách lý do không thể hoàn tiền thay vì thử lại vô ích (Exercise 1, bước 3).
- **Đề thi hỏi thế nào:** Đáp án đúng: "append the tool result (including error details) to the conversation before the next request". Đáp án sai: "chỉ gửi lại tin nhắn mới nhất", "tóm tắt tool result vào system prompt", "bỏ qua tool lỗi".

#### S1.1.3
> Avoiding anti-patterns such as parsing natural language signals to determine loop termination, setting arbitrary iteration caps as the primary stopping mechanism, or checking for assistant text content as a completion indicator

- **Ý nghĩa:** Có ba anti-pattern cần nhận diện:
  1. **Parse ngôn ngữ tự nhiên** để quyết định dừng, ví dụ tìm "I'm done", "Task complete", "Hoàn tất".
  2. **Iteration cap tùy ý làm cơ chế dừng chính**, ví dụ "dừng sau 5 vòng".
  3. **Coi việc có text trong response là dấu hiệu xong.**
- **Vì sao:**
  1. Cách diễn đạt của model thay đổi theo ngữ cảnh và ngôn ngữ, nên câu chữ không phải tín hiệu tin cậy. Model có thể viết "I'm done checking the order, now let me process the refund" trong khi vẫn còn việc.
  2. Cap tùy ý có hai mặt hại: cắt ngang việc hợp lệ cần nhiều vòng, hoặc để vòng lặp vô ích chạy đến tận cap. Lưu ý chữ **"primary"**: cap làm **lưới an toàn phụ** (safety net, chống loop vô hạn) thì chấp nhận được, chỉ sai khi nó là cơ chế dừng *chính*.
  3. Một response có thể chứa **cả text lẫn `tool_use`**, ví dụ "Để tôi kiểm tra đơn hàng của bạn" đi kèm khối `tool_use: lookup_order`. Nếu thấy text là dừng, vòng lặp sẽ thoát sớm và tool không bao giờ được chạy.
- **Ví dụ (Scenario 1):** Agent trả lời khách "Let me look that up for you…" rồi im lặng, không có kết quả. Nguyên nhân là code thoát loop khi thấy content có text, trong khi `stop_reason` là `"tool_use"`.
- **Đề thi hỏi thế nào:** Ba anti-pattern này chính là ba **distractor kinh điển** của đề. Đáp án đúng luôn là "base termination on `stop_reason`". Một biến thể khó: "thêm max-iteration cap như safety net, còn dừng chính theo `end_turn`" là **chấp nhận được**. "Dùng cap 10 vòng thay cho kiểm tra stop_reason" là **sai**.

### Snippet minh họa (minh họa, không có trong Exam Guide)

```python
import anthropic

client = anthropic.Anthropic()
MAX_SAFETY_ITERATIONS = 25  # chỉ là safety net, KHÔNG phải cơ chế dừng chính

def run_agent(user_message: str, tools: list, system: str) -> str:
    messages = [{"role": "user", "content": user_message}]
    for _ in range(MAX_SAFETY_ITERATIONS):
        response = client.messages.create(
            model="claude-...", max_tokens=4096,
            system=system, tools=tools, messages=messages,
        )
        # K1.1.2 / S1.1.2: luôn append assistant message (có thể chứa cả text + tool_use)
        messages.append({"role": "assistant", "content": response.content})

        if response.stop_reason == "end_turn":          # S1.1.1: dừng theo tín hiệu có cấu trúc
            return "".join(b.text for b in response.content if b.type == "text")

        if response.stop_reason == "tool_use":          # S1.1.1: tiếp tục
            tool_results = []
            for block in response.content:
                if block.type == "tool_use":
                    try:
                        result = execute_tool(block.name, block.input)
                        tool_results.append({"type": "tool_result",
                                             "tool_use_id": block.id,
                                             "content": result})
                    except ToolError as e:               # lỗi cũng phải trả về cho model
                        tool_results.append({"type": "tool_result",
                                             "tool_use_id": block.id,
                                             "content": e.to_structured_json(),
                                             "is_error": True})
            messages.append({"role": "user", "content": tool_results})
            continue

        # stop_reason khác (vd max_tokens): xử lý riêng, KHÔNG coi là "xong" (ngoài Exam Guide)
        raise UnexpectedStop(response.stop_reason)
    raise SafetyCapReached()  # cap chỉ là lưới an toàn

# ANTI-PATTERN (S1.1.3), KHÔNG làm:
# if "task complete" in text: break          -> parse ngôn ngữ tự nhiên
# if any(b.type == "text" for b in content)  -> coi có text là xong
# for i in range(5): ...  (không check stop_reason) -> cap là cơ chế chính
```

**Tóm tắt TS 1.1:** Vòng lặp: gửi request, đọc `stop_reason`, nếu `"tool_use"` thì chạy tool, append `tool_result`, rồi lặp lại; `"end_turn"` thì dừng. Model tự chọn tool kế tiếp dựa trên history. Không dừng theo câu chữ, không dùng cap làm cơ chế chính, không coi "có text" là xong.

---

## TS 1.2: Orchestrate multi-agent systems with coordinator-subagent patterns

### Knowledge

#### K1.2.1
> Hub-and-spoke architecture where a coordinator agent manages all inter-subagent communication, error handling, and information routing

- **Ý nghĩa:** Kiến trúc dạng bánh xe. Coordinator là **trục (hub)**, các subagent là **nan hoa (spoke)**. Subagent **không nói chuyện trực tiếp với nhau**. Mọi giao tiếp, xử lý lỗi và định tuyến thông tin đều đi qua coordinator.
- **Vì sao:** Khi có một điểm điều phối duy nhất thì:
  - nhìn thấy được toàn bộ luồng (observability);
  - xử lý lỗi theo một chính sách thống nhất;
  - kiểm soát được thông tin nào đến tay subagent nào.
  Nếu subagent gọi nhau trực tiếp (mesh), luồng sẽ khó debug, lỗi bị nuốt ở giữa, và không ai có cái nhìn tổng thể để phát hiện thiếu sót.
- **Ví dụ (Scenario 3):** Coordinator gọi web search subagent và document analysis subagent, nhận kết quả, rồi chính coordinator chuyển kết quả cho synthesis subagent. Web search agent **không** gửi kết quả thẳng cho synthesis.
- **Đề thi hỏi thế nào:** Đáp án đúng: "route through the coordinator". Đáp án sai: "cho subagent giao tiếp trực tiếp để giảm latency" hoặc "dùng shared memory chung giữa các subagent". Cần phân biệt với Sample Q9 (Domain 2): ở đó cho synthesis agent một tool `verify_fact` có phạm vi hẹp để tự tra **sự kiện đơn giản**. Đó là việc cấp tool theo least privilege, **không** phải mở kênh subagent nói chuyện với subagent. Trường hợp phức tạp vẫn đi qua coordinator.

#### K1.2.2
> How subagents operate with isolated context—they do not inherit the coordinator's conversation history automatically

- **Ý nghĩa:** Mỗi subagent bắt đầu với một **context riêng, trống**. Nó chỉ biết system prompt của nó, prompt mà coordinator gửi, và những gì nó tự thu thập. Nó **không tự thấy** history của coordinator hay kết quả của subagent khác.
- **Vì sao:** Cách ly context là chủ ý thiết kế: giúp subagent tập trung, không bị nhiễu bởi history dài, và tiết kiệm context window (liên quan Domain 5 TS 5.4). Hệ quả là **mọi thông tin subagent cần đều phải được truyền tường minh** (TS 1.3).
- **Ví dụ (Scenario 3):** Người dùng đã nói với coordinator "chỉ dùng nguồn sau 2023". Nếu coordinator không đưa ràng buộc này vào prompt của web search subagent, subagent sẽ trả về cả nguồn năm 2019.
- **Đề thi hỏi thế nào:** Triệu chứng "subagent bỏ qua yêu cầu mà người dùng đã nói với coordinator" hoặc "synthesis agent không biết kết quả search" có nguyên nhân là **context không được truyền tường minh**. Đáp án sai: "subagent tự thừa hưởng history nên lỗi ở chỗ khác", "bật chế độ shared memory".

#### K1.2.3
> The role of the coordinator in task decomposition, delegation, result aggregation, and deciding which subagents to invoke based on query complexity

- **Ý nghĩa:** Coordinator có bốn vai trò:
  1. **Task decomposition:** chia câu hỏi lớn thành các phần.
  2. **Delegation:** giao từng phần cho đúng subagent, kèm đủ context.
  3. **Result aggregation:** gom và đánh giá kết quả.
  4. **Chọn subagent theo độ phức tạp của câu hỏi:** không phải lúc nào cũng gọi tất cả.
- **Vì sao:** Chất lượng đầu ra của cả hệ thống bị giới hạn bởi chất lượng phân rã của coordinator. Subagent làm tốt đến đâu cũng chỉ làm đúng phần được giao (Sample Q7).
- **Ví dụ (Scenario 3):** Câu "Dân số Pháp năm 2024 là bao nhiêu?" chỉ cần web search, không cần document analysis hay report generation. Câu "Tác động của AI tới thị trường lao động châu Âu 2020–2026" cần phân rã thành nhiều phần, gọi nhiều subagent rồi tổng hợp.
- **Đề thi hỏi thế nào:** Khi đầu ra thiếu, sai phạm vi hay trùng lặp, hãy nghĩ ngay đến **trách nhiệm của coordinator** trước khi đổ lỗi cho subagent.

#### K1.2.4
> Risks of overly narrow task decomposition by the coordinator, leading to incomplete coverage of broad research topics

- **Ý nghĩa:** Nếu coordinator chia một chủ đề rộng thành các subtask quá hẹp hoặc lệch về một mảng, báo cáo cuối sẽ **thiếu cả một mảng lớn**, dù mọi subagent đều "thành công".
- **Vì sao:** Subagent không biết chủ đề gốc rộng đến đâu, nó chỉ thấy subtask của mình. Lỗi phân rã ở thượng nguồn lan xuống mọi bước và không có bước nào tự sửa được nếu không có cơ chế kiểm tra coverage.
- **Ví dụ (Sample Q7, Scenario 3):** Chủ đề "impact of AI on creative industries" bị chia thành "AI in digital art creation", "AI in graphic design", "AI in photography". Cả ba đều thuộc visual arts, nên báo cáo thiếu music, writing và film.
- **Đề thi hỏi thế nào:** Dấu hiệu nhận biết là **"mỗi subagent đều hoàn thành tốt, nhưng báo cáo thiếu phạm vi" kèm log cho thấy danh sách subtask**. Đáp án đúng: **coordinator decomposition too narrow**. Đáp án sai: đổ lỗi cho synthesis (thiếu chỉ dẫn phát hiện gap), cho web search (query chưa đủ rộng), hay cho document analysis (lọc quá chặt). Đó đều là các agent làm đúng trong phạm vi được giao.

### Skills

#### S1.2.1
> Designing coordinator agents that analyze query requirements and dynamically select which subagents to invoke rather than always routing through the full pipeline

- **Ý nghĩa:** Coordinator **phân tích yêu cầu trước**, sau đó chỉ gọi những subagent cần thiết. Không phải câu hỏi nào cũng chạy qua đủ search, analysis, synthesis và report.
- **Vì sao:** Chạy full pipeline cho mọi câu hỏi tốn latency và chi phí, lại có thể làm câu trả lời đơn giản bị "phình" ra không cần thiết. Chọn động giúp tài nguyên tương xứng với độ phức tạp.
- **Ví dụ (Scenario 3):** Người dùng chỉ đưa một PDF và hỏi "tóm tắt kết luận chính". Coordinator chỉ gọi document analysis, không gọi web search.
- **Đề thi hỏi thế nào:** Đáp án đúng: "coordinator analyzes the query and selects only the relevant subagents". Đáp án sai: "always run the full pipeline for consistency", hoặc "thêm một classifier bên ngoài" (quá phức tạp khi coordinator vốn đã làm được việc này).

#### S1.2.2
> Partitioning research scope across subagents to minimize duplication (e.g., assigning distinct subtopics or source types to each agent)

- **Ý nghĩa:** Khi chạy nhiều subagent cùng loại hoặc song song, coordinator chia **phạm vi không chồng lấn**, theo subtopic riêng hoặc theo loại nguồn riêng.
- **Vì sao:** Nếu nhiều subagent cùng nhận "research AI in healthcare", chúng sẽ tìm ra cùng những bài báo. Kết quả là tốn công gấp đôi, synthesis phải loại trùng, và coverage không tăng.
- **Ví dụ (Scenario 3):** Chủ đề "AI in creative industries" được chia: subagent A lo visual arts, B lo music, C lo writing/publishing, D lo film/TV. Hoặc chia theo nguồn: A lo academic papers, B lo báo chí ngành, C lo báo cáo chính phủ.
- **Đề thi hỏi thế nào:** Triệu chứng "các subagent trả về nhiều kết quả trùng nhau" dẫn đến đáp án đúng **"partition scope by distinct subtopics/source types"**. Đáp án sai: "thêm bước dedupe ở synthesis" (chỉ chữa triệu chứng, công sức trùng lặp vẫn bị lãng phí), "giảm số subagent xuống 1" (mất tính song song).

#### S1.2.3
> Implementing iterative refinement loops where the coordinator evaluates synthesis output for gaps, re-delegates to search and analysis subagents with targeted queries, and re-invokes synthesis until coverage is sufficient

- **Ý nghĩa:** Coordinator không dừng ở lần synthesis đầu. Nó:
  1. **Đánh giá** đầu ra synthesis xem còn thiếu gì (gap).
  2. **Giao lại** cho search/analysis với **query nhắm đúng chỗ thiếu**.
  3. **Gọi lại synthesis** với dữ liệu bổ sung.
  4. Lặp lại **đến khi coverage đủ**.
- **Vì sao:** Lần phân rã đầu tiên khó hoàn hảo, nhất là với chủ đề rộng. Vòng refinement là cơ chế tự sửa, đồng thời là "phòng tuyến thứ hai" chống lại lỗi phân rã hẹp ở K1.2.4.
- **Ví dụ (Scenario 3):** Bản synthesis đầu tiên có số liệu cho Mỹ và EU nhưng không có châu Á. Coordinator phát hiện gap, gọi web search với query "AI adoption creative industries Japan Korea China 2024", rồi gọi lại synthesis.
- **Đề thi hỏi thế nào:** Đáp án đúng: "coordinator evaluates for gaps and re-delegates with targeted queries". Đáp án sai: "chạy lại toàn bộ pipeline với cùng query" (không nhắm vào gap), "tăng max_tokens cho synthesis" (không giải quyết thiếu dữ liệu), "bảo synthesis tự bịa phần thiếu" hoặc "tự search" (vi phạm phân vai).

#### S1.2.4
> Routing all subagent communication through the coordinator for observability, consistent error handling, and controlled information flow

- **Ý nghĩa:** Đây là phiên bản kỹ năng của K1.2.1. Khi thiết kế, mọi kết quả, lỗi và yêu cầu của subagent đều quay về coordinator.
- **Vì sao:** Có ba lợi ích được nêu rõ trong bullet:
  - **Observability:** log tập trung, trace được quyết định.
  - **Consistent error handling:** một chính sách thống nhất khi subagent timeout hoặc lỗi. Liên quan Sample Q8 (Domain 5): subagent trả structured error context về coordinator để coordinator quyết định retry, đổi hướng hay đi tiếp với kết quả một phần.
  - **Controlled information flow:** coordinator chọn thông tin nào được chuyển tiếp, tránh nhồi dữ liệu thừa vào subagent.
- **Ví dụ (Exercise 4, bước 4):** Mô phỏng web search subagent bị timeout. Coordinator nhận structured error (failure type, attempted query, partial results), tiếp tục với kết quả một phần và ghi chú vùng chưa được bao phủ.
- **Đề thi hỏi thế nào:** Đáp án sai: "subagent tự retry vô hạn rồi trả 'search unavailable' chung chung", "subagent bắt lỗi và trả tập rỗng đánh dấu success", "ném exception làm dừng cả workflow" (các distractor của Sample Q8).

### Snippet minh họa (minh họa, không có trong Exam Guide)

```text
# System prompt của coordinator (Scenario 3)
You coordinate a research team. Subagents: web_search, doc_analysis, synthesis, report.

GOAL: Produce a cited report that fully covers the user's topic.

1. Analyze the query. Simple factual question -> call only the subagent(s) needed.
   Do NOT run the full pipeline by default.                                  (S1.2.1)
2. Before delegating, list ALL major sub-domains of the topic
   (e.g., "creative industries" = visual arts, music, writing, film/TV, games...).
   Check the list for breadth before assigning.                               (K1.2.4)
3. Give each subagent a DISTINCT subtopic or source type (no overlap).        (S1.2.2)
4. Include in each subagent prompt every constraint and prior finding it needs;
   subagents do not see this conversation.                                    (K1.2.2)
5. After synthesis: compare coverage against the sub-domain list. If gaps exist,
   re-delegate targeted queries, then re-run synthesis. Repeat until covered. (S1.2.3)
6. Subagent errors come back to you; decide retry / alternative / proceed with
   partial results and annotate the gap.                                      (S1.2.4)

QUALITY CRITERIA: every claim has a source; contested findings are marked as contested.
```

**Tóm tắt TS 1.2:** Kiến trúc hub-and-spoke: mọi thứ đi qua coordinator, và subagent có context cách ly. Coordinator chịu trách nhiệm phân rã, giao việc, tổng hợp và chọn subagent theo độ phức tạp. Câu "subagent nào cũng thành công nhưng báo cáo thiếu mảng" có lời giải là **phân rã quá hẹp ở coordinator**. Hai cách phòng ngừa: chia scope không chồng lấn và chạy vòng refinement theo gap.

---

## TS 1.3: Configure subagent invocation, context passing, and spawning

### Knowledge

#### K1.3.1
> The Task tool as the mechanism for spawning subagents, and the requirement that allowedTools must include "Task" for a coordinator to invoke subagents

- **Ý nghĩa:** Trong Claude Agent SDK, coordinator spawn subagent bằng cách **gọi Task tool**. Muốn gọi được Task tool thì **`allowedTools` của coordinator phải chứa `"Task"`**.
- **Vì sao:** Task tool vẫn là một tool, nên phải được cho phép như mọi tool khác. Thiếu `"Task"` trong `allowedTools`, coordinator không thể spawn subagent. Nó sẽ tự làm mọi việc, hoặc báo không làm được.
- **Ví dụ (Exercise 4, bước 1):** "Coordinator delegating to ≥2 subagents… coordinator's allowedTools includes 'Task'".
- **Đề thi hỏi thế nào:** Triệu chứng kiểu "đã định nghĩa subagent nhưng coordinator không bao giờ gọi chúng, chỉ tự làm" thì kiểm tra **`allowedTools` có `"Task"` chưa**. Đáp án sai: "viết lại description của subagent", "nhắc trong prompt hãy dùng subagent". Một số phiên bản SDK hoặc Claude Code mới có thể đổi tên tool này (**ngoài Exam Guide**). Khi đi thi, dùng đúng thuật ngữ của Exam Guide là **Task tool / "Task"**.

#### K1.3.2
> That subagent context must be explicitly provided in the prompt—subagents do not automatically inherit parent context or share memory between invocations

- **Ý nghĩa:** Có hai ý:
  1. Subagent **không thừa hưởng** context của parent.
  2. Subagent **không có bộ nhớ chung giữa các lần gọi**. Lần gọi thứ hai cùng loại subagent cũng không nhớ gì từ lần thứ nhất.
  Vì vậy mọi thứ cần thiết phải nằm **trong prompt** của Task call.
- **Vì sao:** Đây là hệ quả trực tiếp của K1.2.2. Lỗi phổ biến là coi subagent như "đồng nghiệp đã nghe toàn bộ cuộc họp", trong khi thực tế mỗi lần gọi nó là một người mới hoàn toàn.
- **Ví dụ (Scenario 3):** Lần 1 gọi synthesis với dữ liệu A. Lần 2 gọi synthesis để bổ sung gap B. Nếu lần 2 chỉ gửi B, synthesis sẽ viết một báo cáo chỉ có B. Phải gửi **cả A, B và bản nháp trước** (hoặc dữ liệu đầy đủ) trong prompt.
- **Đề thi hỏi thế nào:** Đáp án đúng: "include the needed findings/context directly in the subagent prompt". Đáp án sai: "subagent sẽ nhớ từ lần trước", "dùng biến toàn cục / shared memory", "chỉ gửi ID của kết quả trước". Việc lưu state ra file manifest để phục hồi sau crash là chủ đề Domain 5 TS 5.4. Ngay cả trong cách đó, coordinator vẫn phải **chỉ rõ** cho subagent đọc file nào.

#### K1.3.3
> The AgentDefinition configuration including descriptions, system prompts, and tool restrictions for each subagent type

- **Ý nghĩa:** Mỗi loại subagent được cấu hình bằng một **AgentDefinition** gồm:
  - **description:** subagent này làm gì và khi nào nên dùng. Coordinator dựa vào đây để chọn.
  - **system prompt:** vai trò, cách làm, định dạng đầu ra.
  - **tool restrictions:** danh sách tool subagent được phép dùng.
- **Vì sao:**
  - Description rõ thì coordinator chọn đúng subagent (tương tự nguyên tắc tool description ở Domain 2 TS 2.1).
  - System prompt riêng giúp subagent chuyên môn hóa.
  - Tool restrictions áp dụng **least privilege**: synthesis không cần quyền web search đầy đủ (Sample Q9), document analysis không cần `Write`. Cách này giảm rủi ro và giảm nhầm lẫn khi chọn tool (Domain 2 TS 2.3).
- **Ví dụ (Scenario 3):** `web_search` chỉ có các tool tìm kiếm. `doc_analysis` chỉ có `Read`/`Grep`. `synthesis` không có tool tìm kiếm, chỉ nhận dữ liệu qua prompt (hoặc một tool hẹp `verify_fact` như Sample Q9).
- **Đề thi hỏi thế nào:** Đáp án đúng: cấu hình qua AgentDefinition với tool giới hạn theo vai trò. Đáp án sai: "cho mọi subagent toàn bộ tools cho linh hoạt" (over-provisioning, là distractor C của Sample Q9).

#### K1.3.4
> Fork-based session management for exploring divergent approaches from a shared analysis baseline

- **Ý nghĩa:** Từ **một điểm phân tích chung** (baseline), ta có thể **fork** thành nhiều nhánh độc lập, mỗi nhánh thử một hướng khác. Các nhánh đều có sẵn context của baseline nhưng không ảnh hưởng lẫn nhau.
- **Vì sao:** Không phải phân tích lại từ đầu cho từng hướng, lại giữ được sự so sánh công bằng vì cùng xuất phát điểm. Chi tiết về `fork_session` nằm ở TS 1.7.
- **Ví dụ (Scenario 4):** Đã phân tích xong module thanh toán. Fork nhánh A thử refactor theo Strategy pattern, nhánh B thử tách microservice, rồi so sánh.
- **Đề thi hỏi thế nào:** Đáp án đúng: "fork from the shared analysis". Đáp án sai: "mở hai session mới và phân tích lại từ đầu" (tốn công, baseline có thể khác nhau), "làm tuần tự trong cùng một session" (hướng A làm nhiễu hướng B).

### Skills

#### S1.3.1
> Including complete findings from prior agents directly in the subagent's prompt (e.g., passing web search results and document analysis outputs to the synthesis subagent)

- **Ý nghĩa:** Khi gọi subagent ở bước sau, coordinator đưa **đầy đủ** kết quả của các agent trước **thẳng vào prompt**, không phải bản tóm tắt sơ sài hay một con trỏ.
- **Vì sao:** Synthesis chỉ tổng hợp được những gì nó nhìn thấy. Nếu coordinator tóm tắt quá tay, chi tiết, trích dẫn và số liệu sẽ mất, và báo cáo sẽ thiếu nguồn hoặc sai.
- **Ví dụ (Scenario 3):** Prompt cho synthesis gồm: `<web_search_results>` chứa toàn bộ claim, evidence và URL; `<document_analysis>` chứa toàn bộ kết quả phân tích PDF; cộng với mục tiêu và tiêu chí chất lượng.
- **Đề thi hỏi thế nào:** Đáp án đúng: "pass complete findings directly in the prompt". Đáp án sai: "synthesis sẽ tự truy cập kết quả của agent trước", "chỉ gửi kết luận chính để tiết kiệm token". Cần cân bằng với Domain 5: có thể **trích fact có cấu trúc** từ output dài dòng (TS 5.1), nhưng không được làm mất claim, evidence hay nguồn.

#### S1.3.2
> Using structured data formats to separate content from metadata (source URLs, document names, page numbers) when passing context between agents to preserve attribution

- **Ý nghĩa:** Khi truyền dữ liệu giữa các agent, dùng định dạng có cấu trúc (JSON, XML tags) để **tách nội dung** (claim, evidence) **khỏi metadata** (URL nguồn, tên tài liệu, số trang, ngày xuất bản).
- **Vì sao:** Nếu trộn vào một đoạn văn tự do, qua mỗi bước tóm tắt nguồn sẽ rơi rụng hoặc bị gán nhầm claim. Có cấu trúc thì attribution được giữ nguyên đến báo cáo cuối. Liên quan Domain 5 TS 5.6 (provenance).
- **Ví dụ (Exercise 4, bước 3):** Mỗi finding có dạng `{claim, evidence_excerpt, source_url / document_name, page, publication_date}`. Cần kiểm tra synthesis giữ được attribution.
- **Đề thi hỏi thế nào:** Triệu chứng "báo cáo cuối có claim nhưng mất hoặc sai nguồn" có đáp án **"structured format separating content from metadata"**. Đáp án sai: "dặn synthesis nhớ ghi nguồn", "ghép tất cả thành một đoạn văn".

#### S1.3.3
> Spawning parallel subagents by emitting multiple Task tool calls in a single coordinator response rather than across separate turns

- **Ý nghĩa:** Muốn các subagent **chạy song song**, coordinator phải đưa **nhiều khối Task `tool_use` trong cùng một response**. Nếu mỗi lượt chỉ gọi một Task, các subagent sẽ chạy tuần tự.
- **Vì sao:** Các subtask độc lập không cần chờ nhau. Gọi trong một response cho phép chạy đồng thời, nên latency xấp xỉ subtask chậm nhất thay vì tổng thời gian của tất cả.
- **Ví dụ (Exercise 4, bước 2):** Coordinator gửi cùng lúc `Task(web_search, "music")`, `Task(web_search, "film")`, `Task(doc_analysis, "report.pdf")`. Bài tập yêu cầu đo latency so với chạy tuần tự.
- **Đề thi hỏi thế nào:** Câu hỏi về latency của các subtask độc lập có đáp án đúng **"multiple Task calls in a single coordinator response"**. Đáp án sai: "spawn từng subagent ở các turn riêng", "tạo thêm coordinator", "dùng model nhanh hơn". Lưu ý: chỉ song song hóa các bước **độc lập**. Bước phụ thuộc, như synthesis cần kết quả search, vẫn phải chạy sau.

#### S1.3.4
> Designing coordinator prompts that specify research goals and quality criteria rather than step-by-step procedural instructions, to enable subagent adaptability

- **Ý nghĩa:** Prompt mà coordinator gửi cho subagent (và prompt của coordinator) nên nêu **mục tiêu** và **tiêu chí chất lượng**, ví dụ "tìm bằng chứng định lượng về X, ưu tiên nguồn peer-reviewed sau 2022, mỗi claim kèm nguồn". Không nên viết **thủ tục từng bước** kiểu "bước 1 search 'X', bước 2 mở 3 kết quả đầu, bước 3…".
- **Vì sao:** Thủ tục cứng không thích ứng được với thực tế. Nếu 3 kết quả đầu là rác, subagent vẫn làm theo. Mục tiêu kèm tiêu chí cho phép subagent tự điều chỉnh chiến lược mà vẫn đạt chuẩn.
- **Ví dụ (Scenario 3):** Prompt tốt: "Goal: identify how AI tools changed music production workflows 2022–2026. Quality: ≥5 independent sources, include at least one quantitative figure, flag conflicting claims." Prompt kém: "Search 'AI music'. Read top 3. Summarize."
- **Đề thi hỏi thế nào:** Đáp án đúng: "goals + quality criteria". Đáp án sai: "detailed step-by-step procedure for consistency". Distractor này hấp dẫn vì nghe có vẻ chặt chẽ, nhưng nó làm giảm khả năng thích ứng.

### Snippet minh họa (minh họa, không có trong Exam Guide; tên tham số có thể khác theo phiên bản SDK)

```python
from claude_agent_sdk import ClaudeAgentOptions, AgentDefinition

options = ClaudeAgentOptions(
    system_prompt=COORDINATOR_PROMPT,            # goals + quality criteria (S1.3.4)
    allowed_tools=["Task"],                      # K1.3.1: thiếu "Task" thì không spawn được subagent
    agents={                                     # K1.3.3: AgentDefinition cho từng loại
        "web_search": AgentDefinition(
            description="Finds recent web sources on a GIVEN subtopic. Use for external evidence.",
            prompt="Return findings as JSON: claim, evidence_excerpt, source_url, publication_date.",
            tools=["WebSearch", "WebFetch"],     # least privilege
        ),
        "doc_analysis": AgentDefinition(
            description="Analyzes provided documents (PDF/text). Use when the user supplies files.",
            prompt="Return JSON: claim, evidence_excerpt, document_name, page.",
            tools=["Read", "Grep"],
        ),
        "synthesis": AgentDefinition(
            description="Combines findings PASSED IN THE PROMPT into a cited draft.",
            prompt="Preserve every source attribution. Mark contested findings.",
            tools=[],                            # chỉ dùng dữ liệu được truyền vào prompt
        ),
    },
)
```

```json
// S1.3.2: payload có cấu trúc mà coordinator đưa vào prompt của synthesis (S1.3.1: đầy đủ, không tóm tắt mất nguồn)
{
  "goal": "Impact of AI on creative industries, 2022-2026",
  "findings": [
    {"claim": "AI-assisted mastering adoption reached X% of indie releases",
     "evidence_excerpt": "...", "source_url": "https://...", "publication_date": "2025-03-14",
     "found_by": "web_search/music"},
    {"claim": "...", "evidence_excerpt": "...", "document_name": "WIPO_report.pdf", "page": 42,
     "found_by": "doc_analysis"}
  ],
  "known_gaps": ["games industry not yet covered"]
}
```

```text
# S1.3.3: một response của coordinator chứa NHIỀU Task call (chạy song song)
[tool_use Task {subagent: "web_search", prompt: "Goal: AI in music production ..."}]
[tool_use Task {subagent: "web_search", prompt: "Goal: AI in film/TV production ..."}]
[tool_use Task {subagent: "doc_analysis", prompt: "Analyze WIPO_report.pdf for ..."}]
```

**Tóm tắt TS 1.3:** Spawn subagent bằng **Task tool**, và `allowedTools` của coordinator phải có `"Task"`. Subagent không thừa hưởng hay chia sẻ bộ nhớ, nên phải đưa **đầy đủ** findings vào prompt dưới dạng **có cấu trúc** (tách content và metadata để giữ attribution). Muốn song song thì phát **nhiều Task call trong một response**. Prompt nêu **mục tiêu và tiêu chí**, không viết thủ tục. AgentDefinition gồm description, system prompt và tool restrictions. Fork để thử nhiều hướng từ cùng một baseline.

---

## TS 1.4: Implement multi-step workflows with enforcement and handoff patterns

### Knowledge

#### K1.4.1
> The difference between programmatic enforcement (hooks, prerequisite gates) and prompt-based guidance for workflow ordering

- **Ý nghĩa:**
  - **Programmatic enforcement:** code (hook, prerequisite gate) **chặn thật**. Tool call sai thứ tự sẽ bị từ chối, model không thể vượt qua.
  - **Prompt-based guidance:** viết vào system prompt hoặc few-shot "hãy làm A trước B". Model **thường** làm theo nhưng không có gì bảo đảm.
- **Vì sao:** Hai cách khác nhau về bản chất: một bên **tất định (deterministic)**, một bên **xác suất (probabilistic)**. Chọn cách nào tùy hậu quả khi sai.
- **Ví dụ (Scenario 1):** Prompt "LUÔN gọi get_customer trước" vẫn có 12% trường hợp bị bỏ qua (Sample Q1). Gate trong code chặn được 100% các lần gọi `lookup_order` khi chưa có verified ID.
- **Đề thi hỏi thế nào:** Đây là **cặp đối lập trọng tâm nhất** của Domain 1. Với workflow ordering có hậu quả nghiêm trọng, đáp án đúng là programmatic. Mọi phương án "tăng cường prompt" là distractor.

#### K1.4.2
> When deterministic compliance is required (e.g., identity verification before financial operations), prompt instructions alone have a non-zero failure rate

- **Ý nghĩa:** Prompt instruction, dù viết rõ, in hoa, hay kèm few-shot, vẫn có **tỷ lệ thất bại khác 0**. Khi yêu cầu là **phải tuân thủ 100%**, chỉ dùng prompt là không đủ.
- **Vì sao:** LLM là hệ xác suất. Với các thao tác tài chính, pháp lý hay bảo mật, chỉ một lần vi phạm cũng gây thiệt hại thật (hoàn tiền nhầm tài khoản). Ví dụ của chính bullet là "identity verification before financial operations".
- **Ví dụ (Sample Q1):** 12% số trường hợp agent bỏ `get_customer` và gọi `lookup_order` chỉ bằng tên khách tự khai, dẫn đến nhận diện sai tài khoản và hoàn tiền sai.
- **Đề thi hỏi thế nào:** Từ khóa cần để ý: **"financial consequences"**, **"compliance"**, **"must always"**, **"guaranteed"**, **"identity verification"**. Gặp các từ này thì chọn **programmatic**. Đáp án sai: "make the system prompt say MANDATORY", "add few-shot examples", "lower temperature".

#### K1.4.3
> Structured handoff protocols for mid-process escalation that include customer details, root cause analysis, and recommended actions

- **Ý nghĩa:** Khi phải chuyển cho người (escalate) giữa chừng, agent gửi một **gói bàn giao có cấu trúc** gồm ba nhóm: **customer details**, **root cause analysis** (đã tìm ra vấn đề gì) và **recommended actions** (đề xuất làm gì tiếp).
- **Vì sao:** Nhân viên nhận ca thường **không có quyền truy cập hoặc không có thời gian đọc transcript** (xem S1.4.3). Nếu bàn giao mơ hồ, họ phải hỏi lại khách từ đầu, khách bực, và thời gian xử lý tăng.
- **Ví dụ (Scenario 1):** Khách đòi hoàn 750 USD, vượt ngưỡng tự động. Agent escalate kèm: customer ID, đơn liên quan, nguyên nhân ("hàng giao sai màu, ảnh xác nhận"), số tiền, đề xuất ("approve full refund + 10% voucher").
- **Đề thi hỏi thế nào:** Đáp án đúng: **structured summary**. Đáp án sai: "chuyển nguyên transcript", "gửi ghi chú 'khách cần hỗ trợ hoàn tiền'", "để nhân viên tự đọc log". Quyết định *khi nào* nên escalate thuộc Domain 5 TS 5.2. Domain 1 tập trung vào *cách* handoff.

### Skills

#### S1.4.1
> Implementing programmatic prerequisites that block downstream tool calls until prerequisite steps have completed (e.g., blocking process_refund until get_customer has returned a verified customer ID)

- **Ý nghĩa:** Trong lớp thực thi tool (dispatcher hoặc hook), code giữ **state** (ví dụ `verified_customer_id`). Các tool phía sau (`lookup_order`, `process_refund`) **bị chặn** nếu state chưa thỏa. Khi bị chặn, trả về cho model một tool_result giải thích lý do để model tự sửa, tức là gọi `get_customer` trước.
- **Vì sao:** Gate bảo đảm thứ tự một cách tất định mà vẫn giữ tính model-driven ở các phần còn lại (K1.1.3). Model vẫn tự quyết định, nhưng không thể bỏ bước bắt buộc.
- **Ví dụ (Sample Q1):** Thêm prerequisite chặn `lookup_order` và `process_refund` cho đến khi `get_customer` trả về một verified customer ID.
- **Đề thi hỏi thế nào:** Đây là đáp án A của Sample Q1. Lưu ý chi tiết: gate chặn **cả `lookup_order` lẫn `process_refund`**, vì vấn đề bắt đầu từ việc tra đơn bằng tên chưa xác minh. Đáp án sai D, "routing classifier bật hoặc tắt tool theo loại request", giải quyết **tool availability**, không giải quyết **tool ordering**.

#### S1.4.2
> Decomposing multi-concern customer requests into distinct items, then investigating each in parallel using shared context before synthesizing a unified resolution

- **Ý nghĩa:** Khi một tin nhắn chứa nhiều vấn đề, agent:
  1. **Tách** thành từng mục riêng.
  2. **Điều tra từng mục song song**, dùng **context chung** (customer ID đã xác minh, lịch sử tài khoản) để không phải tra lại.
  3. **Tổng hợp** thành **một** phản hồi thống nhất.
- **Vì sao:** Nếu xử lý như một khối, agent dễ bỏ sót một vấn đề hoặc trả lời lộn xộn. Nếu xử lý tuần tự từng mục với từng câu trả lời riêng, khách nhận nhiều tin rời rạc, latency tăng và có thể mâu thuẫn. Context chung tránh xác minh trùng lặp.
- **Ví dụ (Scenario 1, Exercise 1 bước 5):** "Đơn #A123 bị trừ tiền 2 lần, đơn #B456 giao thiếu 1 món, và tôi muốn đổi email tài khoản." Agent xác minh khách một lần. Sau đó, song song: tra billing của A123, tra fulfillment của B456, kiểm tra quy trình đổi email. Cuối cùng gửi một phản hồi: "(1) đã hoàn khoản trừ trùng… (2) gửi bù món thiếu… (3) để đổi email bạn cần…".
- **Đề thi hỏi thế nào:** Đáp án đúng: "decompose into distinct concerns, investigate in parallel with shared context, synthesize one resolution". Đáp án sai: "chỉ xử lý vấn đề đầu tiên, yêu cầu khách mở ticket mới cho phần còn lại", "escalate toàn bộ vì phức tạp", "xử lý tuần tự và gửi ba tin riêng".

#### S1.4.3
> Compiling structured handoff summaries (customer ID, root cause, refund amount, recommended action) when escalating to human agents who lack access to the conversation transcript

- **Ý nghĩa:** Khi escalate, agent **soạn** (compile) bản tóm tắt có các trường cụ thể: **customer ID, root cause, refund amount, recommended action**, dành cho nhân viên **không thấy được transcript**.
- **Vì sao:** Cụm "who lack access to the conversation transcript" là lý do cốt lõi. Bản tóm tắt phải **tự đứng được một mình**: người nhận đọc xong là hành động được ngay, không cần hỏi lại.
- **Ví dụ (Scenario 1):** Khi `escalate_to_human` được gọi (do hook chặn refund 750 USD), payload là JSON với các trường trên, kèm danh sách những gì agent đã kiểm tra.
- **Đề thi hỏi thế nào:** Câu hỏi thường nói rõ "the human agent cannot see the chat history". Đáp án đúng: **structured summary với đủ trường**. Đáp án sai: "đính kèm transcript" (người nhận không xem được, hoặc quá dài), "gửi một dòng ghi chú", "yêu cầu khách giải thích lại cho nhân viên".

### Snippet minh họa (minh họa, không có trong Exam Guide)

```python
class SupportSession:
    def __init__(self):
        self.verified_customer_id = None

GATED_TOOLS = {"lookup_order", "process_refund"}   # S1.4.1 (Sample Q1: chặn cả hai)

def dispatch(session: SupportSession, name: str, args: dict) -> dict:
    # Prerequisite gate: deterministic, model không thể vượt qua
    if name in GATED_TOOLS and session.verified_customer_id is None:
        return {"isError": True, "errorCategory": "permission", "isRetryable": True,
                "description": "Blocked: call get_customer and obtain a verified customer ID first."}
    result = TOOLS[name](**args)
    if name == "get_customer" and result.get("verified"):
        session.verified_customer_id = result["customer_id"]
    return result
```

```json
// S1.4.3 / K1.4.3: payload structured handoff cho escalate_to_human
{
  "customer_id": "C-88213",
  "verified": true,
  "concerns": [
    {"order_id": "A123", "issue": "duplicate charge", "status": "resolved_by_agent"},
    {"order_id": "B456", "issue": "wrong item delivered (photo confirmed)", "status": "needs_human"}
  ],
  "root_cause": "Warehouse picked SKU-RED instead of SKU-BLUE; customer provided photo evidence.",
  "refund_amount": 750.00,
  "escalation_reason": "Refund exceeds $500 automated limit (blocked by policy hook).",
  "actions_already_taken": ["get_customer", "lookup_order B456", "photo verified"],
  "recommended_action": "Approve full refund of $750 and send prepaid return label."
}
```

**Tóm tắt TS 1.4:** Thứ tự bắt buộc có hậu quả tài chính hay compliance phải được bảo đảm bằng **prerequisite gate hoặc hook** (tất định). Prompt và few-shot luôn có tỷ lệ thất bại khác 0. Yêu cầu nhiều vấn đề thì tách ra, điều tra song song với context chung, rồi trả một lời giải thống nhất. Escalate thì kèm **structured handoff** (customer ID, root cause, amount, recommended action) cho người không thấy transcript.

---

## TS 1.5: Apply Agent SDK hooks for tool call interception and data normalization

### Knowledge

#### K1.5.1
> Hook patterns (e.g., PostToolUse) that intercept tool results for transformation before the model processes them

- **Ý nghĩa:** **PostToolUse hook** chạy **sau khi tool thực thi và trước khi kết quả tới model**. Hook có thể biến đổi kết quả: chuẩn hóa định dạng, lọc trường thừa, che dữ liệu nhạy cảm, v.v.
- **Vì sao:** Model nhận dữ liệu đã sạch và đồng nhất nên suy luận chính xác hơn. Việc chuẩn hóa do code làm thì tất định, không phụ thuộc model "nhớ" cách đọc từng định dạng.
- **Ví dụ (Scenario 1 / Scenario 4):** Hai MCP tool khác nhau: một trả `created: 1732924800` (Unix timestamp), một trả `"2026-11-30T00:00:00Z"` (ISO 8601). PostToolUse đưa cả hai về ISO 8601 trước khi Claude so sánh ngày.
- **Đề thi hỏi thế nào:** Đáp án đúng: "PostToolUse hook to normalize/transform results". Đáp án sai: "thêm vào prompt hướng dẫn cách đọc từng format", "yêu cầu model tự chuyển đổi".

#### K1.5.2
> Hook patterns that intercept outgoing tool calls to enforce compliance rules (e.g., blocking refunds above a threshold)

- **Ý nghĩa:** Có loại hook chạy **trước khi tool call được thực thi** (chặn lời gọi đi ra). Hook kiểm tra tham số và **chặn** nếu vi phạm quy tắc. Trong Claude Agent SDK / Claude Code, sự kiện này tên là **PreToolUse** (tên này **ngoài Exam Guide**; Exam Guide gọi là "tool call interception").
- **Vì sao:** Đây là "cổng" cuối trước khi hành động có tác động thật (chuyển tiền, xóa dữ liệu) xảy ra. Chặn ở đây là tất định.
- **Ví dụ (Scenario 1):** Claude gọi `process_refund(amount=750)`. Hook thấy `amount > 500` nên **chặn** và trả lý do về cho model.
- **Đề thi hỏi thế nào:** Cần phân biệt hai loại hook:
  - Hook **sau tool** (PostToolUse): biến đổi **kết quả**.
  - Hook **trước tool** (interception): chặn **lời gọi**.
  Muốn chặn hành động mà lại chọn hook xử lý kết quả là sai, vì lúc đó hành động đã xảy ra rồi.

#### K1.5.3
> The distinction between using hooks for deterministic guarantees versus relying on prompt instructions for probabilistic compliance

- **Ý nghĩa:** Hook cho **bảo đảm tất định**, prompt chỉ cho **tuân thủ xác suất**. Đây là cùng nguyên tắc với K1.4.1 và K1.4.2, áp dụng cho hook.
- **Vì sao:** Khi quy tắc nghiệp vụ **bắt buộc**, mọi tỷ lệ vi phạm khác 0 đều không chấp nhận được.
- **Ví dụ:** Prompt "never refund above $500" có thể bị vượt khi khách thuyết phục khéo hoặc khi context dài làm model "quên". Hook thì không bao giờ cho qua.
- **Đề thi hỏi thế nào:** Đáp án đúng có từ khóa **deterministic / guaranteed**. Đáp án sai có từ khóa **"instruct the model"**, **"remind"**, **"emphasize"**.

### Skills

#### S1.5.1
> Implementing PostToolUse hooks to normalize heterogeneous data formats (Unix timestamps, ISO 8601, numeric status codes) from different MCP tools before the agent processes them

- **Ý nghĩa:** Viết PostToolUse hook để **đồng nhất định dạng** giữa các MCP tool khác nhau: Unix timestamp và ISO 8601 về một chuẩn ngày giờ; numeric status code (`3`) về nhãn có nghĩa (`"shipped"`).
- **Vì sao:** Định dạng không đồng nhất khiến model so sánh sai (coi `1732924800` là số tiền?), hiểu sai trạng thái (`status: 3` là gì?), hoặc tốn token suy đoán. Chuẩn hóa ở một chỗ thì mọi tool hưởng lợi, và thêm tool mới chỉ cần thêm mapping.
- **Ví dụ (Scenario 1):** `lookup_order` (từ hệ thống OMS cũ) trả `{"status": 3, "ts": 1732924800}`, còn `get_customer` (CRM mới) trả `{"member_since": "2019-05-02T10:00:00Z"}`. Hook đổi thành `{"status": "shipped", "ts": "2024-11-30T00:00:00Z"}`.
- **Đề thi hỏi thế nào:** Đáp án đúng: "PostToolUse hook normalizes before the agent sees it". Đáp án sai: "viết bảng tra status code vào system prompt", "yêu cầu đội MCP server sửa format" (có thể đúng về lâu dài nhưng thường không phải phương án đề hỏi khi bạn không kiểm soát server), "để model tự hỏi lại khi không hiểu".

#### S1.5.2
> Implementing tool call interception hooks that block policy-violating actions (e.g., refunds exceeding $500) and redirect to alternative workflows (e.g., human escalation)

- **Ý nghĩa:** Có **hai phần** đều quan trọng:
  1. **Block:** chặn hành động vi phạm (refund > 500 USD).
  2. **Redirect:** chuyển sang luồng thay thế, ví dụ escalate cho người, thay vì chỉ trả lỗi rồi bỏ mặc.
- **Vì sao:** Chặn mà không chuyển hướng thì khách bị bỏ lửng, agent có thể thử lách (chia nhỏ thành hai lần 375 USD) hoặc báo lỗi khó hiểu. Chuyển hướng bảo đảm quy trình vẫn đi tiếp, chỉ là qua người có thẩm quyền.
- **Ví dụ (Exercise 1, bước 4):** "Implement a programmatic hook that intercepts tool calls to enforce a business rule (e.g., blocking operations above a threshold), redirecting to an escalation workflow." Hook trả cho model: "Refund $750 exceeds limit. Use escalate_to_human with a structured handoff." Model sau đó gọi `escalate_to_human` với payload như ở TS 1.4.
- **Đề thi hỏi thế nào:** Đáp án tốt nhất có **cả block lẫn redirect**. Đáp án sai: "chỉ log cảnh báo rồi vẫn cho chạy", "chặn và trả lỗi chung", "kiểm tra sau khi refund rồi hoàn tác" (lúc đó tiền đã đi).

#### S1.5.3
> Choosing hooks over prompt-based enforcement when business rules require guaranteed compliance

- **Ý nghĩa:** Đây là kỹ năng **ra quyết định**: thấy "business rule + guaranteed compliance" thì chọn hook.
- **Vì sao:** Đây là nguyên tắc tổng quát của Domain 1, có trong giải thích chính thức của Sample Q1: "programmatic enforcement provides deterministic guarantees that prompt-based approaches cannot".
- **Ví dụ:** Quy tắc "không bao giờ gửi số thẻ đầy đủ ra ngoài" thì dùng hook che dữ liệu ở PostToolUse hoặc chặn ở outgoing call. Quy tắc "giọng văn thân thiện" thì dùng prompt là đủ, vì không cần bảo đảm tuyệt đối.
- **Đề thi hỏi thế nào:** **Bẫy ngược** cần để ý: không phải mọi thứ đều cần hook. Hiệu chỉnh escalation (Sample Q3, Domain 5) được giải bằng **explicit criteria + few-shot trong prompt**, vì đó là bài toán phán đoán (judgment), không phải luật cứng. Quy tắc chọn: **luật cứng có hậu quả nghiêm trọng thì dùng hook; phán đoán theo ngữ cảnh thì dùng prompt và ví dụ**.

### Snippet minh họa (minh họa, không có trong Exam Guide; tên sự kiện và trường output thật phụ thuộc phiên bản Agent SDK)

```python
from datetime import datetime, timezone

STATUS_MAP = {1: "pending", 2: "processing", 3: "shipped", 4: "delivered", 9: "cancelled"}
REFUND_LIMIT = 500

# K1.5.2 / S1.5.2: chặn lời gọi đi ra (trong SDK: sự kiện PreToolUse, ngoài Exam Guide)
async def refund_limit_hook(input_data, tool_use_id, context):
    if input_data["tool_name"].endswith("process_refund"):
        amount = input_data["tool_input"].get("amount", 0)
        if amount > REFUND_LIMIT:
            return {"hookSpecificOutput": {
                "hookEventName": "PreToolUse",
                "permissionDecision": "deny",
                "permissionDecisionReason": (
                    f"Refund ${amount} exceeds ${REFUND_LIMIT} policy limit. "
                    "Do not split the refund. Call escalate_to_human with a structured handoff "
                    "(customer_id, root_cause, refund_amount, recommended_action)."),  # redirect
            }}
    return {}

# K1.5.1 / S1.5.1: chuẩn hóa kết quả trước khi model thấy (PostToolUse)
def normalize(obj):
    if isinstance(obj, dict):
        out = {}
        for k, v in obj.items():
            if k in ("ts", "created", "updated") and isinstance(v, (int, float)):
                v = datetime.fromtimestamp(v, tz=timezone.utc).isoformat()   # Unix -> ISO 8601
            elif k == "status" and isinstance(v, int):
                v = STATUS_MAP.get(v, f"unknown({v})")                      # code -> nhãn
            out[k] = normalize(v)
        return out
    if isinstance(obj, list):
        return [normalize(x) for x in obj]
    return obj

# Đăng ký (minh họa):
# hooks={"PreToolUse":  [HookMatcher(matcher="mcp__billing__process_refund", hooks=[refund_limit_hook])],
#        "PostToolUse": [HookMatcher(matcher="mcp__.*", hooks=[normalize_result_hook])]}
```

**Tóm tắt TS 1.5:** **PostToolUse** biến đổi hoặc chuẩn hóa **kết quả** tool trước khi model đọc (timestamp, status code). **Tool call interception** chặn **lời gọi** vi phạm chính sách (refund > 500 USD) và **chuyển hướng** sang escalation. Hook cho bảo đảm tất định; prompt chỉ cho tuân thủ xác suất. Luật nghiệp vụ bắt buộc thì dùng hook.

---

## TS 1.6: Design task decomposition strategies for complex workflows

### Knowledge

#### K1.6.1
> When to use fixed sequential pipelines (prompt chaining) versus dynamic adaptive decomposition based on intermediate findings

- **Ý nghĩa:**
  - **Fixed sequential pipeline (prompt chaining):** chuỗi bước **biết trước**, mỗi bước là một prompt tập trung, đầu ra bước trước làm đầu vào bước sau.
  - **Dynamic adaptive decomposition:** **không biết trước** các bước. Subtask được sinh ra dựa trên **những gì phát hiện được** ở bước trước.
- **Vì sao:** Mỗi pattern hợp với một loại bài toán. Bài toán có cấu trúc ổn định (review theo checklist, extraction nhiều khía cạnh) hợp với chaining vì dễ đoán, dễ kiểm thử và nhất quán. Bài toán mở (điều tra bug chưa rõ nguyên nhân, codebase lạ) cần dynamic, vì kế hoạch cố định sẽ lãng phí hoặc bỏ sót.
- **Ví dụ:** Review PR theo các khía cạnh security, performance, style dùng chaining. "Tìm vì sao checkout thỉnh thoảng timeout" dùng dynamic: xem log, thấy DB chậm, xem query, thấy thiếu index, rồi kiểm tra migration…
- **Đề thi hỏi thế nào:** Chọn đúng pattern theo **tính dự đoán được** của workflow. Đáp án sai thường ghép ngược: chaining cho điều tra mở, dynamic cho review có checklist rõ.

#### K1.6.2
> Prompt chaining patterns that break reviews into sequential steps (e.g., analyze each file individually, then run a cross-file integration pass)

- **Ý nghĩa:** Pattern chaining kinh điển cho review gồm hai pha:
  1. **Phân tích từng file riêng** (local issues).
  2. **Một pass tích hợp xuyên file** (cross-file data flow, interface mismatch).
- **Vì sao:** Mỗi pass tập trung nên phân tích sâu và đồng đều. Pass tích hợp bắt được lỗi mà từng file riêng lẻ không lộ ra (hàm A đổi signature, file B vẫn gọi theo kiểu cũ).
- **Ví dụ (Sample Q12, thuộc Domain 4, Scenario 5):** PR 14 file. Review một lượt cho kết quả không đồng đều. Giải pháp: per-file passes rồi một integration pass.
- **Đề thi hỏi thế nào:** Xem S1.6.2.

#### K1.6.3
> The value of adaptive investigation plans that generate subtasks based on what is discovered at each step

- **Ý nghĩa:** Kế hoạch điều tra **tiến hóa**: mỗi bước khám phá sinh ra subtask mới, và thứ tự ưu tiên thay đổi theo thông tin mới.
- **Vì sao:** Với bài toán mở, lúc bắt đầu không ai biết hết cấu trúc. Kế hoạch đầy đủ lập từ trước sẽ dựa trên giả định sai. Adaptive plan hội tụ nhanh hơn vào vùng quan trọng.
- **Ví dụ (Scenario 4):** Điều tra memory leak. Bước 1 profile thấy heap tăng ở module cache. Sinh subtask "đọc cache eviction policy". Thấy eviction bị tắt khi `DEBUG=1`, sinh subtask "kiểm tra config production".
- **Đề thi hỏi thế nào:** Đáp án đúng: "investigate iteratively, generating subtasks from findings". Đáp án sai: "lập kế hoạch chi tiết toàn bộ trước khi bắt đầu", "đọc toàn bộ codebase trước".

### Skills

#### S1.6.1
> Selecting task decomposition patterns appropriate to the workflow: prompt chaining for predictable multi-aspect reviews, dynamic decomposition for open-ended investigation tasks

- **Ý nghĩa:** Có một quy tắc chọn rõ ràng:
  - **Predictable multi-aspect reviews** thì dùng **prompt chaining**.
  - **Open-ended investigation** thì dùng **dynamic decomposition**.
- **Vì sao:** Pattern khớp bản chất bài toán thì vừa nhất quán vừa hiệu quả.
- **Ví dụ:**
  - Scenario 6 (extraction) hoặc Scenario 5 (CI review theo tiêu chí cố định) dùng chaining.
  - Scenario 4 "hiểu một legacy system chưa có tài liệu" dùng dynamic.
- **Đề thi hỏi thế nào:** Đọc kỹ tính từ trong đề: "predictable", "standard checklist", "every PR" gợi ý chaining. "Open-ended", "unknown", "unfamiliar", "legacy", "investigate" gợi ý dynamic.

#### S1.6.2
> Splitting large code reviews into per-file local analysis passes plus a separate cross-file integration pass to avoid attention dilution

- **Ý nghĩa:** Review lớn được tách thành N pass theo từng file và một pass tích hợp riêng. Mục đích được nêu rõ: **tránh attention dilution** (sự chú ý bị loãng).
- **Vì sao:** Khi nhồi nhiều file vào một lượt, model chú ý không đều: file này phân tích kỹ, file kia hời hợt, có thể bỏ sót bug hiển nhiên, thậm chí tự mâu thuẫn (Sample Q12: flag một pattern ở file này nhưng duyệt code y hệt ở file khác). **Context window lớn hơn không giải quyết được** chất lượng chú ý (giải thích chính thức của Q12).
- **Ví dụ (Sample Q12):** PR 14 file của stock tracking module. Đáp án A: phân tích từng file cho local issues, rồi chạy integration pass cho cross-file data flow.
- **Đề thi hỏi thế nào:** Các distractor chính thức của Q12:
  - "bắt dev tách PR thành 3–4 file" (đẩy gánh nặng sang dev, không cải thiện hệ thống);
  - "dùng model có context window lớn hơn" (hiểu sai vấn đề);
  - "chạy 3 lần, chỉ flag issue xuất hiện ≥2 lần" (triệt tiêu bug thật vốn chỉ bắt được không thường xuyên).

#### S1.6.3
> Decomposing open-ended tasks (e.g., "add comprehensive tests to a legacy codebase") by first mapping structure, identifying high-impact areas, then creating a prioritized plan that adapts as dependencies are discovered

- **Ý nghĩa:** Quy trình bốn bước cho task mở:
  1. **Map structure:** nắm cấu trúc, module, entry point.
  2. **Identify high-impact areas:** chọn vùng quan trọng hoặc rủi ro cao (logic thanh toán, code hay thay đổi, chưa có test).
  3. **Create a prioritized plan:** lập kế hoạch có thứ tự ưu tiên.
  4. **Adapt as dependencies are discovered:** điều chỉnh khi gặp phụ thuộc (ví dụ cần mock DB, cần refactor để test được).
- **Vì sao:** Viết test tràn lan từ file đầu đến file cuối sẽ tốn công ở vùng ít giá trị. Lập kế hoạch cứng ngay từ đầu thì vỡ khi gặp phụ thuộc ẩn. Quy trình này cân bằng giữa định hướng và thích ứng.
- **Ví dụ (Scenario 4):** Legacy Java app không có test. Map cấu trúc bằng Glob/Grep (có thể dùng Explore subagent, thuộc Domain 3 và 5). Thấy `billing/` có logic phức tạp và bug history nhiều nên ưu tiên. Khi viết test thì phát hiện `BillingService` khởi tạo DB connection trong constructor, nên thêm subtask "tạo seam / inject dependency" trước rồi mới test tiếp.
- **Đề thi hỏi thế nào:** Đáp án đúng có đủ map, prioritize và adapt. Đáp án sai: "viết test cho từng file theo thứ tự alphabet", "lập kế hoạch test đầy đủ cho mọi class trước khi đọc code", "yêu cầu 100% coverage ngay".

### Snippet minh họa (minh họa, không có trong Exam Guide)

```python
# S1.6.2: prompt chaining cho review PR lớn
def review_pr(files: dict[str, str], diff_summary: str) -> dict:
    local_findings = {}
    for path, content in files.items():                       # Pass 1..N: mỗi file một pass tập trung
        local_findings[path] = call_claude(
            system=REVIEW_CRITERIA,                           # tiêu chí rõ ràng (Domain 4)
            prompt=f"Review ONLY this file for local issues.\n<file path='{path}'>{content}</file>")
    integration = call_claude(                                # Pass N+1: cross-file
        system=INTEGRATION_CRITERIA,
        prompt=("Examine cross-file data flow, interface/signature mismatches, inconsistent handling.\n"
                f"<diff_summary>{diff_summary}</diff_summary>\n"
                f"<per_file_findings>{json.dumps(local_findings)}</per_file_findings>"))
    return {"local": local_findings, "integration": integration}
```

```text
# S1.6.3: dynamic decomposition, "add comprehensive tests to a legacy codebase"
Step 1 MAP:        Glob/Grep -> module list, entry points, existing test infra
Step 2 PRIORITIZE: rank by business criticality x change frequency x current coverage
Step 3 PLAN:       [billing/ (high), auth/ (high), reports/ (low) ...]
Step 4 ADAPT:      billing/ needs DB -> new subtask "introduce repository seam" -> re-rank plan
```

**Tóm tắt TS 1.6:** Workflow dự đoán được, nhiều khía cạnh thì dùng **prompt chaining** (ví dụ per-file pass rồi cross-file integration pass để tránh attention dilution). Task mở thì dùng **dynamic adaptive decomposition**: map structure, chọn vùng high-impact, lập kế hoạch ưu tiên, và điều chỉnh khi phát hiện phụ thuộc. Context window lớn hơn không giải quyết được attention dilution.

---

## TS 1.7: Manage session state, resumption, and forking

### Knowledge

#### K1.7.1
> Named session resumption using `--resume <session-name>` to continue a specific prior conversation

- **Ý nghĩa:** `--resume <session-name>` mở lại **đúng một session cụ thể đã đặt tên**, với toàn bộ context trước đó.
- **Vì sao:** Một cuộc điều tra dài có thể kéo dài nhiều ngày và xen kẽ nhiều việc khác. Đặt tên giúp quay lại **đúng** cuộc điều tra, không lẫn với session gần nhất. `--continue` chỉ tiếp tục session **gần nhất** và cách đặt tên session cụ thể (ví dụ lệnh `/rename`) là kiến thức chung về Claude Code, **ngoài Exam Guide**.
- **Ví dụ (Scenario 4):** Hôm qua điều tra `auth-timeout-investigation`. Hôm nay đã làm thêm vài việc khác. Chạy `claude --resume auth-timeout-investigation` để quay lại đúng cuộc điều tra đó.
- **Đề thi hỏi thế nào:** Đáp án đúng: `--resume <session-name>`. Đáp án sai: "dùng lệnh tiếp tục session gần nhất" (sẽ mở nhầm nếu đã có session khác chen vào), "copy-paste lại toàn bộ chat", "bắt đầu lại và để agent đọc lại mọi thứ".

#### K1.7.2
> `fork_session` for creating independent branches from a shared analysis baseline to explore divergent approaches

- **Ý nghĩa:** `fork_session` tạo một **nhánh độc lập** từ session hiện có. Nhánh mới có toàn bộ context của baseline, nhưng mọi thứ làm ở nhánh này **không ảnh hưởng** session gốc hay nhánh khác.
- **Vì sao:** Thử nhiều hướng mà không làm "bẩn" context của nhau và không phải phân tích lại baseline. Đây là cách hiện thực K1.3.4.
- **Ví dụ (Scenario 4):** Sau khi phân tích codebase, fork nhánh A "unit test với mock" và nhánh B "integration test với testcontainers", rồi so sánh.
- **Đề thi hỏi thế nào:** Đáp án đúng: `fork_session` từ baseline. Đáp án sai: "thử A rồi thử B trong cùng session" (context A gây nhiễu B), "hai session mới phân tích lại", "`--resume` hai lần" (resume là **tiếp tục** cùng một session, không tạo nhánh độc lập).

#### K1.7.3
> The importance of informing the agent about changes to previously analyzed files when resuming sessions after code modifications

- **Ý nghĩa:** Khi resume sau khi code đã bị sửa (bởi bạn hay đồng đội), phải **báo cho agent** những file nào đã thay đổi.
- **Vì sao:** Context cũ chứa tool result (nội dung file đã Read) phản ánh **phiên bản cũ**. Agent không tự biết file đã đổi, nên sẽ suy luận dựa trên code không còn tồn tại, dẫn đến đề xuất sửa sai chỗ hoặc khẳng định sai.
- **Ví dụ (Scenario 4):** Hôm qua agent đã đọc `payment.py`. Sáng nay bạn refactor hàm `charge()`. Khi resume, nói rõ: "`payment.py` đã thay đổi: `charge()` được tách thành `authorize()` và `capture()`. Hãy đọc lại file này trước khi tiếp tục."
- **Đề thi hỏi thế nào:** Đáp án đúng: "resume and explicitly tell the agent which files changed". Đáp án sai: "resume và tiếp tục bình thường" (agent dùng dữ liệu cũ), "luôn bắt đầu lại từ đầu" (lãng phí khi phần lớn context vẫn đúng).

#### K1.7.4
> Why starting a new session with a structured summary is more reliable than resuming with stale tool results

- **Ý nghĩa:** Khi **phần lớn** tool result trong session cũ đã **lỗi thời (stale)**, nên **mở session mới** và **đưa vào một bản tóm tắt có cấu trúc** (kết luận đã chắc chắn, giả thuyết đang mở, việc còn lại) thay vì resume.
- **Vì sao:** Resume với nhiều tool result cũ thì context đầy thông tin sai lệch, mà model khó phân biệt cái nào còn đúng. Dù đã nhắc, dữ liệu cũ vẫn nằm đó và có thể ảnh hưởng suy luận. Bản tóm tắt chỉ giữ **những gì còn giá trị**, gọn và đáng tin hơn. Ý này liên quan Domain 5 (context management).
- **Ví dụ (Scenario 4):** Sau một tuần, nhánh `main` đã được rebase lớn và nửa module đã đổi. Mở session mới với summary: "Đã xác định: lỗi do race condition giữa X và Y. Đã loại trừ: DB lock. Còn lại: kiểm tra retry logic trong `queue/worker.py` (đã đổi, cần đọc lại)."
- **Đề thi hỏi thế nào:** Câu hỏi thường nói "nhiều file đã thay đổi, tool result cũ không còn đúng". Đáp án đúng: **new session + structured summary**. Đáp án sai: "`--resume` rồi hy vọng agent tự phát hiện", "`/compact` session cũ" (vẫn mang thông tin cũ; chi tiết `/compact` thuộc Domain 3 và 5).

### Skills

#### S1.7.1
> Using `--resume` with session names to continue named investigation sessions across work sessions

- **Ý nghĩa:** Thực hành: đặt tên cho các cuộc điều tra, rồi dùng `--resume <tên>` để tiếp tục qua nhiều buổi làm việc.
- **Vì sao:** Tận dụng context đã tích lũy (những gì đã đọc, đã loại trừ) mà không phải làm lại.
- **Ví dụ:** `claude --resume flaky-test-ci` mỗi sáng để tiếp tục truy vết test chập chờn.
- **Đề thi hỏi thế nào:** Phân biệt "tiếp tục **đúng** cuộc điều tra có tên" (`--resume <name>`) với các phương án mơ hồ hơn.

#### S1.7.2
> Using `fork_session` to create parallel exploration branches (e.g., comparing two testing strategies or refactoring approaches from a shared codebase analysis)

- **Ý nghĩa:** Thực hành fork để **so sánh hai chiến lược** (testing hoặc refactoring) từ **cùng một phân tích codebase**.
- **Vì sao:** Phân tích chỉ làm một lần nên tiết kiệm. Các nhánh không làm nhiễu nhau. So sánh công bằng vì cùng điểm xuất phát.
- **Ví dụ (Scenario 4):** Từ session `legacy-analysis`, fork nhánh "refactor sang hexagonal" và nhánh "strangler fig". Mỗi nhánh tự lập kế hoạch chi tiết, rồi chọn phương án tốt hơn.
- **Đề thi hỏi thế nào:** Từ khóa "compare two approaches", "from the same analysis", "without redoing the analysis" gợi ý `fork_session`.

#### S1.7.3
> Choosing between session resumption (when prior context is mostly valid) and starting fresh with injected summaries (when prior tool results are stale)

- **Ý nghĩa:** Quy tắc chọn:
  - Context cũ **phần lớn còn đúng**: **resume** (kèm báo thay đổi nếu có, như S1.7.4).
  - Tool result cũ **đã stale**: **mở session mới kèm summary có cấu trúc**.
- **Vì sao:** Resume rẻ và giữ chi tiết, nhưng chỉ an toàn khi dữ liệu còn đúng. Session mới tốn công tóm tắt nhưng sạch và đáng tin.
- **Ví dụ:**
  - Nghỉ qua đêm, chỉ một file thay đổi: resume và báo file đó.
  - Sau sprint 2 tuần, refactor lớn: session mới kèm summary.
- **Đề thi hỏi thế nào:** Đề cho biết **mức độ thay đổi**, và bạn chọn theo mức đó. Đáp án sai là áp một chiến lược cho mọi trường hợp ("luôn resume", "luôn bắt đầu lại").

#### S1.7.4
> Informing a resumed session about specific file changes for targeted re-analysis rather than requiring full re-exploration

- **Ý nghĩa:** Khi resume, nói **cụ thể** file nào đổi để agent **phân tích lại có mục tiêu**, không bắt nó khám phá lại toàn bộ codebase.
- **Vì sao:** Phân tích lại có mục tiêu tốn ít thời gian và token, và vẫn giữ được phần context còn đúng.
- **Ví dụ:** "Kể từ lần trước: `api/routes.py` (thêm endpoint `/refunds`) và `models/order.py` (thêm field `refund_status`) đã thay đổi. Các file khác không đổi. Hãy đọc lại hai file này và cập nhật phân tích."
- **Đề thi hỏi thế nào:** Đáp án đúng: "inform about specific changed files for targeted re-analysis". Đáp án sai: "yêu cầu agent quét lại toàn bộ repo" (thừa), "không nói gì" (dùng dữ liệu cũ).

### Snippet minh họa (minh họa, không có trong Exam Guide; tên tham số SDK có thể khác theo phiên bản)

```bash
# S1.7.1: tiếp tục đúng cuộc điều tra đã đặt tên
claude --resume auth-timeout-investigation
# Câu đầu tiên sau khi resume (S1.7.4):
# "Since last session, only src/auth/session.py changed (token refresh moved to refresh_token()).
#  Re-read that file and update your analysis; other files are unchanged."
```

```python
# S1.7.2: fork từ baseline để so sánh hai hướng (Agent SDK, minh họa)
from claude_agent_sdk import query, ClaudeAgentOptions

baseline_id = "<session id của phiên đã phân tích codebase>"

branch_a = query(prompt="Design a unit-test strategy with mocks for billing/.",
                 options=ClaudeAgentOptions(resume=baseline_id, fork_session=True))
branch_b = query(prompt="Design an integration-test strategy with testcontainers for billing/.",
                 options=ClaudeAgentOptions(resume=baseline_id, fork_session=True))
# Hai nhánh độc lập, cùng context baseline, không ảnh hưởng nhau
```

```text
# K1.7.4 / S1.7.3: session MỚI + summary có cấu trúc (khi tool result cũ đã stale)
<investigation_summary>
  confirmed: Race condition between OrderWorker and RefundWorker on order.status
  ruled_out: DB deadlock (checked pg_locks), network timeouts
  stale_note: queue/worker.py and models/order.py were heavily refactored. Re-read before use
  next_steps: 1) inspect new retry logic in queue/worker.py  2) add locking test
</investigation_summary>
```

**Tóm tắt TS 1.7:** `--resume <name>` tiếp tục đúng session đã đặt tên. `fork_session` tạo nhánh độc lập từ baseline chung để so sánh các hướng. Context phần lớn còn đúng thì resume và báo **cụ thể** file nào đổi. Tool result đã stale thì **mở session mới kèm structured summary**.

---

## PHẦN 3. CÂU HỎI MẪU CHÍNH THỨC CỦA DOMAIN 1

### Sample Q1 (Scenario: Customer Support Resolution Agent), thuộc TS 1.4 / TS 1.5

**Bối cảnh scenario:** Agent hỗ trợ khách hàng trên Claude Agent SDK, với các MCP tool `get_customer`, `lookup_order`, `process_refund`, `escalate_to_human`. Mục tiêu 80%+ first-contact resolution.

**Câu hỏi (nguyên văn):**
> Production data shows that in 12% of cases, your agent skips get_customer entirely and calls lookup_order using only the customer's stated name, occasionally leading to misidentified accounts and incorrect refunds. What change would most effectively address this reliability issue?

**Dịch:** Dữ liệu production cho thấy trong 12% trường hợp, agent bỏ hẳn `get_customer` và gọi `lookup_order` chỉ dựa vào cái tên khách tự khai, đôi khi dẫn đến nhận diện nhầm tài khoản và hoàn tiền sai. Thay đổi nào giải quyết vấn đề độ tin cậy này hiệu quả nhất?

- **A.** Add a programmatic prerequisite that blocks lookup_order and process_refund calls until get_customer has returned a verified customer ID.
  *(Thêm một prerequisite bằng code, chặn `lookup_order` và `process_refund` cho đến khi `get_customer` trả về customer ID đã xác minh.)*
- **B.** Enhance the system prompt to state that customer verification via get_customer is mandatory before any order operations.
  *(Tăng cường system prompt, ghi rằng xác minh khách qua `get_customer` là bắt buộc trước mọi thao tác đơn hàng.)*
- **C.** Add few-shot examples showing the agent always calling get_customer first, even when customers volunteer order details.
  *(Thêm few-shot cho thấy agent luôn gọi `get_customer` trước, kể cả khi khách tự đưa thông tin đơn.)*
- **D.** Implement a routing classifier that analyzes each request and enables only the subset of tools appropriate for that request type.
  *(Xây một routing classifier phân tích từng request và chỉ bật tập tool phù hợp với loại request đó.)*

**Đáp án đúng: A**

**Giải thích chính thức (dịch đầy đủ):** Khi một trình tự tool cụ thể là bắt buộc cho logic nghiệp vụ quan trọng (như xác minh danh tính khách trước khi xử lý hoàn tiền), programmatic enforcement cho bảo đảm tất định mà các cách dựa trên prompt không thể có. Phương án B và C dựa vào việc LLM tuân thủ theo xác suất, điều này không đủ khi lỗi gây hậu quả tài chính. Phương án D giải quyết việc tool nào *có sẵn* chứ không phải *thứ tự* gọi tool, vốn mới là vấn đề thực sự.

**Phân tích từng phương án:**
- **A (đúng):** Prerequisite gate là tất định, nên tỷ lệ bỏ qua giảm từ 12% về 0. Gate chặn **cả** `lookup_order` (điểm khởi đầu của lỗi) **và** `process_refund` (điểm gây thiệt hại). Model vẫn tự do ở các phần còn lại (K1.4.1, K1.4.2, S1.4.1, S1.5.3).
- **B (sai):** Prompt có thể giảm 12% xuống thấp hơn nhưng **không bao giờ về 0**. Prompt hiện tại nhiều khả năng đã ngụ ý điều này rồi mà vẫn có 12% vi phạm. Với hậu quả tài chính, "non-zero failure rate" là không chấp nhận được (K1.4.2).
- **C (sai):** Few-shot cũng là hướng dẫn xác suất, tương tự B. Nó hấp dẫn vì nhắm đúng tình huống "khách tự đưa thông tin đơn", nhưng vẫn không bảo đảm. Ngoài ra còn tốn token.
- **D (sai):** Classifier quyết định **tool nào được bật**. Nhưng với request hoàn tiền thì cả `get_customer` lẫn `lookup_order` đều phù hợp và đều được bật, nên agent vẫn có thể gọi sai **thứ tự**. Phương án này giải quyết sai vấn đề (availability, không phải ordering) và thêm độ phức tạp.

**Nguyên tắc được kiểm tra:** Luật thứ tự có hậu quả tài chính cần programmatic enforcement, không dùng prompt hay few-shot.

---

### Sample Q7 (Scenario: Multi-Agent Research System), thuộc TS 1.2

**Bối cảnh scenario:** Coordinator giao việc cho các subagent web search, document analysis, synthesis và report generation để tạo báo cáo có trích dẫn.

**Câu hỏi (nguyên văn):**
> After running the system on the topic "impact of AI on creative industries," you observe that each subagent completes successfully: the web search agent finds relevant articles, the document analysis agent summarizes papers correctly, and the synthesis agent produces coherent output. However, the final reports cover only visual arts, completely missing music, writing, and film production. When you examine the coordinator's logs, you see it decomposed the topic into three subtasks: "AI in digital art creation," "AI in graphic design," and "AI in photography." What is the most likely root cause?

**Dịch:** Sau khi chạy hệ thống với chủ đề "tác động của AI tới các ngành sáng tạo", bạn thấy mọi subagent đều hoàn thành tốt: web search agent tìm được bài liên quan, document analysis agent tóm tắt paper chính xác, synthesis agent tạo đầu ra mạch lạc. Tuy nhiên báo cáo cuối chỉ nói về nghệ thuật thị giác (visual arts), bỏ sót hoàn toàn âm nhạc, viết lách và sản xuất phim. Khi xem log của coordinator, bạn thấy nó đã chia chủ đề thành ba subtask: "AI trong sáng tạo nghệ thuật số", "AI trong thiết kế đồ họa" và "AI trong nhiếp ảnh". Nguyên nhân gốc có khả năng nhất là gì?

- **A.** The synthesis agent lacks instructions for identifying coverage gaps in the findings it receives from other agents.
  *(Synthesis agent thiếu chỉ dẫn để phát hiện lỗ hổng coverage trong các finding nó nhận từ agent khác.)*
- **B.** The coordinator agent's task decomposition is too narrow, resulting in subagent assignments that don't cover all relevant domains of the topic.
  *(Việc phân rã task của coordinator quá hẹp, khiến các subagent được giao việc không bao phủ hết các mảng liên quan của chủ đề.)*
- **C.** The web search agent's queries are not comprehensive enough and need to be expanded to cover more creative industry sectors.
  *(Query của web search agent chưa đủ toàn diện, cần mở rộng để bao phủ thêm các ngành sáng tạo.)*
- **D.** The document analysis agent is filtering out sources related to non-visual creative industries due to overly restrictive relevance criteria.
  *(Document analysis agent đang lọc bỏ nguồn về các ngành sáng tạo phi thị giác do tiêu chí liên quan quá chặt.)*

**Đáp án đúng: B**

**Giải thích chính thức (dịch đầy đủ):** Log của coordinator cho thấy trực tiếp nguyên nhân gốc: nó đã chia "creative industries" thành các subtask chỉ thuộc visual arts (digital art, graphic design, photography), bỏ hoàn toàn music, writing và film. Các subagent đã thực hiện đúng nhiệm vụ được giao; vấn đề nằm ở **cái được giao**. Các phương án A, C, D đổ lỗi sai cho các agent phía sau, vốn đang làm đúng trong phạm vi được giao.

**Phân tích từng phương án:**
- **A (sai):** Synthesis chỉ thấy dữ liệu visual arts mà nó nhận được. Thêm khả năng phát hiện gap có thể *giúp phát hiện* vấn đề (giống tinh thần vòng refinement ở S1.2.3), nhưng **không phải root cause**. Hơn nữa synthesis không biết chủ đề gốc rộng tới đâu nếu coordinator không cho biết.
- **B (đúng):** Bằng chứng nằm ngay trong log: ba subtask đều là visual arts. Đây là ví dụ kinh điển của K1.2.4 (overly narrow decomposition).
- **C (sai):** Web search agent tìm đúng theo subtask được giao ("AI in photography"), không có lý do gì để nó tự tìm về music. Đề cũng nói nó "finds relevant articles".
- **D (sai):** Document analysis chỉ xử lý những tài liệu nhận được. Không có bằng chứng nào cho thấy nó lọc. Đề nói nó "summarizes papers correctly".

**Nguyên tắc được kiểm tra:** Khi mọi subagent đều thành công mà đầu ra vẫn thiếu phạm vi, lỗi nằm ở decomposition của coordinator. **Đọc kỹ bằng chứng (log) được cho trong đề** và đừng đổ lỗi cho agent phía sau.

---

### Câu mẫu liên quan (thuộc domain khác nhưng dùng nguyên tắc của Domain 1)

- **Sample Q9 (Multi-Agent Research, Domain 2), đáp án A:** Synthesis agent hay phải xác minh claim, mỗi lần đều đi vòng qua coordinator và web search, làm tăng 2–3 round trip và 40% latency. Trong đó 85% là fact-check đơn giản. Đáp án là **cho synthesis một tool `verify_fact` có phạm vi hẹp** cho các tra cứu đơn giản, còn xác minh phức tạp vẫn đi qua coordinator. Liên hệ Domain 1: giữ nguyên mô hình **hub-and-spoke** cho ca phức tạp (S1.2.4) và cấp **tool restrictions theo least privilege** trong AgentDefinition (K1.3.3). Các distractor: B (gom lô verification thì tạo phụ thuộc chặn), C (cấp toàn bộ web search tools là over-provisioning, vi phạm separation of concerns), D (cache phỏng đoán thì không dự đoán được nhu cầu).
- **Sample Q12 (CI, Domain 4), đáp án A:** PR 14 file, review một lượt không nhất quán. Đáp án là **per-file passes rồi integration pass**. Đây đúng là pattern của **TS 1.6** (K1.6.2, S1.6.2). Các distractor: tách PR (đẩy gánh nặng sang dev), model có context lớn hơn (không giải quyết attention), đồng thuận 2/3 lần chạy (triệt tiêu bug thật).
- **Sample Q8 (Domain 5), đáp án A**, có liên quan S1.2.4: subagent timeout thì trả **structured error context** (failure type, attempted query, partial results, alternative approaches) về coordinator.

---

## PHẦN 4. BÀI TẬP CHUẨN BỊ CÓ DOMAIN 1

### Exercise 1: Build a Multi-Tool Agent with Escalation Logic (Domains 1, 2, 5)

| Bước | Nội dung | Domain chính | Dạy gì cho Domain 1 | Cần kiểm chứng |
|---|---|---|---|---|
| 1 | Định nghĩa 3–4 MCP tool với description chi tiết, phân biệt rõ mục đích, input mong đợi và điều kiện biên; có ít nhất 2 tool giống nhau cần mô tả cẩn thận | 2 | Gián tiếp: model-driven tool selection (K1.1.3) chỉ chính xác khi description tốt | Với request mơ hồ ("check my order #12345"), agent có chọn đúng tool không |
| 2 | Cài agentic loop kiểm tra `stop_reason` để quyết định tiếp tục chạy tool hay trả câu trả lời cuối; xử lý cả `"tool_use"` lẫn `"end_turn"` | **1** | K1.1.1, K1.1.2, S1.1.1, S1.1.2, S1.1.3 | Loop không dừng sớm khi response có cả text và tool_use; tool_result được append đúng `tool_use_id`; không có điều kiện dừng dựa vào câu chữ |
| 3 | Thêm structured error responses (`errorCategory`: transient / validation / permission, `isRetryable`, mô tả dễ đọc); kiểm tra lỗi transient được retry, lỗi nghiệp vụ được giải thích | 2, 5 | S1.1.2: lỗi cũng là tool_result phải append để model suy luận | Lỗi transient thì agent retry; lỗi validation thì agent giải thích cho khách, không retry |
| 4 | Cài hook chặn tool call để ép một business rule (ví dụ chặn thao tác vượt ngưỡng), chuyển hướng sang escalation workflow | **1** | K1.5.2, K1.5.3, S1.5.2, S1.5.3, K1.4.3, S1.4.3 | Refund > 500 USD **luôn** bị chặn dù prompt nói gì; agent chuyển sang `escalate_to_human` với handoff có cấu trúc; agent không lách bằng cách chia nhỏ khoản tiền |
| 5 | Test tin nhắn nhiều vấn đề; kiểm tra agent tách vấn đề, xử lý từng cái và tổng hợp một phản hồi | **1**, 5 | S1.4.2 | Không bỏ sót vấn đề nào; xác minh khách một lần (shared context); trả lời trong một phản hồi thống nhất |

### Exercise 4: Design and Debug a Multi-Agent Research Pipeline (Domains 1, 2, 5)

| Bước | Nội dung | Domain chính | Dạy gì cho Domain 1 | Cần kiểm chứng |
|---|---|---|---|---|
| 1 | Coordinator giao việc cho ≥2 subagent (web search, document analysis); `allowedTools` của coordinator có `"Task"`; mỗi subagent nhận findings trực tiếp trong prompt (không tự thừa hưởng context) | **1** | K1.2.1, K1.2.2, K1.3.1, K1.3.2, K1.3.3, S1.3.1 | Bỏ `"Task"` ra thì coordinator không spawn được; subagent không biết ràng buộc nếu không được truyền |
| 2 | Chạy song song: coordinator phát nhiều Task call trong một response; đo latency so với chạy tuần tự | **1** | S1.3.3 | Latency song song xấp xỉ subagent chậm nhất, không phải tổng |
| 3 | Output có cấu trúc, tách content khỏi metadata: claim, evidence excerpt, source URL / document name, publication date; kiểm tra synthesis giữ attribution | 1, 5 | S1.3.2 | Mọi claim trong báo cáo cuối đều truy được nguồn |
| 4 | Lan truyền lỗi: mô phỏng subagent timeout; coordinator nhận structured error context (failure type, attempted query, partial results), tiếp tục với kết quả một phần và ghi chú vùng thiếu | 2, 5 (và 1) | S1.2.4 (xử lý lỗi tập trung ở coordinator), S1.2.3 (biết gap để re-delegate) | Workflow không sập; báo cáo ghi rõ phần nào chưa được bao phủ |
| 5 | Nguồn mâu thuẫn: synthesis giữ cả hai giá trị kèm attribution, phân biệt finding đã vững với finding còn tranh cãi | 5 | Gián tiếp: S1.3.2 (metadata giúp giữ cả hai nguồn) | Báo cáo không tự chọn một giá trị rồi bỏ giá trị kia |

**Từ "How to Prepare":** "Build an agent with the Claude Agent SDK, implementing a complete agentic loop with tool calling, error handling, and session management. Practice spawning subagents and passing context between them." Câu này bao trùm TS 1.1, 1.3 và 1.7.

---

## PHẦN 5. CÁC MỤC PHỤ LỤC THUỘC DOMAIN 1 (mục 17 của Exam Guide)

### 5.1. Technologies and Concepts liên quan Domain 1
| Mục phụ lục | Nội dung liên quan D1 | TS |
|---|---|---|
| **Claude Agent SDK** | agent definitions, agentic loops, stop_reason handling, hooks (PostToolUse, tool call interception), subagent spawning via Task tool, allowedTools | 1.1, 1.3, 1.5 |
| **Claude API** | tool_use with JSON schemas, stop_reason ("tool_use", "end_turn"), max_tokens, system prompts (tool_choice thuộc D2/D4) | 1.1 |
| **Claude Code** | `--resume`, fork_session, Explore subagent (Explore subagent chủ yếu thuộc D3/D5, liên quan ý tưởng context isolation của D1) | 1.7, 1.2 |
| **Prompt chaining** | sequential focused passes | 1.6 |
| **Session management** | resumption, fork_session, named sessions, session context isolation | 1.7, 1.2 |
| **Built-in tools** | Read, Write, Edit, Bash, Grep, Glob (dùng trong tool restrictions của AgentDefinition, Scenario 4) | 1.3, 1.6 |
| **MCP** (`isError` flag) | Tool result lỗi vẫn được trả vào loop (chi tiết ở D2) | 1.1 |

### 5.2. In-scope topics gán cho Domain 1
| Topic | Domain |
|---|---|
| Agentic loop implementation (stop_reason control flow, tool results, termination) | **1** |
| Multi-agent orchestration (coordinator-subagent, decomposition, parallel, iterative refinement) | **1** |
| Subagent context management (explicit passing, state persistence, crash-recovery manifests) | **1**, 5 |

(Error handling and propagation thuộc 2 và 5 nhưng giao với S1.2.4. Information provenance thuộc 5 nhưng giao với S1.3.2.)

### 5.3. Out-of-scope cần nhớ để loại phương án
Streaming API / SSE, rate limiting và quotas, tính giá, token counting, chi tiết triển khai prompt caching, deploy hoặc hosting MCP server, fine-tuning. Nếu một phương án trong câu Domain 1 xoay quanh các chủ đề này (ví dụ "chuyển sang streaming để agent dừng đúng lúc"), gần như chắc chắn đó không phải đáp án.

---

## PHẦN 6. BẢNG QUY TẮC QUYẾT ĐỊNH VÀ BẪY ĐỀ THI

### 6.1. Bảng đầy đủ
| Khi câu hỏi nói về… | Chọn | Phương án sai thường gặp | Nguồn |
|---|---|---|---|
| Thứ tự bắt buộc hoặc business rule có ảnh hưởng tài chính / compliance | **Programmatic enforcement**: hook, prerequisite gate (tất định) | Tăng cường system prompt, few-shot, viết "MANDATORY" (xác suất, failure rate khác 0); routing classifier (giải quyết availability, không phải ordering) | TS 1.4, 1.5, Sample Q1 |
| Điều kiện kết thúc loop | `stop_reason == "end_turn"` thì dừng; `"tool_use"` thì tiếp tục | Parse text "I'm done"; iteration cap làm cơ chế dừng *chính*; "assistant có trả text" là xong | TS 1.1 |
| Agent gọi lại cùng tool hoặc "quên" kết quả | **Append tool_result vào history** | Sửa description, thêm prompt "đừng gọi lại" | K1.1.2 |
| Báo cáo thiếu mảng trong khi mọi subagent "thành công" | **Decomposition của coordinator quá hẹp** | Đổ lỗi cho search, analysis, synthesis | K1.2.4, Sample Q7 |
| Subagent thiếu thông tin | **Truyền tường minh trong prompt** (findings đầy đủ, có cấu trúc kèm metadata) | Cho rằng subagent thừa hưởng history hoặc có shared memory | K1.2.2, K1.3.2, S1.3.1 |
| Báo cáo mất hoặc sai nguồn | **Structured format tách content và metadata** | Dặn synthesis "nhớ ghi nguồn" | S1.3.2 |
| Coordinator không spawn subagent | **`allowedTools` phải có `"Task"`** | Viết lại description, nhắc trong prompt | K1.3.1 |
| Latency của các subtask độc lập | **Nhiều Task call trong một response của coordinator** | Spawn qua nhiều turn | S1.3.3 |
| Kiểu prompt của coordinator | **Mục tiêu + tiêu chí chất lượng** | Thủ tục từng bước (giảm khả năng thích ứng) | S1.3.4 |
| Mọi query đều chạy full pipeline | **Coordinator chọn subagent động** theo độ phức tạp | Pipeline cố định đầy đủ | S1.2.1 |
| Các subagent trả kết quả trùng lặp | **Chia scope theo subtopic hoặc loại nguồn riêng** | Dedupe ở cuối, giảm số subagent | S1.2.2 |
| Bản synthesis đầu có gap | **Vòng refinement**: đánh giá gap, re-delegate query nhắm đúng chỗ thiếu, synthesis lại | Chạy lại nguyên pipeline, tăng max_tokens | S1.2.3 |
| Giao tiếp giữa các agent | **Qua coordinator** (observability, xử lý lỗi nhất quán) | Subagent nói chuyện trực tiếp | K1.2.1, S1.2.4 |
| Subagent cần nhiều quyền hơn | **Least privilege**: tool hẹp cho ca phổ biến, ca phức tạp vẫn qua coordinator | Cấp toàn bộ tools | K1.3.3, Sample Q9 |
| Định dạng không đồng nhất từ các tool (timestamp, status code) | **PostToolUse hook chuẩn hóa** trước khi model đọc | Prompt "đọc kỹ từng format" | S1.5.1 |
| Refund vượt ngưỡng | **Hook chặn tool call và chuyển sang escalation** | Luật trong prompt; chặn mà không chuyển hướng; kiểm tra sau khi đã chạy | S1.5.2 |
| Review nhiều khía cạnh, dự đoán được | **Prompt chaining** (các pass tuần tự cố định) | Dynamic decomposition | S1.6.1 |
| PR lớn, review không nhất quán | **Per-file pass + integration pass** | Context lớn hơn, tách PR, đồng thuận nhiều lần chạy | S1.6.2, Sample Q12 |
| Điều tra mở (lỗi chưa rõ đường đi, test cho legacy) | **Dynamic adaptive decomposition**: map structure, chọn vùng high-impact, điều chỉnh kế hoạch | Chuỗi cố định từ đầu, kế hoạch toàn diện trước khi khám phá | S1.6.3 |
| Yêu cầu nhiều vấn đề | **Tách, điều tra song song với context chung, một phản hồi thống nhất** | Chỉ xử lý vấn đề đầu, escalate cả cụm, trả lời rời rạc | S1.4.2 |
| Escalate cho người không thấy transcript | **Structured handoff summary** (customer ID, root cause, amount, recommended action) | Chuyển transcript thô, ghi chú mơ hồ | S1.4.3 |
| Tiếp tục cuộc điều tra hôm qua đã đặt tên | `--resume <session-name>` | `--continue` (chỉ session gần nhất, **ngoài Exam Guide**), đọc lại mọi thứ | K1.7.1 |
| So sánh hai hướng từ cùng một phân tích | `fork_session` | Hai session mới phân tích lại; thử tuần tự trong một session | K1.7.2 |
| Context resume phần lớn còn đúng, vài file đổi | **Resume và báo đúng file nào đổi** | Khám phá lại toàn bộ; resume im lặng | S1.7.3, S1.7.4 |
| Tool result cũ đã stale | **Session mới + structured summary** | Resume với kết quả cũ | K1.7.4 |

### 6.2. Quy tắc tổng quát khi chọn đáp án (meta rules)
1. **Tìm root cause trước, giải pháp sau.** Đề thường cho bằng chứng (log, tỷ lệ %, triệu chứng). Đáp án đúng xử lý *đúng nguyên nhân* đó (Sample Q1: ordering, không phải availability; Sample Q7: decomposition, không phải subagent).
2. **Tất định cho rủi ro cao, xác suất cho phán đoán.** Có tiền, compliance hay danh tính thì dùng code hoặc hook. Phán đoán theo ngữ cảnh (khi nào escalate, giọng văn) thì dùng prompt, tiêu chí và few-shot (Sample Q1 đối chiếu với Sample Q3).
3. **Đừng đổ lỗi cho agent phía sau khi đề nói chúng "làm đúng".** Cụm "each subagent completes successfully" là tín hiệu mạnh.
4. **Chọn giải pháp tương xứng, tránh over-engineering.** Giải thích của Sample Q2 và Q3 coi classifier hay hạ tầng ML là thừa khi cách đơn giản chưa được thử. Trong D1, coordinator tự chọn subagent tốt hơn thêm classifier riêng.
5. **Đừng đẩy gánh nặng sang người dùng hoặc developer** (distractor "tách PR" của Q12, "bắt khách mở ticket mới").
6. **Context lớn hơn hay model mạnh hơn không phải lời giải cho vấn đề kiến trúc** (Q12).
7. **Ưu tiên tín hiệu có cấu trúc thay cho tín hiệu ngôn ngữ tự nhiên** (`stop_reason` thay vì câu chữ; JSON có metadata thay vì đoạn văn).
8. **Least privilege và separation of concerns** khi cấu hình subagent (Q9).
9. **Context không bao giờ tự chảy**: subagent, người nhận escalation và session cũ đều cần thông tin được truyền tường minh.

---

## PHẦN 7. LIÊN KẾT VỚI CÁC DOMAIN KHÁC

| Domain 1 | Liên kết | Ghi chú |
|---|---|---|
| Hook vs prompt (TS 1.4, 1.5) | **Domain 5 TS 5.2** (escalation: khi nào escalate), **Domain 2 TS 2.2** (structured errors: `errorCategory`, `isRetryable`, `isError`) | D1 trả lời *cách* ép luật và handoff; D5 trả lời *khi nào* escalate; D2 lo định dạng lỗi trả về loop |
| Prompt chaining, per-file + integration pass (TS 1.6) | **Domain 4 TS 4.6** (multi-pass review) | Sample Q12 thuộc D4 nhưng dùng pattern TS 1.6 |
| Subagent context isolation (TS 1.2, 1.3) | **Domain 5 TS 5.4** (subagent delegation, scratchpad, manifest phục hồi sau crash), **TS 5.6** (provenance) | Truyền context có cấu trúc giúp giữ provenance |
| Tool restrictions trong AgentDefinition (TS 1.3) | **Domain 2 TS 2.3** (tool distribution, tool_choice), **TS 2.1** (tool descriptions) | Sample Q9: tool `verify_fact` hẹp |
| Error propagation trong hub-and-spoke (S1.2.4) | **Domain 5** (Sample Q8: structured error context) | |
| `--resume` / `fork_session` (TS 1.7) | **Domain 3** (danh sách Claude Code ở phụ lục: `--resume`, fork_session, `/compact`, `/memory`, Explore subagent) | `/compact` và quản lý context dài thuộc D3/D5 |
| Model-driven tool selection (K1.1.3) | **Domain 2 TS 2.1** (description là cơ chế chính để chọn tool, Sample Q2) | |

Với câu hỏi đi sâu vào các phần trên, hãy hỏi agent Domain 2, 3, 4 hoặc 5 tương ứng.

---

## PHẦN 8. CHECKLIST TỰ HỌC VÀ LUYỆN TẬP

### TS 1.1: Agentic loops
- [ ] Vẽ được vòng lặp 4 bước: gửi request, đọc `stop_reason`, chạy tool, append tool_result.
- [ ] Giải thích vì sao phải append cả assistant message lẫn tool_result (khớp `tool_use_id`).
- [ ] Phân biệt được model-driven với decision tree, và biết vì sao prerequisite gate không mâu thuẫn với model-driven.
- [ ] Kể được 3 anti-pattern về điều kiện dừng và lý do từng cái sai.
- [ ] Giải thích vì sao iteration cap làm *safety net* thì được, làm *cơ chế chính* thì sai.
- [ ] Giải thích vì sao "có text" không có nghĩa là xong (response có thể có cả text và tool_use).

### TS 1.2: Coordinator-subagent
- [ ] Mô tả hub-and-spoke và ba lợi ích của việc route qua coordinator (observability, error handling, information flow).
- [ ] Nói được bốn vai trò của coordinator.
- [ ] Nhận diện được câu kiểu Q7 ("subagent nào cũng thành công nhưng thiếu mảng" thì do decomposition hẹp).
- [ ] Biết cách chia scope chống trùng lặp (theo subtopic hoặc loại nguồn).
- [ ] Mô tả vòng iterative refinement (đánh giá gap, re-delegate có mục tiêu, synthesis lại).
- [ ] Biết khi nào coordinator chỉ gọi một phần pipeline.

### TS 1.3: Subagent invocation
- [ ] Nhớ: Task tool, `allowedTools` phải có `"Task"`.
- [ ] Nhớ: subagent không thừa hưởng context và không có bộ nhớ giữa các lần gọi.
- [ ] Nêu ba thành phần của AgentDefinition (description, system prompt, tool restrictions).
- [ ] Viết được payload JSON tách content và metadata (claim, evidence, URL, trang, ngày).
- [ ] Biết cách chạy song song (nhiều Task call trong một response).
- [ ] Viết được prompt theo kiểu goals + quality criteria thay vì thủ tục.

### TS 1.4: Enforcement và handoff
- [ ] Giải thích deterministic vs probabilistic và khái niệm "non-zero failure rate".
- [ ] Cài được prerequisite gate (chặn `lookup_order` và `process_refund` khi chưa có verified ID).
- [ ] Tách được yêu cầu nhiều vấn đề, điều tra song song với context chung, trả lời thống nhất.
- [ ] Viết được handoff JSON (customer ID, root cause, refund amount, recommended action) cho người không thấy transcript.
- [ ] Làm lại Sample Q1 và giải thích vì sao B, C, D sai.

### TS 1.5: Hooks
- [ ] Phân biệt PostToolUse (biến đổi kết quả) với tool call interception (chặn lời gọi).
- [ ] Cài được hook chuẩn hóa Unix timestamp, ISO 8601 và numeric status code.
- [ ] Cài được hook chặn refund > 500 USD **và** chuyển sang escalation.
- [ ] Biết khi nào **không** cần hook (phán đoán thì dùng prompt và few-shot, như Sample Q3).

### TS 1.6: Decomposition
- [ ] Chọn đúng: chaining cho review dự đoán được; dynamic cho điều tra mở.
- [ ] Giải thích attention dilution và vì sao context lớn hơn không giải quyết được.
- [ ] Mô tả 4 bước cho "add comprehensive tests to a legacy codebase".
- [ ] Làm lại Sample Q12 và giải thích các distractor.

### TS 1.7: Sessions
- [ ] Dùng `--resume <session-name>` cho cuộc điều tra đã đặt tên.
- [ ] Dùng `fork_session` để so sánh hai hướng từ một baseline.
- [ ] Biết quy tắc: context phần lớn còn đúng thì resume và báo file đổi; tool result stale thì session mới kèm summary.
- [ ] Viết được một structured summary cho session mới (confirmed / ruled out / stale / next steps).

### Luyện tập
1. **Làm Exercise 1 và Exercise 4** theo bảng ở Phần 4, kiểm chứng từng cột "Cần kiểm chứng". Thử cố ý phá: bỏ `"Task"` khỏi `allowedTools`, dừng loop khi thấy text, chỉ dùng prompt cho luật 500 USD, rồi quan sát lỗi.
2. **Ngân hàng câu hỏi luyện tập** (đây là practice bank, **không phải** Exam Guide): `/run/media/duytt26/New Volume/Stuff/CCDF-A/labs/claude_study/ccar-f/CCAR-F_Questions_and_Answers.txt`, gồm 175 câu, đáp án nằm trong `[ngoặc vuông]`. Grep theo từ khóa Domain 1: `stop_reason`, `coordinator`, `subagent`, `Task tool`, `allowedTools`, `PostToolUse`, `hook`, `--resume`, `fork_session`, `decomposition`, `escalat`, `handoff`. Riêng nhóm `stop_reason | fork_session | --resume | coordinator | PostToolUse | Task tool` đã có khoảng 47 lần xuất hiện.
3. **Tự kiểm tra bằng bảng ở Phần 6:** che cột "Chọn", đọc cột "Khi câu hỏi nói về…" và tự trả lời.
4. **Quiz mode:** có thể yêu cầu agent Domain 1 soạn bộ MCQ mới theo từng TS (scenario production, 4 phương án, distractor lấy từ bảng bẫy ở trên, đáp án và giải thích kèm trích dẫn TS ở cuối).

---
*Tài liệu gốc: `/run/media/duytt26/New Volume/Stuff/CCDF-A/labs/claude_study/ccar-f/Claude_Certified_Architect_-_Foundations_Exam_Guide.pdf` (Domain 1: trang 5–9; Sample Questions: trang 28–35); phụ lục: `/run/media/duytt26/New Volume/Stuff/CCDF-A/.claude/skills/ccar-f-guide/references/exam-overview.md` (mục 17).*
