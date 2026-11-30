# DOMAIN 5: CONTEXT MANAGEMENT & RELIABILITY

*Tài liệu học đầy đủ cho Domain 5, bài thi Claude Certified Architect – Foundations (CCAR-F). Nguồn chính là Exam Guide v1.1: Domain 5 ở trang 20–23, Section 8 Preparation Exercises ở trang 25–27, Section 9 Sample Questions ở trang 28–33, và Appendix (section 17 của `exam-overview.md`). Những gì không có trong Exam Guide được ghi rõ là **(ngoài Exam Guide)**. Các câu lấy từ ngân hàng luyện tập `labs/claude_study/ccar-f/CCAR-F_Questions_and_Answers.txt` được ghi là **(practice bank Qn)**.*

---

## PHẦN 1. TỔNG QUAN DOMAIN

### 1.1 Trọng số và vị trí
- **Domain 5 – Context Management & Reliability: 15%** số câu tính điểm. Đây là domain nhỏ nhất về trọng số (D1 27%, D2 18%, D3 20%, D4 20%, D5 15%).
- Đề vẫn lấy câu Domain 5 từ **nhiều scenario hơn bất kỳ domain nào khác** (4 scenario primary). Vì vậy kiến thức D5 thường bị **lồng vào câu hỏi của domain khác**: một câu về coordinator (D1) có thể có đáp án là "structured error context" (D5), một câu về extraction schema (D4) có thể có đáp án là "field-level confidence calibrated" (D5).
- Bài thi chọn ngẫu nhiên **4 trong 6 scenario**. D5 là primary ở 4 scenario nên gần như chắc chắn gặp.
- Bài thi dùng scaled score 100–1000, điểm đỗ 720. Pass/fail tính theo tổng điểm. Phần trăm từng domain chỉ để tham khảo.

### 1.2 Các scenario mà D5 xuất hiện (và bối cảnh)

| # | Scenario | Bối cảnh (theo Exam Guide) | D5 xuất hiện thế nào |
|---|---|---|---|
| **1** | **Customer Support Resolution Agent** | Agent xây bằng Agent SDK, xử lý returns, billing disputes, account issues. Có MCP tools `get_customer`, `lookup_order`, `process_refund`, `escalate_to_human`. Mục tiêu **80%+ first-contact resolution (FCR)** nhưng phải **biết khi nào cần escalate**. | TS 5.1 (case facts, trimming 40+ fields của `lookup_order`, multi-issue session), TS 5.2 (escalation triggers, khách đòi gặp người, policy gap, multiple customer matches). Sample Q3. |
| **2** | **Code Generation with Claude Code** | Dùng Claude Code để sinh code, refactor, debug, viết docs. Có custom slash commands, CLAUDE.md, plan mode vs direct execution. | TS 5.4: context degradation trong session dài, scratchpad file, subagent delegation, `/compact`, crash recovery manifest. |
| **3** | **Multi-Agent Research System** | Coordinator giao việc cho các subagent web search, document analysis, synthesis, report generation. Kết quả là báo cáo có citation. | TS 5.1 (metadata, structured output cho downstream, lost in the middle khi aggregate), TS 5.3 (error propagation, timeout, coverage annotations), TS 5.6 (claim-source mapping, conflicting statistics, temporal data, render theo content type). Sample Q8. |
| **6** | **Structured Data Extraction** | Trích xuất từ tài liệu phi cấu trúc, validate bằng JSON schema, yêu cầu độ chính xác cao, xử lý edge case, tích hợp downstream. | TS 5.5: aggregate accuracy che giấu segment yếu, stratified random sampling, field-level confidence calibrated bằng labeled validation set, route sang human review. TS 5.6 (nguồn mâu thuẫn, ngày hiệu lực). |

Ghi chú: Scenario 4 (Developer Productivity with Claude, khám phá codebase lạ bằng Read/Grep/Glob) không liệt kê D5 là primary, nhưng chủ đề TS 5.4 (codebase exploration) khớp tự nhiên với nó. Practice bank có nhiều câu D5 đặt trong bối cảnh này (Q5, Q7, Q9, Q62). Đây là suy luận, ngoài Exam Guide.

### 1.3 Sáu task statement
| TS | Tên | Câu hỏi cốt lõi |
|---|---|---|
| 5.1 | Manage conversation context to preserve critical information across long interactions | Làm sao để số liệu, ngày tháng, mã đơn không bị mất hay mờ đi trong hội thoại dài? |
| 5.2 | Design effective escalation and ambiguity resolution patterns | Khi nào chuyển cho người, khi nào tự giải quyết, khi nào hỏi lại? |
| 5.3 | Implement error propagation strategies across multi-agent systems | Lỗi của subagent phải được truyền lên coordinator thế nào để coordinator recover được? |
| 5.4 | Manage context effectively in large codebase exploration | Làm sao để session khám phá codebase dài không bị suy giảm chất lượng? |
| 5.5 | Design human review workflows and confidence calibration | Khi nào được tin kết quả tự động, khi nào cần người duyệt, và đo lường bằng cách nào? |
| 5.6 | Preserve information provenance and handle uncertainty in multi-source synthesis | Làm sao giữ được "claim này đến từ nguồn nào", và xử lý mâu thuẫn, bất định ra sao? |

### 1.4 Ý tưởng xuyên suốt
Cả domain xoay quanh một nguyên tắc: **thông tin quan trọng phải được làm cho tường minh và có cấu trúc, thay vì phó mặc cho trí nhớ, sự tự đánh giá, hay văn bản tự do của model.** Cụ thể:
- **Đừng để mất** (5.1, 5.4): sự kiện quan trọng nằm trong case facts block, scratchpad, manifest, chứ không chỉ nằm trong lịch sử bị tóm tắt hay context đang đầy dần.
- **Đừng giấu** (5.3, 5.6): lỗi, khoảng trống coverage, mâu thuẫn giữa các nguồn đều phải hiện ra rõ ràng, có cấu trúc và có nguồn.
- **Đừng tin vào tín hiệu giả** (5.2, 5.5): sentiment và self-reported confidence không phải là thước đo độ phức tạp. Aggregate accuracy không chứng minh từng segment đều tốt. Confidence chỉ dùng được sau khi đã calibrate bằng labeled data.
- **Biết giới hạn của mình** (5.2, 5.5): escalate khi khách yêu cầu, khi policy có gap, khi không tiến triển được. Route sang người khi confidence thấp hoặc nguồn mâu thuẫn.

Phản xạ cần có khi làm bài: đáp án đúng thường là phương án **có cấu trúc, minh bạch, đánh vào root cause và tương xứng với vấn đề**. Đáp án sai thường là **"tăng tài nguyên"** (context window lớn hơn, model lớn hơn), **"thêm hạ tầng quá sớm"** (classifier, vector DB), **"che giấu"** (empty-as-success, chọn đại một giá trị) hoặc **"tin tín hiệu không đáng tin"** (sentiment, self-confidence).

---

## PHẦN 2. CHI TIẾT TỪNG TASK STATEMENT

---

### TASK STATEMENT 5.1: Manage conversation context to preserve critical information across long interactions

#### Knowledge

**K5.1.1**
> Progressive summarization risks: condensing numerical values, percentages, dates, and customer-stated expectations into vague summaries

- **Ý nghĩa:** Progressive summarization là kỹ thuật tóm tắt dần phần lịch sử cũ của hội thoại để tiết kiệm context. Rủi ro là con số ($847.50), phần trăm (15% restocking fee), ngày tháng (giao ngày 3/11, hạn đổi trả 30 ngày) và **kỳ vọng khách đã nói ra** ("tôi cần tiền về trước thứ Sáu", "tôi muốn đổi chứ không muốn hoàn tiền") bị nén thành câu mơ hồ kiểu "khách có vấn đề hoàn tiền với một đơn hàng gần đây".
- **Vì sao:** Summarization giữ lại "ý chính" và coi giá trị chính xác là chi tiết phụ. Sau mỗi vòng tóm tắt (tóm tắt của tóm tắt), thông tin mất thêm. Không có cơ chế bảo vệ thì agent sẽ hoàn sai số tiền, hứa sai mốc thời gian, hoặc bắt khách nhắc lại. Hệ quả là FCR giảm và có rủi ro tài chính.
- **Ví dụ:** Scenario 1. Ở turn 5 khách nói "Đơn #A-1029, tôi bị tính phí 2 lần, mỗi lần $129.99, ngày 12/10". Đến turn 30 sau hai lần tóm tắt, summary chỉ còn "khách bị tính phí trùng". Khi gọi `process_refund`, agent không còn số tiền chính xác và phải đoán hoặc gọi lại tool.
- **Đề thi hỏi thế nào:** Kịch bản thường là "sau hội thoại dài, agent nhầm số tiền, ngày hoặc mã đơn". Đáp án đúng là **trích các transactional facts vào một "case facts" block bền vững, nằm ngoài phần lịch sử được tóm tắt** (S5.1.1). Các phương án sai hay gặp: "viết prompt tóm tắt tốt hơn để giữ chi tiết" (vẫn phụ thuộc vào quá trình nén vốn không đáng tin), "tăng context window hoặc dùng model lớn hơn", "lưu vào vector DB". Embeddings và vector DB nằm trong danh sách out-of-scope của Appendix nên gần như luôn là distractor.
  - *Lưu ý (practice bank Q76, Q79):* đề **không cấm** summarization. Đáp án đúng của Q79 là "hybrid: summarize older messages while keeping recent messages verbatim". Đáp án đúng của Q76 là progressive summarization **có trích xuất tường minh** key conclusions, decisions, recurring themes, đồng thời giữ nguyên văn các exchange gần nhất. Cái sai là **để fact quan trọng chỉ tồn tại bên trong bản tóm tắt mơ hồ**. Practice bank Q156 có ý tương tự: tách "story bible" (thông tin bền vững) ra đầu context, chỉ trim hoặc tóm tắt phần brainstorming.

**K5.1.2**
> The "lost in the middle" effect: models reliably process information at the beginning and end of long inputs but may omit findings from middle sections

- **Ý nghĩa:** Với input dài, model xử lý đáng tin cậy phần **đầu** và phần **cuối**, còn thông tin nằm **giữa** dễ bị bỏ sót.
- **Vì sao:** Đây là position effect. Khi coordinator ghép kết quả của 6 subagent thành một khối dài, phát hiện của subagent thứ 3 và thứ 4 có thể biến mất khỏi báo cáo cuối dù dữ liệu vẫn nằm trong context. Đây là lỗi "có nhưng không dùng", khác với lỗi thiếu dữ liệu.
- **Ví dụ:** Scenario 3. Synthesis agent nhận 8 bản tóm tắt tài liệu nối liền nhau. Báo cáo cuối trích tài liệu 1, 2 và 8 rất kỹ nhưng bỏ qua phát hiện quan trọng ở tài liệu 5.
- **Đề thi hỏi thế nào:** Đáp án đúng là **đặt key findings summary ở đầu input và tổ chức chi tiết bằng section header tường minh** (S5.1.4). Các phương án sai: "nhắc model đọc kỹ toàn bộ", "lặp lại instruction", "dùng model có context lớn hơn" (input dài hơn thì vùng giữa còn dài hơn), "cắt bớt phần giữa" (mất dữ liệu).

**K5.1.3**
> How tool results accumulate in context and consume tokens disproportionately to their relevance (e.g., 40+ fields per order lookup when only 5 are relevant)

- **Ý nghĩa:** Mỗi tool result được đưa nguyên vào context và ở lại đó. Một lần `lookup_order` trả về hơn 40 field (shipping, payment, status history...) trong khi để xử lý đổi trả chỉ cần khoảng 5 field. Sau nhiều lần lookup, tool output chiếm phần lớn context.
- **Vì sao:** Token dành cho dữ liệu không liên quan (1) làm đầy context nhanh hơn và đẩy hội thoại đến chỗ phải tóm tắt hoặc cắt sớm hơn, (2) làm loãng sự chú ý, khiến các field quan trọng bị chìm (gắn với lost in the middle), (3) tốn chi phí.
- **Ví dụ:** Scenario 1, giống practice bank Q48. Agent đã gọi `lookup_order` nhiều lần, mỗi response hơn 40 field, tool output chiếm phần lớn context, và khách muốn bàn thêm 2 đơn nữa.
- **Đề thi hỏi thế nào:** Đáp án đúng của Q48 là **"Extract only return-relevant fields (items, purchase date, return window, status) from each existing order response, removing verbose details"**. Các phương án sai: chuyển vào vector DB, cứ tiếp tục lookup mà không xử lý, hoặc thay structured response bằng **prose summary** (mất cấu trúc, dễ làm mờ số liệu, quay lại rủi ro K5.1.1).

**K5.1.4**
> The importance of passing complete conversation history in subsequent API requests to maintain conversational coherence

- **Ý nghĩa:** Claude API là stateless: model chỉ "nhớ" những gì có trong `messages` array của request hiện tại. Muốn hội thoại mạch lạc thì mỗi request tiếp theo phải gửi lại lịch sử hội thoại đầy đủ (user turns, assistant turns, tool_use và tool_result).
- **Vì sao:** Thiếu lịch sử thì model hỏi lại điều khách đã nói, mâu thuẫn với câu trả lời trước, hoặc mất ngữ cảnh tool_use/tool_result (một tool_result thiếu tool_use tương ứng cũng gây lỗi). Bullet này là nền tảng: các kỹ thuật trim, summarize hay case facts đều là cách **quản lý** lịch sử, không phải lý do để **bỏ** lịch sử.
- **Ví dụ:** Practice bank Q77. Ứng dụng playlist: người dùng nói "tôi thích jazz", hai lượt sau Claude lại hỏi "bạn thích thể loại nào?". Đáp án đúng là "Your application isn't including prior messages in the messages array".
- **Đề thi hỏi thế nào:** Đáp án đúng là thiếu prior messages trong request. Các distractor: "cần vector DB để có memory", "cần session_id" (API không có tham số này), "vượt context window" (sai khi hội thoại còn ngắn).

#### Skills

**S5.1.1**
> Extracting transactional facts (amounts, dates, order numbers, statuses) into a persistent "case facts" block included in each prompt, outside summarized history

- **Ý nghĩa:** Tách các transactional facts (số tiền, ngày, mã đơn, trạng thái, kỳ vọng của khách) ra một block có cấu trúc, ví dụ `<case_facts>`. Block này được **đưa vào mọi prompt** và **không bao giờ bị tóm tắt**. Phần lịch sử hội thoại vẫn có thể được tóm tắt hoặc trim tùy ý.
- **Vì sao:** Cách này giải quyết trực tiếp K5.1.1. Fact chính xác không đi qua quá trình nén nên không bị mờ. Block được cập nhật mỗi khi có fact mới từ tool hoặc từ khách, nên luôn là "nguồn sự thật" cho các hành động như `process_refund`.
- **Ví dụ:** Scenario 1. Sau `get_customer` và `lookup_order`, ứng dụng ghi `customer_id=C-88213, order=A-1029, charged_twice=$129.99 x2, charge_date=2026-10-12, customer_expectation="refund before Friday"` vào case facts. Đến turn 40, phần lịch sử cũ đã bị tóm tắt nhưng case facts vẫn nguyên vẹn.
- **Đề thi hỏi thế nào:** Đây là đáp án chuẩn cho câu "agent quên hoặc nhầm số liệu sau hội thoại dài". Bẫy hay gặp: "thêm instruction 'hãy nhớ chính xác các con số'", "giảm tần suất tóm tắt", "dùng model lớn hơn". Cụm từ khóa cần nhận ra: **persistent**, **each prompt**, **outside summarized history**.

**S5.1.2**
> Extracting and persisting structured issue data (order IDs, amounts, statuses) into a separate context layer for multi-issue sessions

- **Ý nghĩa:** Khi một phiên có nhiều vấn đề (đổi trả đơn A, tranh chấp billing đơn B, cập nhật địa chỉ), mỗi issue được lưu thành một bản ghi có cấu trúc riêng (issue_id, order_id, amount, status, next_action) trong một **context layer riêng**, không trộn vào một bản tóm tắt chung.
- **Vì sao:** Một running summary duy nhất sẽ trộn fact giữa các issue (số tiền đơn A gán nhầm sang đơn B) và làm mất trạng thái của từng issue (cái nào xong, cái nào đang chờ). Layer riêng cho từng issue giúp agent xử lý từng concern rồi tổng hợp thành câu trả lời thống nhất, đúng như Exercise 1 yêu cầu ("multi-concern messages").
- **Ví dụ:** Khách viết: "Đơn #A-1029 bị tính phí 2 lần, còn đơn #B-2210 thì giao thiếu một món, và tôi muốn đổi email." Ứng dụng tạo 3 issue record. Khi refund đơn A xong thì đánh dấu `resolved`, issue B ở trạng thái `awaiting_photo`.
- **Đề thi hỏi thế nào:** Đáp án đúng là **structured, per-issue layer**. Phương án sai là "một bản tóm tắt chạy duy nhất cho cả phiên" hoặc "xử lý tuần tự và quên issue trước".

**S5.1.3**
> Trimming verbose tool outputs to only relevant fields before they accumulate in context (e.g., keeping only return-relevant fields from order lookups)

- **Ý nghĩa:** Lọc tool output **trước khi** nó đi vào context, chỉ giữ các field liên quan đến tác vụ. Việc lọc có thể làm ở tầng ứng dụng, ví dụ PostToolUse hook hoặc wrapper quanh tool, hoặc ngay trong thiết kế tool.
- **Vì sao:** Giải quyết K5.1.3. Từ khóa là **"before they accumulate"**: dọn sau khi context đã phình thì đắt và rủi ro hơn nhiều. Trim giữ dạng **structured** (vẫn là field-value) nên không gặp rủi ro "prose summary làm mờ số".
- **Ví dụ:** `lookup_order` trả về 43 field. Wrapper chỉ giữ `order_id, items, purchase_date, return_window_ends, status, total`.
- **Đề thi hỏi thế nào:** Practice bank Q48 như đã nêu. Bẫy: "giữ toàn bộ payload phòng khi cần" và "thay bằng tóm tắt ngôn ngữ tự nhiên". Liên kết: Domain 1 có PostToolUse hook dùng để normalize hoặc trim tool result (xem domain-1 agent).

**S5.1.4**
> Placing key findings summaries at the beginning of aggregated inputs and organizing detailed results with explicit section headers to mitigate position effects

- **Ý nghĩa:** Khi gộp nhiều kết quả thành một input dài, đặt một **bản tóm tắt key findings ở đầu**, sau đó trình bày chi tiết theo **section header tường minh** (ví dụ `## Source 3: ...`, `## Topic: Pricing`).
- **Vì sao:** Giải quyết K5.1.2. Phần đầu được xử lý đáng tin cậy nên mọi phát hiện quan trọng (kể cả của nguồn nằm giữa) đều có mặt ở đó. Header giúp model định vị và tham chiếu các phần ở giữa thay vì "lướt qua".
- **Ví dụ:** Scenario 3. Coordinator gửi cho synthesis agent: đầu tiên là `<key_findings>` gồm 10 bullet, mỗi bullet ghi nguồn, rồi đến `## Findings from web search`, `## Findings from document analysis (doc 1..8)`.
- **Đề thi hỏi thế nào:** Đúng là **summary ở đầu cộng với header**. Sai là "nhấn mạnh 'đọc toàn bộ cẩn thận'", "đảo thứ tự ngẫu nhiên", "tăng max_tokens".

**S5.1.5**
> Requiring subagents to include metadata (dates, source locations, methodological context) in structured outputs to support accurate downstream synthesis

- **Ý nghĩa:** Subagent phải trả về **metadata** cùng nội dung: ngày (publication hoặc collection date), vị trí nguồn (URL, tên tài liệu, số trang), bối cảnh phương pháp (khảo sát n=500, dữ liệu Mỹ, giai đoạn 2022–2024).
- **Vì sao:** Synthesis agent không đọc lại nguồn gốc mà chỉ thấy output của subagent. Thiếu metadata thì nó không thể trích dẫn, không phân biệt được hai con số khác nhau là do khác năm hay do khác phương pháp, và dễ coi khác biệt thời gian là mâu thuẫn (gắn với TS 5.6).
- **Ví dụ:** Subagent document analysis trả về `{"claim": "...", "source": "Gartner report p.14", "date": "2025-03", "method": "survey of 1,200 CIOs"}`, không chỉ một đoạn văn tóm tắt.
- **Đề thi hỏi thế nào:** Practice bank Q45: đáp án đúng là "Have each agent output structured data separating content summaries from source metadata (URLs, document names, page numbers)". Bẫy: "synthesis agent tự tra lại nguồn", "thêm instruction 'hãy trích dẫn'" nhưng không có dữ liệu để trích.

**S5.1.6**
> Modifying upstream agents to return structured data (key facts, citations, relevance scores) instead of verbose content and reasoning chains when downstream agents have limited context budgets

- **Ý nghĩa:** Khi agent downstream (synthesis, report) có context budget hạn chế, sửa **agent upstream** để trả về dữ liệu có cấu trúc gọn (key facts, citations, relevance scores) thay vì toàn văn, transcript hay chuỗi suy luận dài.
- **Vì sao:** Truyền nguyên reasoning chain của 5 subagent sẽ làm đầy context của synthesis, gây lost in the middle và tốn chi phí. Relevance score giúp downstream ưu tiên hoặc lọc. Sửa ở nguồn (upstream) đúng root cause hơn là bắt downstream tự lọc khối dữ liệu đã quá lớn.
- **Ví dụ:** Web search subagent trước đây trả về khoảng 6.000 token gồm suy luận và trích đoạn dài. Sau khi sửa, nó trả về danh sách 12 fact, mỗi fact có `citation`, `excerpt` (≤ 2 câu) và `relevance: 0.0–1.0`.
- **Đề thi hỏi thế nào:** Đúng là **upstream trả structured data**. Sai là "truyền full transcript cho chắc", "để downstream tự tóm tắt", "tăng context window của downstream".

#### Minh họa TS 5.1 (minh họa, không có trong Exam Guide)

```python
# 1) Trim tool output trước khi đưa vào context (S5.1.3)
RETURN_FIELDS = ["order_id", "items", "purchase_date", "return_window_ends", "status", "total"]

def trim_order(raw: dict) -> dict:
    return {k: raw[k] for k in RETURN_FIELDS if k in raw}

# 2) Case facts block + per-issue layer (S5.1.1, S5.1.2), đưa vào MỌI request,
#    nằm ngoài phần history có thể bị tóm tắt
def build_system_prompt(base_rules: str, case_facts: dict, issues: list[dict]) -> str:
    facts = "\n".join(f"- {k}: {v}" for k, v in case_facts.items())
    issue_lines = "\n".join(
        f"- [{i['issue_id']}] order={i['order_id']} amount={i['amount']} "
        f"status={i['status']} next={i['next_action']}" for i in issues)
    return f"""{base_rules}

<case_facts>  (authoritative; never summarize; update when new facts arrive)
{facts}
</case_facts>

<open_issues>
{issue_lines}
</open_issues>"""

case_facts = {
    "customer_id": "C-88213 (verified via get_customer)",
    "customer_expectation": "refund before Friday 2026-12-04",
}
issues = [
    {"issue_id": "I1", "order_id": "A-1029", "amount": "$129.99 charged twice (2026-10-12)",
     "status": "refund_pending", "next_action": "process_refund $129.99"},
    {"issue_id": "I2", "order_id": "B-2210", "amount": "$34.50 missing item",
     "status": "awaiting_photo", "next_action": "request photo"},
]
# messages = [summary_of_old_turns] + recent_turns_verbatim   (K5.1.4: vẫn gửi history mỗi request)
```

```text
# 3) Aggregated input chống lost in the middle (S5.1.4)
<key_findings>
1. [S3] Market grew 14% in 2025 (IDC, 2026-02)
2. [S5] Regulation X takes effect 2027-01 (EU OJ)
...
</key_findings>
## Source 1: ...
## Source 2: ...
## Source 3: IDC Worldwide Report (2026-02)
...
```

**Tóm tắt TS 5.1:** Lịch sử hội thoại luôn được gửi đầy đủ, nhưng phải được quản lý. Fact giao dịch nằm trong case facts block hoặc per-issue layer bền vững, nằm ngoài phần tóm tắt. Tool output được trim ngay từ đầu. Input dài cần key findings ở đầu kèm section header. Upstream trả về structured data có metadata để downstream không bị ngợp.

---

### TASK STATEMENT 5.2: Design effective escalation and ambiguity resolution patterns

#### Knowledge

**K5.2.1**
> Appropriate escalation triggers: customer requests for a human, policy exceptions/gaps (not just complex cases), and inability to make meaningful progress

- **Ý nghĩa:** Có ba trigger escalate hợp lệ: (1) **khách yêu cầu gặp người**; (2) **policy exception hoặc policy gap**, tức trường hợp cần ngoại lệ hoặc policy không nói đến. Guide nhấn mạnh "not just complex cases": độ phức tạp tự nó **không** phải là trigger; (3) **không thể tiến triển có ý nghĩa** (đã thử mà kẹt, thiếu quyền, thiếu dữ liệu).
- **Vì sao:** Escalate quá nhiều thì FCR thấp (Sample Q3: 55% so với mục tiêu 80%). Escalate quá ít thì agent tự "sáng tác" ngoại lệ policy, gây rủi ro tài chính và pháp lý. Ba trigger này nhắm đúng những trường hợp **con người thực sự cần thiết**: quyền quyết định (policy), ý muốn của khách, và giới hạn năng lực.
- **Ví dụ:** Scenario 1. "Thay hàng hỏng có ảnh chứng minh" là case phức tạp nhiều bước nhưng nằm trong policy, nên agent tự xử lý. "Khách muốn được hoàn tiền ngoài hạn 30 ngày vì đi viện" là policy exception, nên escalate.
- **Đề thi hỏi thế nào:** Practice bank Q50: đáp án đúng là "Instruct the agent to escalate when the customer requests a human, when the issue requires policy exceptions, or when the agent cannot make meaningful progress". Các bẫy: rules engine theo loại issue hoặc segment (cứng nhắc, bỏ qua judgment), "escalate sau 3 tool call thất bại liên tiếp" (đếm máy móc, không phải đo tiến triển), sentiment analysis.

**K5.2.2**
> The distinction between escalating immediately when a customer explicitly demands it versus offering to resolve when the issue is straightforward

- **Ý nghĩa:** Có hai tình huống trông giống nhau nhưng xử lý khác nhau. (a) Khách **nói rõ** muốn gặp người thì escalate ngay. (b) Khách bực bội nhưng **không** đòi gặp người, và vấn đề đơn giản, thì ghi nhận cảm xúc và đề nghị giải quyết.
- **Vì sao:** Tôn trọng yêu cầu tường minh của khách là nguyên tắc trải nghiệm. Cố "giữ khách lại" khi họ đã đòi gặp người sẽ làm họ bực hơn. Ngược lại, escalate mọi khách đang bực sẽ phí nguồn lực con người cho những việc agent làm được.
- **Ví dụ:** "Tôi muốn nói chuyện với người thật NGAY" thì escalate. "Bực quá, gói hàng trễ 3 ngày rồi!" thì xin lỗi, tra đơn, đề nghị phương án.
- **Đề thi hỏi thế nào:** Practice bank Q49: khách bực, đã giải thích hai lần, và nói "I want to talk to a real person NOW", agent chưa gọi tool nào. Đáp án đúng là **B. Immediately call escalate_to_human with the conversation history.** Các bẫy: A (gọi `get_customer` và `lookup_order` trước rồi mới escalate), C (đề nghị tự giải quyết, chỉ escalate nếu khách nhắc lại; đây là cách xử lý cho trường hợp **không** có yêu cầu tường minh), D (hỏi thêm một câu trước khi escalate).

**K5.2.3**
> Why sentiment-based escalation and self-reported confidence scores are unreliable proxies for actual case complexity

- **Ý nghĩa:** Sentiment (mức độ bực bội) và confidence do model tự báo cáo **không đo được** độ phức tạp thực sự hay nhu cầu thực sự cần người.
- **Vì sao:** Sentiment đo cảm xúc chứ không đo độ khó: khách rất bực vì gói hàng trễ (dễ xử lý), khách lịch sự nhưng cần ngoại lệ policy (khó). Self-reported confidence của LLM **calibrate kém**: theo Sample Q3, agent "is already incorrectly confident on hard cases", tức nó đang tự tin sai ở chính các case khó, nên đặt ngưỡng theo con số đó cũng vô ích.
- **Ví dụ:** Agent tự chấm 9/10 khi tự ý duyệt price match với đối thủ (policy gap), và tự chấm 4/10 khi xử lý một thay thế hàng hỏng tiêu chuẩn.
- **Đề thi hỏi thế nào:** Sample Q3: B (self-reported confidence 1–10) và D (sentiment analysis) đều sai. Practice bank Q50 C (sentiment) sai. Lưu ý phân biệt với TS 5.5: confidence **field-level đã calibrate bằng labeled validation set** thì dùng được. Cái bị loại là confidence **thô, tự báo cáo, chưa calibrate** dùng làm proxy cho độ phức tạp.

**K5.2.4**
> How multiple customer matches require clarification (requesting additional identifiers) rather than heuristic selection

- **Ý nghĩa:** Khi `get_customer` trả về nhiều khách khớp (ví dụ 3 người tên "Nguyễn Văn An"), agent phải **hỏi thêm định danh** (email, số điện thoại, mã đơn, 4 số cuối thẻ), không được chọn theo heuristic như "người mua gần nhất" hay "người ở cùng thành phố".
- **Vì sao:** Chọn sai khách dẫn đến lộ dữ liệu của người khác, hoàn tiền nhầm tài khoản, và vi phạm quyền riêng tư. Heuristic có thể đúng phần lớn thời gian, nhưng chi phí của lần sai rất cao và không thể đảo ngược. Sample Q1 (Domain 1) cũng nói về "misidentified accounts and incorrect refunds".
- **Ví dụ:** "Tôi là Trần Minh, kiểm tra đơn của tôi." `get_customer(name="Tran Minh")` trả về 3 bản ghi. Agent hỏi: "Bạn cho mình xin email hoặc số điện thoại đăng ký nhé?"
- **Đề thi hỏi thế nào:** Đúng là **request additional identifiers**. Sai là "chọn khách có đơn gần nhất", "chọn khách có độ khớp tên cao nhất", "hiển thị cả 3 cho khách chọn" (lộ dữ liệu, ngoài Exam Guide nhưng là suy luận hợp lý), "escalate ngay" (chưa cần thiết, hỏi lại là đủ).

#### Skills

**S5.2.1**
> Adding explicit escalation criteria with few-shot examples to the system prompt demonstrating when to escalate versus resolve autonomously

- **Ý nghĩa:** Đưa vào system prompt các **tiêu chí escalate tường minh** (ba trigger ở K5.2.1) kèm **few-shot examples** minh họa ranh giới: case nào escalate, case nào tự giải quyết, và **lý do**.
- **Vì sao:** Nếu agent escalate sai thì root cause thường là **ranh giới quyết định chưa rõ**. Explicit criteria và few-shot sửa đúng root cause với chi phí thấp, và là bước đầu tiên tương xứng trước khi tính đến hạ tầng (classifier, ML). Few-shot đặc biệt hiệu quả cho các case mơ hồ ở vùng biên.
- **Ví dụ:** Few-shot gồm: (1) hàng hỏng có ảnh: RESOLVE; (2) price match với đối thủ: ESCALATE (policy gap); (3) khách đòi gặp người: ESCALATE ngay; (4) khách bực vì giao trễ: RESOLVE kèm ghi nhận cảm xúc.
- **Đề thi hỏi thế nào:** **Sample Q3, đáp án A.** Bẫy: self-reported confidence (B), separate classifier trained on historical tickets (C, over-engineered vì cần labeled data và hạ tầng ML khi chưa thử tối ưu prompt), sentiment (D). Phân biệt với Domain 1: khi cần **đảm bảo tuyệt đối** một quy tắc nghiệp vụ (ví dụ chặn refund vượt ngưỡng), dùng **programmatic hook hoặc prerequisite** (Sample Q1, Exercise 1). Khi cần **calibrate một judgment** (escalate hay không), dùng explicit criteria + few-shot.

**S5.2.2**
> Honoring explicit customer requests for human agents immediately without first attempting investigation

- **Ý nghĩa:** Khách đã yêu cầu gặp người thì escalate **ngay**, **không** tra cứu hay điều tra trước "cho đầy đủ".
- **Vì sao:** Mỗi bước điều tra thêm là một lần trì hoãn trái với ý khách. Context cho người nhận được chuyển qua structured handoff (cùng conversation history), không cần agent "điều tra thêm".
- **Ví dụ:** Practice bank Q49 như trên.
- **Đề thi hỏi thế nào:** Bẫy kinh điển là "Let me just check your account first" (gọi `get_customer`/`lookup_order` rồi mới escalate) và "hỏi một câu làm rõ trước". Liên kết: nội dung handoff (customer ID, root cause, amount, recommended action) thuộc Domain 1 TS 1.4 (practice bank Q47, Q51).

**S5.2.3**
> Acknowledging frustration while offering resolution when the issue is within the agent's capability, escalating only if the customer reiterates their preference

- **Ý nghĩa:** Khi khách bực bội (nhưng **chưa** đòi gặp người, hoặc mới chỉ nói lướt qua) và vấn đề nằm trong khả năng của agent: (1) ghi nhận sự bực bội, (2) đề nghị giải quyết ngay, (3) **chỉ** escalate nếu khách **nhắc lại** mong muốn gặp người.
- **Vì sao:** Cân bằng giữa FCR (không đẩy sang người một case dễ) và tôn trọng khách (nếu họ nhắc lại thì đó đã là yêu cầu tường minh). Sentiment không phải trigger, nhưng **lời yêu cầu lặp lại** thì là trigger.
- **Ví dụ:** "Lần thứ 3 rồi đấy, chán thật!" Agent: "Mình rất tiếc vì bạn phải liên hệ nhiều lần. Mình thấy đơn #A-1029 đủ điều kiện hoàn tiền, mình xử lý ngay nhé?" Khách: "Không, cho tôi gặp người." Agent escalate.
- **Đề thi hỏi thế nào:** Đúng là **acknowledge + offer + escalate-on-reiteration**. Sai là "escalate ngay vì khách bực" (sentiment-based) hoặc "phớt lờ cảm xúc, chỉ xử lý kỹ thuật". Lưu ý: nếu ngay câu đầu khách đã **đòi rõ ràng** gặp người (Q49) thì áp dụng S5.2.2, không áp dụng S5.2.3.

**S5.2.4**
> Escalating when policy is ambiguous or silent on the customer's specific request (e.g., competitor price matching when policy only addresses own-site adjustments)

- **Ý nghĩa:** Khi policy **mơ hồ** hoặc **không nói gì** về yêu cầu cụ thể của khách, agent escalate thay vì tự diễn giải.
- **Vì sao:** Đây là "policy gap". Quyết định tạo tiền lệ thuộc về con người có thẩm quyền. Agent tự cho ngoại lệ tạo rủi ro tài chính và thiếu nhất quán. Agent tự từ chối có thể sai với ý định của doanh nghiệp và làm mất khách.
- **Ví dụ:** Policy chỉ nói "điều chỉnh giá nếu chính website của chúng ta giảm giá trong 14 ngày". Khách hỏi: "Shop X bán rẻ hơn $20, match giá được không?" Policy không đề cập đối thủ, nên escalate.
- **Đề thi hỏi thế nào:** Đúng là **escalate (policy gap)**. Bẫy: "áp dụng tương tự policy own-site và hoàn chênh lệch" (tự sáng tác ngoại lệ), "từ chối vì policy không cho phép" (policy **không cấm**, nó **im lặng**), "hỏi khách thêm bằng chứng rồi tự quyết".

**S5.2.5**
> Instructing the agent to ask for additional identifiers when tool results return multiple matches, rather than selecting based on heuristics

- **Ý nghĩa:** Đưa vào system prompt hoặc tool description chỉ dẫn: "Nếu `get_customer` trả về hơn 1 kết quả, hãy hỏi thêm email, số điện thoại hoặc mã đơn. Không tự chọn."
- **Vì sao:** Hiện thực hóa K5.2.4. Nếu không có chỉ dẫn, model có xu hướng "hữu ích" bằng cách chọn kết quả hợp lý nhất.
- **Ví dụ:** Tool result `{"matches": 3}` thì agent: "Có vài tài khoản trùng tên, bạn cho mình xin email đăng ký để xác minh nhé."
- **Đề thi hỏi thế nào:** Giống K5.2.4. Có thể gặp biến thể "tool trả về nhiều order khớp mô tả 'đôi giày màu đỏ'": vẫn hỏi thêm mã đơn hoặc ngày mua, không đoán.

#### Minh họa TS 5.2 (minh họa, không có trong Exam Guide)

```text
## Escalation policy (system prompt excerpt)

Call escalate_to_human when ANY of these is true:
1. The customer explicitly asks for a human. Escalate immediately; do not investigate first.
2. The request needs a policy exception, or policy is silent/ambiguous on it.
3. You cannot make meaningful progress (missing permission, missing data, repeated tool failure
   after retries).
Do NOT escalate merely because the case has many steps or the customer is upset.
If get_customer returns more than one match, ask for email, phone, or an order number. Never pick one.

<examples>
<example>
Customer: "My blender arrived cracked, here's a photo. Can I get a replacement?"
Decision: RESOLVE. Standard damage replacement with photo evidence is covered by policy §2.1.
</example>
<example>
Customer: "Store X sells this $20 cheaper. Will you match it?"
Decision: ESCALATE (policy gap). Policy §4 covers only our own-site price drops; competitor
matching is not addressed.
</example>
<example>
Customer: "This is ridiculous. Get me a real person now."
Decision: ESCALATE IMMEDIATELY. Explicit request for a human; no investigation first.
</example>
<example>
Customer: "Ugh, third time contacting you. My package is 3 days late!"
Decision: RESOLVE. Acknowledge the frustration, check the order, offer a fix. Escalate only if
the customer repeats a request for a human.
</example>
</examples>
```

**Tóm tắt TS 5.2:** Có ba trigger escalate: khách yêu cầu gặp người, policy exception hoặc gap, và không thể tiến triển. Độ phức tạp, sentiment và self-confidence không phải trigger. Yêu cầu tường minh thì escalate ngay. Khách bực nhưng vấn đề dễ thì đề nghị giải quyết, chỉ escalate khi khách nhắc lại. Nhiều kết quả khớp thì hỏi thêm định danh. Khi calibration kém, sửa bằng explicit criteria + few-shot (Sample Q3).

---

### TASK STATEMENT 5.3: Implement error propagation strategies across multi-agent systems

#### Knowledge

**K5.3.1**
> Structured error context (failure type, attempted query, partial results, alternative approaches) as enabling intelligent coordinator recovery decisions

- **Ý nghĩa:** Khi subagent thất bại, nó trả về cho coordinator một **error context có cấu trúc** gồm 4 thành phần: **failure type** (timeout, rate limit, permission, invalid input...), **attempted query** (đã thử gì), **partial results** (đã thu được gì trước khi lỗi), **alternative approaches** (có thể thử cách nào khác).
- **Vì sao:** Coordinator là nơi có cái nhìn toàn cục và cần thông tin để chọn một trong các hướng: **retry với query đã sửa**, **thử nguồn hoặc cách khác**, hay **đi tiếp với partial results**. Thiếu bốn thông tin này thì coordinator chỉ có hai lựa chọn mù quáng: bỏ qua hoặc dừng.
- **Ví dụ:** Scenario 3. Web search subagent timeout khi tìm "AI impact on music licensing 2025". Nó trả về `failure_type=timeout`, query đã thử, 3 bài báo đã lấy được, và gợi ý "thu hẹp query theo khu vực" hoặc "dùng document analysis trên bộ tài liệu nội bộ".
- **Đề thi hỏi thế nào:** **Sample Q8, đáp án A.** Bất kỳ câu nào hỏi "lỗi nên chảy về coordinator thế nào để recover thông minh" đều có đáp án là bốn thành phần này.

**K5.3.2**
> The distinction between access failures (timeouts needing retry decisions) and valid empty results (successful queries with no matches)

- **Ý nghĩa:** **Access failure** (timeout, 503, permission denied) nghĩa là *không biết* có dữ liệu hay không, và cần quyết định có retry hay không. **Valid empty result** nghĩa là query chạy **thành công** và **thực sự không có** kết quả. Đó là thông tin hợp lệ, ví dụ "không có nghiên cứu nào về X".
- **Vì sao:** Gộp hai loại này sẽ dẫn đến kết luận sai theo hai chiều. Coi timeout là "không có dữ liệu" khiến báo cáo khẳng định sai rằng "chưa có nghiên cứu nào". Coi empty result hợp lệ là lỗi khiến hệ thống retry vô ích.
- **Ví dụ:** Tìm "clinical trials of drug Z in 2026". Nếu DB timeout thì coordinator nên retry hoặc ghi chú gap. Nếu DB trả 0 rows thì báo cáo có thể nói "không tìm thấy trial nào trong nguồn X".
- **Đề thi hỏi thế nào:** Đúng là **phân biệt rõ trong error reporting**. Bẫy là "trả về mảng rỗng trong cả hai trường hợp cho đơn giản" (Sample Q8 C). Liên kết Domain 2 TS 2.2: MCP `isError` flag, `errorCategory`, `isRetryable`.

**K5.3.3**
> Why generic error statuses ("search unavailable") hide valuable context from the coordinator

- **Ý nghĩa:** Status chung chung như "search unavailable" hay "Operation failed" làm mất toàn bộ thông tin cần cho quyết định: lỗi loại gì, có nên retry không, đã thu được gì, còn cách nào khác.
- **Vì sao:** Coordinator không thể phân biệt "rate limit, đợi 5 giây là được" với "query quá rộng nên luôn timeout" hay "thiếu quyền truy cập". Mọi lỗi trông giống nhau thì phản ứng cũng giống nhau, và thường là sai.
- **Ví dụ:** Practice bank Q65 (Domain 2 nhưng cùng nguyên lý): MCP tool trả về `"Operation failed"` cho mọi lỗi, nên agent lúc retry hơn 5 lần với order ID không tồn tại, lúc escalate ngay khi chỉ là lỗi mạng tạm thời. Đáp án đúng là errorCategory + isRetryable + description.
- **Đề thi hỏi thế nào:** Sample Q8 B là bẫy tinh vi: retry với exponential backoff **trong subagent** là hợp lý (đó chính là local recovery, S5.3.3), nhưng **sau khi hết retry chỉ trả "search unavailable"** thì sai vì generic status che mất context.

**K5.3.4**
> Why silently suppressing errors (returning empty results as success) or terminating entire workflows on single failures are both anti-patterns

- **Ý nghĩa:** Có hai anti-pattern đối xứng nhau. (1) **Silent suppression**: bắt lỗi rồi trả về kết quả rỗng **đánh dấu là thành công**. (2) **Terminate whole workflow**: một lỗi đơn lẻ làm dừng cả pipeline.
- **Vì sao:** (1) ngăn mọi khả năng recover vì coordinator không biết đã có lỗi, và tạo ra báo cáo thiếu mà trông như đầy đủ. Đây là thứ nguy hiểm nhất vì nó **sai mà không ai biết**. (2) lãng phí toàn bộ công việc của các subagent khác trong khi nhiều chiến lược recover có thể đã thành công.
- **Ví dụ:** Một trong 5 subagent timeout. Nếu áp (1), báo cáo bỏ hẳn mảng "music industry" mà không ghi chú gì. Nếu áp (2), mất kết quả của 4 subagent còn lại.
- **Đề thi hỏi thế nào:** Sample Q8 C (suppress) và D (terminate) đều sai. Mẹo nhận diện: "marked as successful" và "terminates the entire workflow" gần như luôn là đáp án sai.

#### Skills

**S5.3.1**
> Returning structured error context including failure type, what was attempted, partial results, and potential alternatives to enable coordinator recovery

- **Ý nghĩa:** Hiện thực K5.3.1 trong code và schema output của subagent: một object lỗi chuẩn hóa gồm đủ các field.
- **Vì sao:** Cấu trúc cố định giúp coordinator (dù là LLM hay code) xử lý nhất quán, có thể đặt rule ("timeout + partial ≥ 50% thì đi tiếp và ghi chú gap").
- **Ví dụ:** Xem snippet bên dưới.
- **Đề thi hỏi thế nào:** Sample Q8 A. Exercise 4 bước 4 yêu cầu chính xác điều này.

**S5.3.2**
> Distinguishing access failures from valid empty results in error reporting so the coordinator can make appropriate decisions

- **Ý nghĩa:** Output có trường phân biệt, ví dụ `status: "success" | "error"` cộng `result_count: 0` khi rỗng hợp lệ, so với `status: "error", failure_type: "timeout"` khi lỗi truy cập.
- **Vì sao:** Hiện thực K5.3.2. Coordinator retry hoặc tìm nguồn thay thế với access failure, và chấp nhận "không có dữ liệu" như một finding với empty result.
- **Ví dụ:** `{"status":"success","results":[],"note":"query executed; 0 matching records in PubMed 2020–2026"}` khác với `{"status":"error","failure_type":"timeout","retryable":true}`.
- **Đề thi hỏi thế nào:** Đúng là **hai trạng thái phân biệt**. Sai là "mảng rỗng cho cả hai", "luôn retry khi rỗng", "luôn báo lỗi khi rỗng".

**S5.3.3**
> Having subagents implement local recovery for transient failures and only propagate errors they cannot resolve, including what was attempted and partial results

- **Ý nghĩa:** Subagent **tự xử lý lỗi tạm thời** (transient: timeout ngắn, rate limit, network blip) bằng retry hoặc backoff tại chỗ. Nó **chỉ propagate** lỗi không tự giải quyết được, và khi propagate thì kèm những gì đã thử và partial results.
- **Vì sao:** Coordinator không bị ngập trong lỗi vặt (giữ context gọn, TS 5.1). Lỗi thật sự cần quyết định cấp cao vẫn đến được coordinator với đủ thông tin. Đây là cách phân tầng trách nhiệm hợp lý.
- **Ví dụ:** Web search subagent gặp HTTP 429, đợi rồi retry 2 lần và thành công, nên không báo gì lên. Nếu retry 3 lần vẫn timeout thì trả structured error: "attempted 3 retries with backoff; got 4/10 pages; suggest narrower query".
- **Đề thi hỏi thế nào:** Practice bank Q116: đáp án đúng là "Implement automatic retry with backoff for network timeouts inside the tool; return syntax errors immediately with parameter validation details". Nghĩa là lỗi transient thì retry tại chỗ, lỗi không retry được (validation) thì trả về ngay kèm chi tiết. Bẫy: "propagate mọi lỗi lên coordinator" (ngập), "nuốt mọi lỗi" (suppress), "retry mọi lỗi kể cả lỗi validation" (lãng phí, Exercise 1: "retrying transient errors, explaining business errors").

**S5.3.4**
> Structuring synthesis output with coverage annotations indicating which findings are well-supported versus which topic areas have gaps due to unavailable sources

- **Ý nghĩa:** Báo cáo tổng hợp có **coverage annotations**: phần nào được hỗ trợ tốt (nhiều nguồn, đáng tin) và mảng chủ đề nào **có gap vì nguồn không truy cập được**.
- **Vì sao:** Khi coordinator chọn "đi tiếp với partial results", người đọc phải biết báo cáo thiếu ở đâu. Nếu không ghi chú thì đó chính là silent suppression ở cấp báo cáo.
- **Ví dụ:** "Coverage: Visual arts: well-supported (7 sources). Music: **partial**. Web search timed out; findings based on 2 sources. Film: **gap**. Industry database unavailable."
- **Đề thi hỏi thế nào:** Exercise 4 bước 4: "proceed with partial results and annotate the final output with coverage gaps". **Phân biệt quan trọng** (practice bank Q66, Q111): nếu gap **có thể lấp được** (nguồn vẫn truy cập được, chỉ là chưa tìm đúng), đáp án đúng là coordinator **re-delegate targeted queries** rồi mới synthesize (Domain 1, iterative refinement). Trong Q111, phương án "report generation chỉ ghi chú câu hỏi chưa trả lời" là **sai**. Coverage annotation là đáp án khi gap do **nguồn không khả dụng** và coordinator đã quyết định đi tiếp với partial results.

#### Minh họa TS 5.3 (minh họa, không có trong Exam Guide)

```json
{
  "agent": "web_search",
  "status": "error",
  "error": {
    "failure_type": "timeout",
    "is_access_failure": true,
    "retryable": true,
    "attempted": {
      "query": "AI impact on music licensing revenue 2025",
      "local_recovery": "3 retries with exponential backoff (2s, 4s, 8s)"
    },
    "partial_results": [
      {"claim": "Streaming royalties for AI-generated tracks fell 12% in 2025",
       "source_url": "https://example.org/report", "publication_date": "2025-11-02"}
    ],
    "alternatives": [
      "Narrow the query to a single region (US or EU)",
      "Use document_analysis on the internal IFPI PDF set"
    ]
  }
}
```

```json
{ "agent": "web_search", "status": "success", "results": [],
  "note": "Query executed; 0 matches for 'AI dubbing union agreements 2019' (valid empty result)" }
```

```markdown
## Coverage
| Topic | Status | Basis |
|---|---|---|
| Visual arts | Well-supported | 7 sources, 2024–2026 |
| Music | Partial | Web search timed out; 2 sources only |
| Film production | Gap | Industry database unavailable during run |
```

**Tóm tắt TS 5.3:** Subagent tự recover lỗi transient. Lỗi không giải quyết được phải được propagate dưới dạng structured error (failure type, đã thử gì, partial results, alternatives). Phân biệt access failure với valid empty result. Không nuốt lỗi, không giết cả workflow, không trả generic status. Báo cáo cuối có coverage annotations (Sample Q8).

---

### TASK STATEMENT 5.4: Manage context effectively in large codebase exploration

#### Knowledge

**K5.4.1**
> Context degradation in extended sessions: models start giving inconsistent answers and referencing "typical patterns" rather than specific classes discovered earlier

- **Ý nghĩa:** Trong session dài (khám phá codebase lớn), chất lượng suy giảm: câu trả lời mâu thuẫn với điều đã nói, và model bắt đầu nói chung chung ("thường thì service layer sẽ...", "typical patterns") thay vì nhắc **đúng class hay hàm cụ thể** đã tìm thấy trước đó.
- **Vì sao:** Context bị lấp đầy bởi discovery output dài (nội dung file, kết quả grep). Thông tin quan trọng ban đầu bị đẩy vào vùng giữa hoặc bị nén. Dấu hiệu "typical patterns" là triệu chứng chẩn đoán: model đang lấp chỗ trống bằng kiến thức chung thay vì dữ liệu cụ thể của dự án.
- **Ví dụ:** Scenario 2. Ở phút 10 agent nói "refund đi qua `RefundOrchestrator.process()` gọi `LedgerAdapter`". Ở phút 45 nó nói "refund thường được xử lý trong một service class".
- **Đề thi hỏi thế nào:** Nhận diện triệu chứng thì chọn biện pháp chống degradation: scratchpad, subagent delegation, phase summary, `/compact`. Practice bank Q7: "sau 30+ phút, agent trả lời không nhất quán về cấu trúc code đã thảo luận". Đáp án đúng là **scratchpad file**. Các bẫy: tự động clear context mỗi 15 phút (mất hết), model tier lớn hơn, tóm tắt mọi file trước khi khám phá.

**K5.4.2**
> The role of scratchpad files for persisting key findings across context boundaries

- **Ý nghĩa:** Scratchpad là **file** (ví dụ `notes/exploration.md`) để agent ghi các key findings (class nào làm gì, luồng gọi, quyết định, câu hỏi mở). Vì nằm **ngoài** context window, nó sống sót qua `/compact`, qua session mới, và qua ranh giới giữa các subagent.
- **Vì sao:** Context window là bộ nhớ tạm và dễ suy giảm. File là bộ nhớ bền vững, có thể đọc lại chính xác khi cần. Agent tham chiếu scratchpad cho các câu hỏi sau thay vì dựa vào trí nhớ đã mờ.
- **Ví dụ:** Sau khi trace luồng thanh toán, agent ghi: "`PaymentGateway.charge()` → `RetryPolicy` (max 3) → `LedgerWriter.append()`. Có bug nghi ngờ: retry không idempotent (line 214)."
- **Đề thi hỏi thế nào:** Practice bank Q7 (đáp án B). Bẫy: "dựa vào conversation history" và "tăng context window".

**K5.4.3**
> Subagent delegation for isolating verbose exploration output while the main agent coordinates high-level understanding

- **Ý nghĩa:** Giao các phần khám phá dài dòng (đọc 30 file, grep toàn repo) cho **subagent**. Subagent có context riêng, làm xong chỉ trả về **kết luận gọn**. Main agent giữ cái nhìn tổng thể và điều phối.
- **Vì sao:** Output khám phá dài chỉ làm đầy context **của subagent**, còn context của main agent vẫn sạch để suy luận ở mức cao. Đây là context isolation.
- **Ví dụ:** Main agent: "Subagent A: tìm mọi test file liên quan payment. Subagent B: trace dependencies của refund flow." Mỗi subagent trả về danh sách và sơ đồ ngắn.
- **Đề thi hỏi thế nào:** Practice bank Q62: module thanh toán 45 file, sau 8 file agent bắt đầu kém chính xác. Đáp án đúng là **C. Spawn subagents to investigate specific questions... while the main agent coordinates findings**. Bẫy đáng chú ý: D (`/clear` rồi đọc lại file quan trọng kèm scratchpad) nghe hợp lý nhưng mất hết context và lặp lại việc. B (viết báo cáo, clear sạch, chỉ dựa vào báo cáo) cũng sai. A (dùng Grep thay vì đọc file) chỉ giảm bớt chứ không giải quyết vấn đề. Liên kết Domain 3 TS 3.4: Explore subagent.

**K5.4.4**
> Structured state persistence for crash recovery: each agent exports state to a known location, and the coordinator loads a manifest on resume

- **Ý nghĩa:** Với hệ multi-agent chạy dài, **mỗi agent export state** (đã làm gì, findings, đang ở bước nào) ra một **vị trí đã biết** (ví dụ `state/<agent>.json`). Coordinator duy trì một **manifest** (chỉ mục: agent nào, trạng thái, file state ở đâu). Khi crash hoặc gián đoạn, coordinator **load manifest khi resume** và đưa state vào prompt của các agent.
- **Vì sao:** Không có state persistence thì crash buộc phải chạy lại từ đầu, tốn thời gian và chi phí, và có thể cho kết quả khác. State có cấu trúc giúp resume chính xác: không làm lại việc đã xong, không bỏ sót việc đang dở.
- **Ví dụ:** Pipeline research 6 subagent crash ở subagent 4. Manifest cho biết 1–3 `completed` (có file findings), 4 `in_progress` (có partial), 5–6 `pending`. Coordinator resume từ 4 với partial được inject vào prompt.
- **Đề thi hỏi thế nào:** Đúng là **manifest + state export + inject khi resume**. Bẫy: "restart from scratch", "dựa vào conversation history của coordinator" (có thể đã mất hoặc quá dài), "dùng `--resume` session" (đây là tính năng của Claude Code cho một session, không phải chiến lược crash recovery có cấu trúc cho hệ multi-agent). Appendix xếp mục "crash-recovery manifests" vào Domain 1 và 5.

#### Skills

**S5.4.1**
> Spawning subagents to investigate specific questions (e.g., "find all test files," "trace refund flow dependencies") while the main agent preserves high-level coordination

- **Ý nghĩa:** Giao cho subagent **câu hỏi cụ thể, có phạm vi rõ** (không phải "khám phá module payment"), và main agent giữ vai trò điều phối.
- **Vì sao:** Câu hỏi cụ thể cho kết quả cụ thể và gọn. Câu hỏi mơ hồ khiến subagent trả về một khối lớn, đưa vấn đề context quay lại main agent.
- **Ví dụ:** "Liệt kê mọi file test chạm vào `RefundService`, kèm đường dẫn" và "Trace mọi dependency từ `POST /refunds` đến DB write".
- **Đề thi hỏi thế nào:** Practice bank Q62 (đáp án C) dùng đúng hai ví dụ này. Đáp án chứa "specific questions" và "main agent coordinates/preserves high-level understanding" là dấu hiệu đúng.

**S5.4.2**
> Having agents maintain scratchpad files recording key findings, referencing them for subsequent questions to counteract context degradation

- **Ý nghĩa:** Agent **chủ động ghi** findings vào scratchpad trong khi làm và **chủ động đọc lại** khi trả lời câu hỏi sau.
- **Vì sao:** Chống K5.4.1. Câu trả lời dựa trên ghi chép chính xác thay vì trí nhớ đã mờ, nên nhất quán theo thời gian.
- **Ví dụ:** Trong CLAUDE.md hoặc system prompt: "Sau mỗi phát hiện quan trọng, append vào `notes/exploration.md`. Trước khi trả lời câu hỏi về kiến trúc, đọc file này."
- **Đề thi hỏi thế nào:** Practice bank Q7 (B).

**S5.4.3**
> Summarizing key findings from one exploration phase before spawning sub-agents for the next phase, injecting summaries into initial context

- **Ý nghĩa:** Khám phá theo **phase**. Hết một phase thì tóm tắt key findings, sau đó spawn subagent cho phase tiếp theo và **inject bản tóm tắt vào initial context** của subagent đó.
- **Vì sao:** Subagent không tự kế thừa context của main agent (Domain 1 TS 1.3: context phải được truyền tường minh). Bản tóm tắt phase trước giúp subagent mới bắt đầu với hiểu biết cần thiết mà không phải mang theo toàn bộ output dài.
- **Ví dụ:** Practice bank Q5: đáp án đúng là "Summarize key rendering findings, then spawn a sub-agent for physics exploration with that summary in its initial context". Practice bank Q9: "Spawn a subagent to explore the remaining files, providing a summary of discovered patterns as its initial context".
- **Đề thi hỏi thế nào:** Đúng là **tóm tắt rồi spawn và inject summary**. Bẫy: "spawn subagent mà không cung cấp context" (subagent phải khám phá lại từ đầu), "chuyển toàn bộ transcript cho subagent" (lại làm đầy context), "tiếp tục trong cùng session".

**S5.4.4**
> Designing crash recovery using structured agent state exports (manifests) that the coordinator loads on resume and injects into agent prompts

- **Ý nghĩa:** Thiết kế đủ ba khâu: (1) agent export state có cấu trúc, (2) coordinator duy trì manifest, (3) khi resume thì load manifest và **inject** state vào prompt của agent liên quan.
- **Vì sao:** Hiện thực K5.4.4. Từ khóa "injects into agent prompts" rất quan trọng: state nằm trên đĩa không có tác dụng nếu không được đưa vào context của agent khi chạy lại.
- **Ví dụ:** Xem snippet bên dưới.
- **Đề thi hỏi thế nào:** Đúng là **manifest + inject**. Sai là "chạy lại toàn bộ", "lưu log thô và để agent tự đọc".

**S5.4.5**
> Using /compact to reduce context usage during extended exploration sessions when context fills with verbose discovery output

- **Ý nghĩa:** `/compact` là lệnh của Claude Code dùng để nén lịch sử hội thoại hiện tại thành bản tóm tắt, giải phóng context nhưng **vẫn ở trong cùng session**.
- **Vì sao:** Khi context đầy discovery output (nội dung file, kết quả grep), `/compact` giảm mức sử dụng context mà vẫn giữ tóm tắt hiểu biết. Lưu ý: vì đây là tóm tắt, rủi ro K5.1.1 vẫn có, nên kết hợp với scratchpad để fact quan trọng không phụ thuộc vào bản tóm tắt (đây là kết hợp suy luận từ K5.1.1 và K5.4.2).
- **Ví dụ:** Sau 40 phút đọc file, context gần đầy. Ghi key findings vào scratchpad, chạy `/compact`, rồi tiếp tục.
- **Đề thi hỏi thế nào:** Đúng là **`/compact` khi context đầy discovery output**. Bẫy: `/clear` (xóa sạch, mất hết hiểu biết, practice bank Q62 D), "mở session mới mà không mang theo gì". Phân biệt (Domain 1 TS 1.7): `--resume` tiếp tục session cũ, còn fresh session kèm structured summary phù hợp khi context cũ đã lỗi thời (practice bank Q60).

#### Minh họa TS 5.4 (minh họa, không có trong Exam Guide)

```markdown
<!-- notes/exploration.md : scratchpad (S5.4.2) -->
# Refund flow exploration (updated 2026-11-30 14:20)
## Confirmed facts
- Entry: `api/refunds.py::create_refund` -> `RefundOrchestrator.process()` (services/refund.py:88)
- Ledger write: `LedgerWriter.append()`; NOT idempotent (ledger.py:214)
- Retry: `RetryPolicy(max=3)` wraps gateway call; can double-write the ledger
## Test files (from subagent A)
- tests/services/test_refund.py, tests/api/test_refunds_api.py (no test for retry path)
## Open questions
- Who consumes `refund.completed` events?
```

```json
// state/manifest.json (S5.4.4)
{
  "run_id": "research-2026-11-30-01",
  "updated_at": "2026-11-30T14:22:05Z",
  "agents": [
    {"name": "web_search",        "status": "completed",   "state_file": "state/web_search.json"},
    {"name": "doc_analysis",      "status": "in_progress", "state_file": "state/doc_analysis.json",
     "resume_from": "doc 5 of 8"},
    {"name": "synthesis",         "status": "pending",     "state_file": null},
    {"name": "report_generation", "status": "pending",     "state_file": null}
  ]
}
```

```python
# Khi resume: load manifest rồi inject state vào prompt của agent
import json

manifest = json.load(open("state/manifest.json"))
for a in manifest["agents"]:
    if a["status"] == "in_progress":
        prior = json.load(open(a["state_file"]))
        prompt = (f"You are resuming an interrupted task. Prior state:\n"
                  f"{json.dumps(prior, indent=2)}\n"
                  f"Continue from: {a['resume_from']}. Do not redo completed items.")
        # spawn_subagent(a["name"], prompt)
```

**Tóm tắt TS 5.4:** Session dài bị degradation, với triệu chứng là "typical patterns" thay cho class cụ thể. Các biện pháp: scratchpad file bền vững, subagent cho câu hỏi cụ thể (main agent điều phối), tóm tắt phase rồi inject vào subagent mới, `/compact` khi context đầy output khám phá, và manifest cho crash recovery (export state, load, inject).

---

### TASK STATEMENT 5.5: Design human review workflows and confidence calibration

#### Knowledge

**K5.5.1**
> The risk that aggregate accuracy metrics (e.g., 97% overall) may mask poor performance on specific document types or fields

- **Ý nghĩa:** Con số tổng (97% accuracy) có thể **che giấu** một segment rất kém, ví dụ hóa đơn viết tay chỉ đạt 70%, hoặc field `tax_id` chỉ đạt 80%, vì segment đó chiếm tỉ lệ nhỏ trong tổng.
- **Vì sao:** Nếu dựa vào aggregate để bỏ human review, lỗi tập trung ở segment yếu sẽ đi thẳng vào hệ thống downstream (kế toán, pháp lý) mà không ai phát hiện.
- **Ví dụ:** Scenario 6. 10.000 tài liệu: 9.000 hóa đơn in (99%) và 1.000 hợp đồng scan (79%). Tổng xấp xỉ 97%. Riêng hợp đồng scan sai khoảng 1/5.
- **Đề thi hỏi thế nào:** Câu kiểu "accuracy 97%, có nên bỏ human review không?". Đáp án đúng là **phân tích theo document type và field trước** (practice bank Q27: "Analyze accuracy by document type and field to verify high-confidence extractions perform consistently across all segments, not just in aggregate"). Bẫy: "97% vượt ngưỡng nên automate hết", "giảm review đồng đều".

**K5.5.2**
> Stratified random sampling for measuring error rates in high-confidence extractions and detecting novel error patterns

- **Ý nghĩa:** Lấy mẫu ngẫu nhiên **phân tầng** từ các extraction **high-confidence** (vốn được tự động chấp nhận) để người review. Chia thành các tầng (strata), ví dụ theo document type, field hoặc nguồn, rồi lấy ngẫu nhiên trong từng tầng. Cách chia tầng cụ thể là ngoài Exam Guide (kiến thức thống kê chung).
- **Vì sao:** (1) **Đo error rate** thực tế của nhóm high-confidence. Nếu không lấy mẫu thì không biết nhóm "tự tin" sai bao nhiêu. (2) **Phát hiện novel error patterns**: loại lỗi mới mà model tự tin sai, thứ mà routing theo low-confidence không bao giờ bắt được. "Stratified" đảm bảo các segment nhỏ cũng có mẫu, thay vì bị chìm như ở K5.5.1.
- **Ví dụ:** Practice bank Q85: hệ thống route extraction có confidence < 85% sang người. Audit cho thấy 12% extraction > 85% vẫn sai (bảng so sánh specs đối thủ, appendix về variant khác, câu chữ mơ hồ). Cần một chiến lược bền vững để bắt lỗi và đo lường cải thiện theo thời gian.
- **Đề thi hỏi thế nào:** Q85 đáp án đúng là **"Implement stratified random sampling reviewing a fixed percentage of high-confidence extractions weekly, enabling error rate measurement and novel pattern detection"**. Bẫy: hạ threshold từ 85% xuống 70% (tăng khối lượng nhưng vẫn không đo được nhóm high-confidence), verification pass trích lại lần 2 (model tự tin sai thì thường sai giống nhau), heuristic rules cho bảng so sánh hoặc appendix (chỉ bắt lỗi đã biết, không phát hiện được pattern mới).

**K5.5.3**
> Field-level confidence scores calibrated using labeled validation sets for routing review attention

- **Ý nghĩa:** Confidence ở **cấp field** (không phải một điểm chung cho cả tài liệu), và được **calibrate** bằng **labeled validation set** (tập dữ liệu có đáp án đúng), dùng để **phân bổ sự chú ý** của reviewer.
- **Vì sao:** Field-level cho biết **chính xác field nào** cần xem, nên reviewer không phải đọc lại cả tài liệu. Calibration cần thiết vì confidence thô của model không khớp với xác suất đúng thực tế (cùng lý do với K5.2.3). Ví dụ (ngoài Exam Guide): đo trên validation set thấy các field model chấm 0.9 thực tế chỉ đúng 78%, nên threshold cho field đó phải đặt cao hơn.
- **Ví dụ:** Field `total_amount` có threshold 0.95 sau calibration, field `vendor_name` chỉ cần 0.80 vì model ít sai field này.
- **Đề thi hỏi thế nào:** Practice bank Q17: 12% extraction có lỗi ngữ nghĩa vượt qua JSON schema validation, reviewer chỉ đủ năng lực cho 20%. Đáp án đúng là **"Have the model output field-level confidence scores, then calibrate review thresholds using a labeled validation set"**. Bẫy: random 20% (không ưu tiên được chỗ có khả năng sai), chỉ review field rỗng, review tài liệu có format lạ (heuristic). **Phân biệt Q17 với Q85:** Q17 hỏi về **phân bổ** sự chú ý của reviewer (routing), nên chọn calibrated confidence. Q85 hỏi về **đo lường và phát hiện lỗi** trong nhóm high-confidence, nên chọn stratified sampling. Hai cơ chế bổ sung cho nhau.

**K5.5.4**
> The importance of validating accuracy by document type and field segment before automating high-confidence extractions

- **Ý nghĩa:** **Trước khi** cho phép tự động chấp nhận extraction high-confidence (giảm hoặc bỏ human review), phải xác minh accuracy **theo từng document type và từng field**.
- **Vì sao:** Đây là "cổng an toàn" trước khi tự động hóa. Một threshold confidence chung có thể an toàn với hóa đơn in nhưng nguy hiểm với hợp đồng scan.
- **Ví dụ:** Trước khi bật auto-accept cho confidence ≥ 0.9, lập bảng accuracy theo (doc_type × field) trên validation set. Thấy `contract_scan.effective_date` chỉ đạt 82% thì giữ human review cho segment này.
- **Đề thi hỏi thế nào:** Giống K5.5.1. Practice bank Q27 (A).

#### Skills

**S5.5.1**
> Implementing stratified random sampling of high-confidence extractions for ongoing error rate measurement and novel pattern detection

- **Ý nghĩa:** Vận hành **liên tục** (ví dụ hàng tuần) một quy trình lấy mẫu phân tầng một tỉ lệ cố định từ nhóm high-confidence để người review.
- **Vì sao:** "Ongoing" quan trọng: dữ liệu đầu vào thay đổi (mẫu hóa đơn mới, nhà cung cấp mới), nên error rate cũng thay đổi theo. Đo liên tục giúp biết cải tiến có thực sự làm giảm lỗi không (practice bank Q85: "measure whether improvements reduce the error rate over time").
- **Ví dụ:** Mỗi tuần lấy 2% extraction high-confidence, chia tầng theo doc_type (invoice, contract, receipt), mỗi tầng tối thiểu 30 mẫu.
- **Đề thi hỏi thế nào:** Practice bank Q85 (C).

**S5.5.2**
> Analyzing accuracy by document type and field to verify consistent performance across all segments before reducing human review

- **Ý nghĩa:** Thực hiện phân tích segment (doc_type × field) và chỉ giảm human review cho những segment đã chứng minh được hiệu năng ổn định.
- **Vì sao:** Hiện thực K5.5.1 và K5.5.4.
- **Ví dụ:** Exercise 3 bước 5: "analyze accuracy by document type and field to verify consistent performance".
- **Đề thi hỏi thế nào:** Practice bank Q27.

**S5.5.3**
> Having models output field-level confidence scores, then calibrating review thresholds using labeled validation sets

- **Ý nghĩa:** Hai bước: (1) schema output có confidence cho từng field; (2) dùng labeled validation set để chọn threshold review cho từng field (hoặc từng segment).
- **Vì sao:** Hiện thực K5.5.3.
- **Ví dụ:** Practice bank Q117: tool trích hóa đơn trả về confidence từng field. Agent đang tiếp tục với các extraction low-confidence sai 23% và đòi review không cần thiết cho 31% extraction vốn đúng. Đáp án đúng là **"Return fields with confidence scores, plus a requires_review boolean computed using your tested confidence thresholds, along with a review_reasons array explaining which fields triggered review"**. Bẫy: aggregate quality score cho toàn tài liệu (mất thông tin cấp field), raw scores cộng few-shot để model tự diễn giải (chưa calibrate, vẫn để model tự đánh giá).
- **Đề thi hỏi thế nào:** Practice bank Q17 (C), Q117 (B). Liên kết Domain 4 TS 4.3: schema có field confidence.

**S5.5.4**
> Routing extractions with low model confidence or ambiguous/contradictory source documents to human review, prioritizing limited reviewer capacity

- **Ý nghĩa:** Có hai loại cần route sang người: (1) **confidence thấp** (dưới threshold đã calibrate), (2) **nguồn mơ hồ hoặc mâu thuẫn** (tài liệu có hai giá trị khác nhau cho cùng một field, bản sửa đổi chồng lên bản gốc). Đồng thời **ưu tiên** theo năng lực reviewer có hạn.
- **Vì sao:** Năng lực con người là tài nguyên khan hiếm, nên phải dồn vào chỗ có xác suất lỗi cao nhất hoặc rủi ro lớn nhất. Nguồn mâu thuẫn là trường hợp model **không thể** tự quyết đúng dù có tự tin, vì cần người phán xét.
- **Ví dụ:** Hợp đồng ghi phí $12,000 ở điều 3 nhưng phụ lục ghi $13,500. Trường hợp này route sang người kèm `review_reasons: ["conflicting values: §3 vs Appendix B"]`, dù confidence của từng lần trích đều cao.
- **Đề thi hỏi thế nào:** Đúng là **low confidence + contradictory sources, có ưu tiên**. Bẫy: "review ngẫu nhiên tất cả", "model tự chọn giá trị hợp lý hơn". Liên quan (practice bank Q16): schema cho phép field ghi nhận **nhiều giá trị**, mỗi giá trị kèm source location và effective date, khi tài liệu có sửa đổi (gắn với TS 5.6).

#### Minh họa TS 5.5 (minh họa, không có trong Exam Guide)

```python
# Calibrate threshold theo field trên labeled validation set (S5.5.3)
from collections import defaultdict
import random

def calibrate_thresholds(val_rows, target_acc=0.98, candidates=(0.7, 0.8, 0.85, 0.9, 0.95, 0.99)):
    """val_rows: [{'field': 'total', 'confidence': 0.93, 'correct': True}, ...]"""
    by_field = defaultdict(list)
    for r in val_rows:
        by_field[r["field"]].append(r)
    thresholds = {}
    for field, rows in by_field.items():
        thresholds[field] = 1.01  # mặc định: luôn review
        for t in candidates:
            accepted = [r for r in rows if r["confidence"] >= t]
            if accepted and sum(r["correct"] for r in accepted) / len(accepted) >= target_acc:
                thresholds[field] = t
                break
    return thresholds

def route(extraction, thresholds):
    reasons = [f"{f}: conf {v['confidence']:.2f} < {thresholds.get(f, 1.01)}"
               for f, v in extraction["fields"].items()
               if v["confidence"] < thresholds.get(f, 1.01)]
    if extraction.get("conflicting_sources"):
        reasons.append("contradictory source values")
    return {"requires_review": bool(reasons), "review_reasons": reasons}

# Stratified random sampling nhóm high-confidence auto-accepted (S5.5.1)
def weekly_sample(auto_accepted, rate=0.02, min_per_stratum=30):
    strata = defaultdict(list)
    for e in auto_accepted:
        strata[e["doc_type"]].append(e)
    sample = []
    for doc_type, items in strata.items():
        k = min(len(items), max(min_per_stratum, int(len(items) * rate)))
        sample += random.sample(items, k)
    return sample
```

```text
# Báo cáo accuracy theo segment (S5.5.2), trước khi giảm human review
doc_type        field           n     accuracy
invoice_print   total_amount    4200  99.4%
invoice_print   vendor_name     4200  99.1%
contract_scan   effective_date   310  82.3%   <- giữ human review
contract_scan   total_value      310  88.7%   <- giữ human review
OVERALL                         ...   97.0%   (che giấu segment yếu)
```

**Tóm tắt TS 5.5:** Aggregate accuracy che giấu segment yếu, nên phải phân tích theo doc_type × field trước khi tự động hóa. Confidence phải ở cấp field và calibrate bằng labeled validation set để route review. Stratified random sampling liên tục trên nhóm high-confidence để đo error rate và phát hiện pattern lỗi mới. Route low-confidence và nguồn mâu thuẫn sang người, ưu tiên theo năng lực reviewer.

---

### TASK STATEMENT 5.6: Preserve information provenance and handle uncertainty in multi-source synthesis

#### Knowledge

**K5.6.1**
> How source attribution is lost during summarization steps when findings are compressed without preserving claim-source mappings

- **Ý nghĩa:** Qua mỗi bước tóm tắt (subagent tóm tắt tài liệu, coordinator tóm tắt lại, synthesis gộp lại), liên kết "claim này đến từ nguồn nào" bị mất nếu không được giữ một cách tường minh.
- **Vì sao:** Báo cáo cuối có claim mà không có citation, hoặc citation gán nhầm nguồn. Với Scenario 3 (cited reports), đây là lỗi chí mạng vì không kiểm chứng được và mất độ tin cậy.
- **Ví dụ:** Subagent đọc 5 báo cáo và viết "thị trường tăng khoảng 14–18%". Synthesis viết "thị trường tăng 16%" và không còn biết 14% của ai, 18% của ai.
- **Đề thi hỏi thế nào:** Đáp án đúng là **structured claim-source mappings được preserve và merge** (K5.6.2, S5.6.1). Bẫy: "yêu cầu synthesis 'luôn trích dẫn'" trong khi input đã mất nguồn, "thêm bước kiểm tra citation ở cuối".

**K5.6.2**
> The importance of structured claim-source mappings that the synthesis agent must preserve and merge when combining findings

- **Ý nghĩa:** Mỗi finding là một cặp (claim ↔ source) có cấu trúc. Synthesis agent **bắt buộc** giữ các mapping này và **merge** khi gộp: nhiều nguồn cùng ủng hộ một claim thì claim đó có nhiều source.
- **Vì sao:** Provenance được bảo toàn xuyên suốt pipeline. Merge (thay vì chọn một nguồn) còn cho biết mức độ ủng hộ: nhiều nguồn độc lập nghĩa là well-established (gắn với S5.6.2).
- **Ví dụ:** Claim "AI music tools adoption > 40% among indie producers" có source A (survey 2025) và source B (industry report 2025), nên synthesis ghi cả hai.
- **Đề thi hỏi thế nào:** Practice bank Q40: đáp án đúng là **"Require all subagents to output structured claim-source mappings that the synthesis agent must preserve and merge when combining findings from multiple sources"**.

**K5.6.3**
> How to handle conflicting statistics from credible sources: annotating conflicts with source attribution rather than arbitrarily selecting one value

- **Ý nghĩa:** Khi hai nguồn **đáng tin** đưa ra số liệu khác nhau, **giữ cả hai giá trị kèm nguồn** và ghi chú là có mâu thuẫn, không tự chọn một giá trị.
- **Vì sao:** Tự chọn thì ẩn đi sự bất định, có thể chọn sai, và người đọc không biết có tranh luận. Lấy trung bình còn tệ hơn vì tạo ra một con số không nguồn nào nói. Mâu thuẫn thường có lý do (khác phương pháp, khác phạm vi, khác thời điểm) và người đọc cần biết.
- **Ví dụ:** IDC: "thị trường $42B". Gartner: "thị trường $51B". Báo cáo ghi: "Ước tính dao động $42B (IDC, 2025, chỉ phần mềm) đến $51B (Gartner, 2025, gồm dịch vụ)".
- **Đề thi hỏi thế nào:** Đúng là **giữ cả hai kèm attribution, đánh dấu contested**. Bẫy: "chọn nguồn uy tín hơn", "chọn số gần đây hơn" (khi cùng thời điểm), "lấy trung bình", "bỏ cả hai". Exercise 4 bước 5.

**K5.6.4**
> Temporal data: requiring publication/collection dates in structured outputs to prevent temporal differences from being misinterpreted as contradictions

- **Ý nghĩa:** Output có cấu trúc phải có **ngày xuất bản hoặc ngày thu thập dữ liệu**. Hai con số khác nhau có thể đơn giản là **đo ở hai thời điểm khác nhau**, không phải mâu thuẫn.
- **Vì sao:** Thiếu ngày thì synthesis gắn cờ "mâu thuẫn" sai, hoặc tệ hơn là trộn số cũ với số mới. Có ngày thì có thể trình bày đúng: "tăng từ 23% (2023) lên 41% (2025)", tức là một **xu hướng** chứ không phải tranh cãi.
- **Ví dụ:** Nguồn A (2022): 18% doanh nghiệp dùng GenAI. Nguồn B (2025): 65%. Nếu không có ngày, có vẻ như hai nguồn mâu thuẫn. Có ngày thì đây là tăng trưởng.
- **Đề thi hỏi thế nào:** Practice bank Q33: đáp án đúng là **"Require subagents to include publication or data collection dates in their structured outputs."** Bẫy: "đánh dấu là conflict", "chỉ giữ nguồn mới nhất" (mất dữ liệu xu hướng).

#### Skills

**S5.6.1**
> Requiring subagents to output structured claim-source mappings (source URLs, document names, relevant excerpts) that downstream agents preserve through synthesis

- **Ý nghĩa:** Schema output của subagent gồm: claim, **source URL hoặc document name**, **relevant excerpt** (đoạn trích làm bằng chứng). Downstream (synthesis, report) **bảo toàn** chúng.
- **Vì sao:** Excerpt cho phép kiểm chứng nhanh mà không cần mở lại nguồn. Đây là điều kiện cần cho cited report.
- **Ví dụ:** Exercise 4 bước 3: "each finding should include a claim, evidence excerpt, source URL/document name, and publication date. Verify that the synthesis subagent preserves source attribution when combining findings."
- **Đề thi hỏi thế nào:** Practice bank Q40 (D), Q45 (A).

**S5.6.2**
> Structuring reports with explicit sections distinguishing well-established findings from contested ones, preserving original source characterizations and methodological context

- **Ý nghĩa:** Báo cáo có **section riêng**: "Well-established findings" (nhiều nguồn đồng thuận) và "Contested findings" (các nguồn bất đồng). Giữ **cách diễn đạt gốc của nguồn** (nguồn nói "preliminary evidence suggests" thì không viết thành "proves") và **bối cảnh phương pháp** (n, phạm vi, cách đo).
- **Vì sao:** Người đọc phân biệt được đâu là điều chắc chắn và đâu là điều còn tranh luận. Không "nâng cấp" độ chắc chắn của claim qua các bước tóm tắt.
- **Ví dụ:** "## Well-established: AI adoption in visual arts tools rose sharply 2023–2025 (4 sources). ## Contested: Net employment effect on illustrators: −8% (Source A, survey n=900) vs +2% (Source B, labor statistics)."
- **Đề thi hỏi thế nào:** Practice bank Q35: đáp án đúng là **"Instruct the synthesis agent to use explicit sections separating confirmed findings from contested analysis, preserving original source characterizations."** Exercise 4 bước 5.

**S5.6.3**
> Completing document analysis with conflicting values included and explicitly annotated, letting the coordinator decide how to reconcile before passing to synthesis

- **Ý nghĩa:** Document analysis subagent **hoàn tất** phân tích, đưa **cả hai giá trị mâu thuẫn** vào output với annotation rõ ràng. **Coordinator** là bên quyết định cách reconcile (tìm nguồn thứ ba, giữ cả hai, ghi chú) **trước khi** chuyển sang synthesis.
- **Vì sao:** Phân vai đúng: subagent không có cái nhìn toàn cục để phán xử, còn coordinator thì có. Subagent không nên dừng giữa chừng vì gặp mâu thuẫn, cũng không nên tự chọn.
- **Ví dụ:** Output: `{"field": "market_size_2025", "values": [{"v": "$42B", "source": "IDC"}, {"v": "$51B", "source": "Gartner"}], "conflict": true, "note": "scope differs: software-only vs incl. services"}`. Coordinator quyết định giữ cả hai trong mục Contested.
- **Đề thi hỏi thế nào:** Đúng là **include both + annotate + coordinator reconciles**. Bẫy: "subagent chọn nguồn uy tín hơn", "subagent dừng và báo lỗi", "đẩy thẳng sang synthesis để synthesis tự chọn".

**S5.6.4**
> Requiring subagents to include publication or data collection dates in structured outputs to enable correct temporal interpretation

- **Ý nghĩa:** Hiện thực K5.6.4. Field `publication_date` và/hoặc `data_collection_period` là bắt buộc trong schema output.
- **Vì sao:** Giúp diễn giải đúng theo thời gian: xu hướng hay mâu thuẫn, dữ liệu còn hiện hành hay đã cũ.
- **Ví dụ:** `"publication_date": "2025-06", "data_period": "2024-Q1..Q4"`.
- **Đề thi hỏi thế nào:** Practice bank Q33 (D). Practice bank Q16 (Scenario 6): schema cho field bị sửa đổi ghi nhận nhiều giá trị, mỗi giá trị có source location và **effective date**.

**S5.6.5**
> Rendering different content types appropriately in synthesis outputs—financial data as tables, news as prose, technical findings as structured lists—rather than converting everything to a uniform format

- **Ý nghĩa:** Trình bày theo loại nội dung: **financial data dạng bảng**, **tin tức dạng văn xuôi**, **technical findings dạng danh sách có cấu trúc**. Không ép mọi thứ về một format.
- **Vì sao:** Mỗi loại nội dung có cấu trúc tự nhiên riêng. Số liệu tài chính đặt trong văn xuôi khó so sánh. Tin tức chuyển thành bullet mất mạch nhân quả. Format đồng nhất làm giảm khả năng đọc hiểu và có thể làm sai lệch nghĩa.
- **Ví dụ:** Báo cáo "AI in creative industries": bảng doanh thu theo năm, đoạn văn về diễn biến vụ kiện bản quyền, danh sách thông số kỹ thuật của các model.
- **Đề thi hỏi thế nào:** Practice bank Q37: đáp án đúng là **"Update the synthesis agent to render each content type appropriately–financial data as tables, news as prose."** Bẫy: "chuẩn hóa mọi thứ thành bullet cho nhất quán", "chuyển tất cả thành bảng".

#### Minh họa TS 5.6 (minh họa, không có trong Exam Guide)

```json
{
  "agent": "document_analysis",
  "findings": [
    {
      "claim": "Global generative-AI music market reached $42B in 2025",
      "evidence_excerpt": "…the software segment totaled USD 42.1 billion…",
      "source": {"document_name": "IDC Worldwide GenAI Spending Guide", "url": "https://example.org/idc",
                 "page": 14},
      "publication_date": "2026-02-10",
      "data_collection_period": "2025-01..2025-12",
      "methodology": "vendor revenue survey; software only",
      "content_type": "financial"
    },
    {
      "claim": "Global generative-AI music market reached $51B in 2025",
      "evidence_excerpt": "…including professional services, USD 51 billion…",
      "source": {"document_name": "Gartner Market Guide", "url": "https://example.org/gartner", "page": 3},
      "publication_date": "2026-01-22",
      "data_collection_period": "2025",
      "methodology": "analyst estimate; software + services",
      "content_type": "financial"
    }
  ],
  "conflicts": [
    {"topic": "market_size_2025", "values": ["$42B (IDC)", "$51B (Gartner)"],
     "likely_reason": "scope differs", "resolution": "deferred_to_coordinator"}
  ]
}
```

```markdown
# Report: AI in Creative Industries
## Key findings (summary first: S5.1.4)
## Well-established findings
- Adoption of AI tools by visual artists rose from 23% (2023) to 41% (2025) [A, 2023-09][B, 2025-10]
## Contested findings
| Metric | Value | Source | Date | Method |
|---|---|---|---|---|
| Market size 2025 | $42B | IDC | 2026-02 | software only |
| Market size 2025 | $51B | Gartner | 2026-01 | software + services |
## News (prose)
In March 2026, the court in … ruled that …
## Technical findings (structured list)
- Model X: 48 kHz output, 3-min max duration, licensed training data
## Coverage (TS 5.3)
- Film production: gap (database unavailable)
```

**Tóm tắt TS 5.6:** Provenance bị mất qua các bước tóm tắt nếu không có structured claim-source mapping (URL hoặc tên tài liệu, excerpt, ngày). Synthesis phải giữ và merge các mapping này. Gặp mâu thuẫn thì giữ cả hai giá trị kèm nguồn và để coordinator quyết định. Khác biệt do thời điểm thì dùng ngày tháng để phân biệt với mâu thuẫn thật. Báo cáo tách established và contested, giữ cách diễn đạt gốc, và render theo loại nội dung.

---

## PHẦN 3. SAMPLE QUESTIONS CHÍNH THỨC CỦA DOMAIN 5

### Sample Question 3 (Scenario: Customer Support Resolution Agent) → TS 5.2

**Bối cảnh scenario:** Agent hỗ trợ khách hàng xây bằng Claude Agent SDK, xử lý returns, billing disputes, account issues, dùng MCP tools `get_customer`, `lookup_order`, `process_refund`, `escalate_to_human`. Mục tiêu 80%+ first-contact resolution, đồng thời biết khi nào cần escalate.

**Câu hỏi (nguyên văn):**
> Your agent achieves 55% first-contact resolution, well below the 80% target. Logs show it escalates straightforward cases (standard damage replacements with photo evidence) while attempting to autonomously handle complex situations requiring policy exceptions. What's the most effective way to improve escalation calibration?

*Dịch:* Agent đạt 55% FCR, thấp hơn nhiều so với mục tiêu 80%. Log cho thấy nó escalate các case đơn giản (thay thế hàng hỏng tiêu chuẩn có ảnh chứng minh) nhưng lại tự xử lý các tình huống phức tạp cần policy exception. Cách hiệu quả nhất để cải thiện escalation calibration là gì?

**Các phương án:**
- **A.** Add explicit escalation criteria to your system prompt with few-shot examples demonstrating when to escalate versus resolve autonomously. *(Thêm tiêu chí escalate tường minh vào system prompt, kèm few-shot examples minh họa khi nào escalate và khi nào tự giải quyết.)*
- **B.** Have the agent self-report a confidence score (1-10) before each response and automatically route requests to humans when confidence falls below a threshold. *(Cho agent tự báo cáo confidence 1–10 trước mỗi phản hồi và tự động chuyển sang người khi dưới ngưỡng.)*
- **C.** Deploy a separate classifier model trained on historical tickets to predict which requests need escalation before the main agent begins processing. *(Triển khai một classifier riêng huấn luyện trên ticket lịch sử để dự đoán request nào cần escalate trước khi agent chính xử lý.)*
- **D.** Implement sentiment analysis to detect customer frustration levels and automatically escalate when negative sentiment exceeds a threshold. *(Dùng sentiment analysis phát hiện mức độ bực bội và tự động escalate khi vượt ngưỡng.)*

**Đáp án đúng: A.**

**Giải thích từng phương án (dịch đầy đủ từ Exam Guide):**
- **A đúng:** Thêm tiêu chí escalate tường minh kèm few-shot examples giải quyết trực tiếp root cause là **ranh giới quyết định không rõ ràng**. Đây là phản ứng đầu tiên tương xứng, trước khi thêm hạ tầng.
- **B sai:** Self-reported confidence của LLM **calibrate kém**. Agent **đã đang tự tin sai** ở các case khó (nó tự xử lý case cần policy exception), nên ngưỡng theo self-confidence không bắt được đúng các case cần escalate.
- **C sai:** **Over-engineered**: cần labeled data và hạ tầng ML trong khi tối ưu prompt **còn chưa được thử**.
- **D sai:** Giải quyết **một vấn đề khác hẳn**. Sentiment **không tương quan** với độ phức tạp của case, mà độ phức tạp (cần policy exception hay không) mới là vấn đề thực sự.

**Bài học rút ra:** (1) chẩn đoán root cause từ log (ranh giới mơ hồ theo cả hai chiều), (2) chọn biện pháp tương xứng, rẻ, sửa đúng gốc, (3) loại các proxy không đáng tin (self-confidence, sentiment), (4) loại phương án hạ tầng nặng khi chưa thử prompt.

---

### Sample Question 8 (Scenario: Multi-Agent Research System) → TS 5.3

**Bối cảnh scenario:** Coordinator agent giao việc cho các subagent chuyên biệt (web search, document analysis, synthesis, report generation) để tạo báo cáo nghiên cứu có trích dẫn.

**Câu hỏi (nguyên văn):**
> The web search subagent times out while researching a complex topic. You need to design how this failure information flows back to the coordinator agent. Which error propagation approach best enables intelligent recovery?

*Dịch:* Web search subagent bị timeout khi nghiên cứu một chủ đề phức tạp. Bạn cần thiết kế cách thông tin lỗi này chảy ngược về coordinator. Cách error propagation nào cho phép recover thông minh nhất?

**Các phương án:**
- **A.** Return structured error context to the coordinator including the failure type, the attempted query, any partial results, and potential alternative approaches. *(Trả về cho coordinator error context có cấu trúc gồm loại lỗi, query đã thử, partial results nếu có, và các cách tiếp cận thay thế.)*
- **B.** Implement automatic retry logic with exponential backoff within the subagent, returning a generic "search unavailable" status only after all retries are exhausted. *(Retry tự động với exponential backoff trong subagent, chỉ trả status chung "search unavailable" sau khi hết lượt retry.)*
- **C.** Catch the timeout within the subagent and return an empty result set marked as successful. *(Bắt timeout trong subagent và trả về tập kết quả rỗng được đánh dấu thành công.)*
- **D.** Propagate the timeout exception directly to a top-level handler that terminates the entire research workflow. *(Đẩy exception timeout thẳng lên handler cấp cao nhất, handler này dừng toàn bộ research workflow.)*

**Đáp án đúng: A.**

**Giải thích từng phương án (dịch đầy đủ từ Exam Guide):**
- **A đúng:** Structured error context cho coordinator thông tin cần thiết để ra quyết định recover thông minh: **retry với query đã sửa**, **thử cách tiếp cận khác**, hoặc **tiếp tục với partial results**.
- **B sai:** Status chung chung **che mất context có giá trị** đối với coordinator và ngăn quyết định có thông tin. *(Ghi chú thêm: phần "retry với backoff trong subagent" tự nó không sai và khớp với local recovery ở S5.3.3. Cái sai là output cuối cùng là generic status.)*
- **C sai:** **Suppress lỗi** bằng cách đánh dấu thất bại là thành công. Cách này **ngăn mọi khả năng recover** và có nguy cơ tạo ra output nghiên cứu không đầy đủ (mà trông như đầy đủ).
- **D sai:** **Dừng toàn bộ workflow một cách không cần thiết** trong khi các chiến lược recover có thể đã thành công.

**Bài học rút ra:** Bốn thành phần của structured error (failure type, attempted query, partial results, alternatives). Hai anti-pattern đối xứng (suppress và terminate). Generic status là một dạng che giấu tinh vi.

*Sample Q7 (Domain 1: coordinator decomposition quá hẹp) và Sample Q9 (Domain 2: scoped verify_fact tool) cùng scenario 3 nhưng thuộc domain khác. Hỏi domain-1 và domain-2 agent nếu cần.*

---

## PHẦN 4. PREPARATION EXERCISES LIÊN QUAN ĐẾN DOMAIN 5

### Exercise 1: Build a Multi-Tool Agent with Escalation Logic (Domains 1, 2, 5)
**Objective:** Practice designing an agentic loop with tool integration, structured error handling, and escalation patterns.

| Bước | Nội dung (theo Exam Guide) | Domain chính | Dạy gì cho Domain 5 | Cần verify gì |
|---|---|---|---|---|
| 1 | Define 3-4 MCP tools with detailed descriptions that clearly differentiate each tool's purpose, expected inputs, and boundary conditions. Include at least two tools with similar functionality that require careful description to avoid selection confusion. | D2 | Gián tiếp: tool chọn đúng thì context ít rác (ít tool result sai). | Với request mơ hồ, agent chọn đúng tool (ví dụ `get_customer` vs `lookup_order`). |
| 2 | Implement an agentic loop that checks stop_reason to determine whether to continue tool execution or present the final response. Handle both "tool_use" and "end_turn" stop reasons correctly. | D1 | K5.1.4: mỗi vòng lặp gửi lại history đầy đủ, gồm tool_use và tool_result. Đây là chỗ thực hành trim tool output (S5.1.3). | Loop dừng đúng ở `end_turn` và tiếp tục ở `tool_use`. History được truyền đầy đủ mỗi request. |
| 3 | Add structured error responses to your tools: include errorCategory (transient/validation/permission), isRetryable boolean, and human-readable descriptions. Test that the agent handles each error type appropriately (retrying transient errors, explaining business errors to the user). | D2 + D5 | TS 5.3: phân loại lỗi, local recovery cho transient (S5.3.3), không retry lỗi nghiệp vụ, không dùng generic status (K5.3.3). | Transient thì retry. Validation hoặc business thì giải thích cho khách, không retry. Permission thì không retry và có thể escalate (không tiến triển được, K5.2.1). |
| 4 | Implement a programmatic hook that intercepts tool calls to enforce a business rule (e.g., blocking operations above a threshold amount), redirecting to an escalation workflow when triggered. | D1 + D5 | TS 5.2: escalation khi vượt thẩm quyền. Phân biệt: quy tắc cứng thì hook (deterministic), judgment thì criteria + few-shot. | Refund vượt ngưỡng bị chặn và chuyển sang escalation kèm structured handoff (customer ID, amount, root cause, recommended action). |
| 5 | Test with multi-concern messages (e.g., requests involving multiple issues) and verify the agent decomposes the request, handles each concern, and synthesizes a unified response. | D1 + D5 | S5.1.2: per-issue structured layer. S5.1.1: case facts cho từng issue. | Không trộn số liệu giữa các issue. Mỗi concern có trạng thái riêng. Câu trả lời cuối bao phủ đủ mọi concern. |

**Domains reinforced:** Domain 1, Domain 2, Domain 5.

### Exercise 3: Build a Structured Data Extraction Pipeline (Domains 4, 5)
**Objective:** Practice designing JSON schemas, using tool_use for structured output, implementing validation-retry loops, and designing batch processing strategies.

| Bước | Nội dung (theo Exam Guide) | Domain chính | Dạy gì cho Domain 5 | Cần verify gì |
|---|---|---|---|---|
| 1 | Define an extraction tool with a JSON schema containing required and optional fields, an enum with an "other" + detail string pattern, and nullable fields for information that may not exist in source documents. Process documents where some fields are absent and verify the model returns null rather than fabricating values. | D4 | Nền cho reliability: null tường minh thay vì bịa giúp reviewer biết field nào thiếu thật. | Field vắng mặt trả `null`, không bịa giá trị. |
| 2 | Implement a validation-retry loop: when Pydantic or JSON schema validation fails, send a follow-up request including the document, the failed extraction, and the specific validation error. Track which errors are resolvable via retry (format mismatches) versus which are not (information absent from source). | D4 | Tương tự K5.3.2: phân biệt lỗi sửa được với "không có thông tin". Lỗi không sửa được nên đưa sang human review. | Lỗi format được sửa sau retry. Lỗi "thông tin không có trong nguồn" không bị retry vô ích. |
| 3 | Add few-shot examples demonstrating extraction from documents with varied formats (e.g., inline citations vs bibliographies, narrative descriptions vs structured tables) and verify improved handling of structural variety. | D4 | Gián tiếp: cải thiện accuracy ở các segment khó (K5.5.1). | Accuracy tăng trên các format đa dạng. |
| 4 | Design a batch processing strategy: submit a batch of 100 documents using the Message Batches API, handle failures by custom_id, resubmit failed documents with modifications (e.g., chunking oversized documents), and calculate total processing time relative to SLA constraints. | D4 | Gián tiếp: xử lý lỗi theo từng item (custom_id), không làm hỏng cả batch, tương tự K5.3.4 (không terminate toàn bộ). | Tài liệu lỗi được resubmit đúng. Tổng thời gian nằm trong SLA. |
| **5** | **Implement a human review routing strategy: have the model output field-level confidence scores, route low-confidence extractions to human review, and analyze accuracy by document type and field to verify consistent performance.** | **D5** | **TS 5.5 toàn bộ:** field-level confidence (K5.5.3, S5.5.3), routing low-confidence (S5.5.4), phân tích theo doc type × field (K5.5.1, S5.5.2). Mở rộng: calibrate threshold bằng labeled set, stratified sampling nhóm high-confidence. | Schema có confidence từng field. Threshold được calibrate trên validation set. Bảng accuracy theo doc_type × field không có segment nào bị che bởi aggregate. Extraction low-confidence hoặc có nguồn mâu thuẫn đến được reviewer. |

**Domains reinforced:** Domain 4, Domain 5.

### Exercise 4: Design and Debug a Multi-Agent Research Pipeline (Domains 1, 2, 5)
**Objective:** Practice orchestrating subagents, managing context passing, implementing error propagation, and handling synthesis with provenance tracking.

| Bước | Nội dung (theo Exam Guide) | Domain chính | Dạy gì cho Domain 5 | Cần verify gì |
|---|---|---|---|---|
| 1 | Build a coordinator agent that delegates to at least two subagents (e.g., web search and document analysis). Ensure the coordinator's allowedTools includes "Task" and that each subagent receives its research findings directly in its prompt rather than relying on automatic context inheritance. | D1 | S5.4.3 và S5.1.6: context được truyền tường minh vào prompt subagent (không tự kế thừa). | `allowedTools` có `"Task"`. Subagent nhận đủ context qua prompt. |
| 2 | Implement parallel subagent execution by having the coordinator emit multiple Task tool calls in a single response. Measure the latency improvement compared to sequential execution. | D1 | Gián tiếp: nhiều kết quả song song dẫn đến input gộp dài, cần S5.1.4 (key findings ở đầu, section header). | Latency giảm so với chạy tuần tự. |
| **3** | **Design structured output for subagents that separates content from metadata: each finding should include a claim, evidence excerpt, source URL/document name, and publication date. Verify that the synthesis subagent preserves source attribution when combining findings.** | **D5** | K5.6.1, K5.6.2, S5.6.1, S5.6.4, S5.1.5. | Mọi claim trong báo cáo cuối truy ngược được về nguồn kèm excerpt và ngày. Không có claim "mồ côi". |
| **4** | **Implement error propagation: simulate a subagent timeout and verify the coordinator receives structured error context (failure type, attempted query, partial results). Test that the coordinator can proceed with partial results and annotate the final output with coverage gaps.** | **D5** | K5.3.1–K5.3.4, S5.3.1, S5.3.4. Sample Q8. | Error object đủ field. Coordinator không dừng toàn bộ. Báo cáo có mục coverage ghi rõ gap. Không có empty-as-success. |
| **5** | **Test with conflicting source data (e.g., two credible sources with different statistics) and verify the synthesis output preserves both values with source attribution rather than arbitrarily selecting one, and structures the report to distinguish well-established from contested findings.** | **D5** | K5.6.3, S5.6.2, S5.6.3. | Cả hai giá trị xuất hiện kèm nguồn. Có section established và contested. Không lấy trung bình hay chọn đại một giá trị. |

**Domains reinforced:** Domain 1, Domain 2, Domain 5.

**Từ mục "How to Prepare" (Section 7):**
- *"Study context management patterns: practice extracting structured facts from verbose tool outputs, implementing scratchpad files for long sessions, and designing subagent delegation to manage context limits."* (TS 5.1, 5.4)
- *"Review escalation and human-in-the-loop patterns: understand when to escalate (policy gaps, customer requests, inability to progress) versus resolve autonomously. Practice designing human review workflows with confidence-based routing."* (TS 5.2, 5.5)

---

## PHẦN 5. APPENDIX ITEMS THUỘC DOMAIN 5

### 5.1 Technologies and Concepts liên quan
| Mục trong Appendix | Phần liên quan đến D5 | TS |
|---|---|---|
| **Context window management:** token budgets, progressive summarization, lost-in-the-middle, context extraction, scratchpad files | Toàn bộ mục này thuộc D5 | 5.1, 5.4 |
| **Confidence scoring:** field-level confidence, calibration with labeled validation sets, stratified sampling | Toàn bộ mục này thuộc D5 | 5.5 |
| **Session management:** resumption, fork_session, named sessions, session context isolation | Resume và crash recovery, context isolation của subagent | 5.4 (và D1 TS 1.7) |
| **Claude Code:** … `/compact`, `--resume`, fork_session, Explore subagent | `/compact` (S5.4.5), Explore subagent (K5.4.3) | 5.4 (và D3) |
| **Claude Agent SDK:** … hooks (PostToolUse, tool call interception), subagent spawning via Task tool | PostToolUse để trim tool output, hook để chuyển sang escalation, Task để delegate | 5.1, 5.2, 5.4 (và D1) |
| **MCP:** … isError flag | Phân biệt lỗi với kết quả hợp lệ | 5.3 (và D2) |
| **Few-shot prompting:** ambiguous scenarios… | Few-shot cho escalation criteria | 5.2 (và D4) |
| **JSON Schema:** … nullable | Null thay vì bịa, multi-value kèm nguồn | 5.5, 5.6 (và D4) |

### 5.2 In-scope topics thuộc Domain 5
| Topic | Domain | TS tương ứng |
|---|---|---|
| Subagent context management (explicit passing, state persistence, crash-recovery manifests) | 1, 5 | 5.1 (S5.1.5, S5.1.6), 5.4 (K5.4.4, S5.4.3, S5.4.4) |
| Error handling and propagation (structured errors, error categories, local recovery) | 2, 5 | 5.3 |
| Escalation decision-making (explicit criteria, customer preference, policy gaps) | 5 | 5.2 |
| Context window optimization (trimming, fact extraction, position-aware ordering) | 5 | 5.1 |
| Human review workflows (calibration, stratified sampling, segmentation) | 5 | 5.5 |
| Information provenance (claim-source mapping, temporal data, conflicts, coverage gaps) | 5 | 5.6 (và 5.3 cho coverage gaps) |

### 5.3 Out-of-scope dùng để loại distractor
Out-of-scope (sẽ KHÔNG xuất hiện như nội dung cần biết): **embeddings / vector DB details**, **token counting / tokenization**, fine-tuning or training custom models, prompt caching implementation details, rate limiting and pricing calculations, streaming. Hệ quả cho làm bài (suy luận): phương án dựa trên "vector database / semantic embedding retrieval" (practice bank Q48, Q76, Q79, Q156) hoặc "fine-tune / train classifier" gần như luôn là distractor trong câu D5.

---

## PHẦN 6. DECISION RULES VÀ EXAM TRAPS

### 6.1 Bảng đầy đủ
| Khi câu hỏi nói về… | Chọn | Phương án sai thường gặp | TS / nguồn |
|---|---|---|---|
| Số tiền, ngày, mã đơn bị mất hoặc mờ sau hội thoại dài | **Persistent "case facts" block** trong mọi prompt, nằm ngoài phần history được tóm tắt | Prompt tóm tắt tốt hơn, context window lớn hơn, vector DB | K5.1.1, S5.1.1 |
| History dài, cần giữ ngữ cảnh cũ | **Hybrid:** tóm tắt phần cũ (trích key conclusions tường minh) + giữ nguyên văn phần gần | Sliding window thuần, tăng window, vector retrieval | practice bank Q76, Q79 |
| Thông tin bền vững và thông tin tạm thời lẫn nhau | **Tách block bền vững ra đầu context**, chỉ trim hoặc tóm tắt phần tạm | Tóm tắt tất cả mỗi N turn | practice bank Q156 |
| Model "quên" điều vừa nói dù hội thoại ngắn | **Thiếu prior messages trong `messages` array** | Cần session_id, cần vector DB, vượt context | K5.1.4, practice bank Q77 |
| Session nhiều issue | **Structured layer riêng cho từng issue** | Một running summary | S5.1.2 |
| Tool output phình (40+ field, 5 field liên quan) | **Trim còn field liên quan trước khi tích lũy** | Giữ toàn bộ payload, prose summary, vector DB | K5.1.3, S5.1.3, practice bank Q48 |
| Phát hiện ở giữa input dài bị bỏ sót | **Key findings summary ở đầu + section header** | "Đọc kỹ", lặp instruction, model lớn hơn | K5.1.2, S5.1.4 |
| Downstream có context budget nhỏ | **Upstream trả structured data** (key facts, citations, relevance scores) | Full transcript, reasoning chain | S5.1.6 |
| Synthesis cần thông tin để trích dẫn và diễn giải | **Subagent output kèm metadata** (date, source location, methodology) | Synthesis tự tra lại | S5.1.5, practice bank Q45 |
| Khách đòi gặp người rõ ràng | **Escalate ngay**, không điều tra trước | "Check account trước", "hỏi thêm một câu", "đề nghị tự giải quyết" | K5.2.2, S5.2.2, practice bank Q49 |
| Khách bực, vấn đề đơn giản trong khả năng | **Ghi nhận cảm xúc + đề nghị giải quyết; escalate nếu khách nhắc lại** | Escalate vì sentiment | S5.2.3 |
| Policy im lặng hoặc mơ hồ (competitor price match) | **Escalate (policy gap)** | Tự sáng tác ngoại lệ, từ chối | S5.2.4 |
| Case phức tạp nhưng nằm trong policy | **Tự giải quyết** | Escalate vì "phức tạp" | K5.2.1 |
| Escalation calibration kém | **Explicit criteria + few-shot trong system prompt** | Self-confidence, sentiment, classifier riêng | S5.2.1, Sample Q3 |
| Thiết kế trigger escalate | **Khách yêu cầu / policy exception / không tiến triển** | Rules engine theo loại issue, đếm 3 tool fail, sentiment | K5.2.1, practice bank Q50 |
| Lookup trả nhiều khách khớp | **Hỏi thêm định danh** | Chọn gần nhất hoặc khả năng cao nhất | K5.2.4, S5.2.5 |
| Quy tắc nghiệp vụ phải được đảm bảo tuyệt đối (ngưỡng tiền) | **Programmatic hook → escalation** (D1) | Chỉ dựa vào prompt | Exercise 1, Sample Q1 (D1) |
| Subagent thất bại | **Structured error context** (type, attempted query, partial results, alternatives) | Generic "unavailable", empty-as-success, dừng toàn bộ workflow | K5.3.1, Sample Q8 |
| Timeout vs 0 kết quả | **Access failure ≠ valid empty result** | Gộp làm một | K5.3.2, S5.3.2 |
| Lỗi transient | **Subagent recover tại chỗ**, chỉ propagate lỗi không giải quyết được, kèm những gì đã thử và partial results | Propagate mọi lỗi, nuốt lỗi, retry cả lỗi validation | S5.3.3, practice bank Q116 |
| Lỗi đồng nhất "Operation failed" | **errorCategory + isRetryable + description** (D2) | Few-shot đoán lỗi, tool analyze_error | K5.3.3, practice bank Q65 |
| Một số nguồn không khả dụng, đi tiếp | **Synthesis có coverage annotations** | Im lặng bỏ chủ đề | S5.3.4 |
| Gap có thể lấp (nguồn vẫn truy cập được) | **Coordinator re-delegate targeted queries** rồi synthesize lại (D1) | Chỉ ghi chú gap trong báo cáo, cho synthesis tự search | practice bank Q66, Q111 |
| Session dài nói "typical patterns" thay cho class cụ thể | **Context degradation** → scratchpad, subagent, phase summary, `/compact` | "Prompt cụ thể hơn", auto-clear, model lớn hơn | K5.4.1, practice bank Q7 |
| Khám phá dài dòng, agent kém dần sau N file | **Subagent cho câu hỏi cụ thể; main agent điều phối** | `/clear` + đọc lại, chỉ dùng Grep, báo cáo + clear sạch | S5.4.1, practice bank Q62 |
| Chuyển phase khám phá | **Tóm tắt phase trước → spawn subagent kèm summary trong initial context** | Spawn không context, đưa full transcript | S5.4.3, practice bank Q5, Q9 |
| Context đầy discovery output | **`/compact`** (kèm scratchpad) | `/clear` (mất hết) | S5.4.5 |
| Crash giữa chừng trong hệ multi-agent | **State export → manifest → load khi resume → inject vào prompt** | Chạy lại từ đầu | K5.4.4, S5.4.4 |
| "97% accuracy, bỏ human review?" | **Kiểm tra theo doc type × field trước** | Tin con số tổng | K5.5.1, K5.5.4, practice bank Q27 |
| Đo lỗi và phát hiện lỗi mới ở nhóm high-confidence | **Stratified random sampling** liên tục | Hạ threshold, re-extract lần 2, heuristic rules | K5.5.2, S5.5.1, practice bank Q85 |
| Phân bổ reviewer có hạn | **Field-level confidence calibrated bằng labeled validation set** | Random 20%, chỉ review field rỗng, heuristic format | K5.5.3, practice bank Q17 |
| Thiết kế output tool extraction cho routing | **Confidence từng field + `requires_review` theo threshold đã kiểm chứng + `review_reasons`** | Aggregate score, raw score + few-shot | S5.5.3, practice bank Q117 |
| Tài liệu nguồn mâu thuẫn hoặc mơ hồ | **Route sang người** | Model tự chọn | S5.5.4 |
| Attribution bị mất trong synthesis | **Structured claim-source mapping** (URL, tên tài liệu, excerpt) được giữ và merge | Tóm tắt tự do, "nhắc trích dẫn" | K5.6.1, K5.6.2, S5.6.1, practice bank Q40 |
| Hai nguồn đáng tin bất đồng | **Giữ cả hai kèm nguồn, coordinator reconcile, báo cáo tách contested và established** | Chọn một, lấy trung bình | K5.6.3, S5.6.2, S5.6.3, practice bank Q35 |
| "Mâu thuẫn" do khác năm | **Yêu cầu publication/collection date** | Gắn cờ conflict, giữ nguồn mới nhất | K5.6.4, S5.6.4, practice bank Q33 |
| Nội dung trộn nhiều loại | **Financial → bảng, news → văn xuôi, technical → danh sách** | Một format đồng nhất | S5.6.5, practice bank Q37 |

### 6.2 Meta rules chọn đáp án cho Domain 5
1. **Sửa root cause, bước đầu tương xứng** (Sample Q3). Nếu vấn đề là ranh giới mơ hồ thì làm rõ ranh giới (criteria + few-shot) trước khi xây hạ tầng. "Separate classifier", "train model", "vector DB" thường là over-engineering.
2. **Có cấu trúc thắng văn bản tự do.** Case facts block, structured error, claim-source mapping, manifest, requires_review + review_reasons. Khi một phương án là "structured" và một phương án là "prose summary", gần như luôn chọn structured.
3. **Không che giấu.** Mọi phương án làm mất thông tin về lỗi, khoảng trống, mâu thuẫn hay bất định đều sai: empty-as-success, generic status, chọn đại một giá trị, bỏ chủ đề không ghi chú.
4. **Không dùng proxy không đáng tin.** Sentiment không đo độ phức tạp. Self-reported confidence thô không đo xác suất đúng. Aggregate accuracy không chứng minh từng segment. Confidence chỉ dùng được khi **field-level và đã calibrate bằng labeled data**.
5. **"Tăng tài nguyên" hiếm khi là đáp án.** Context window lớn hơn, model tier cao hơn, max_tokens lớn hơn không sửa được lost in the middle, degradation hay mất provenance.
6. **Không cực đoan khi xử lý lỗi.** Không nuốt lỗi, cũng không giết cả workflow. Đáp án đúng nằm ở giữa: recover tại chỗ, propagate có cấu trúc, đi tiếp với partial results kèm ghi chú.
7. **Tôn trọng ý muốn tường minh của khách** (escalate ngay), nhưng **không coi cảm xúc là yêu cầu** (đề nghị giải quyết trước).
8. **Không đoán khi danh tính mơ hồ.** Nhiều kết quả khớp thì hỏi thêm định danh.
9. **Phân vai đúng.** Subagent báo cáo đầy đủ (kể cả mâu thuẫn và lỗi). Coordinator quyết định (reconcile, retry, đi tiếp). Con người quyết định ngoại lệ policy và các case mâu thuẫn mà model không tự giải quyết được.
10. **Prompt vs code:** calibrate một judgment thì dùng prompt (criteria + few-shot). Đảm bảo tuyệt đối một quy tắc có hậu quả tài chính thì dùng programmatic hook hoặc prerequisite (D1, Sample Q1).
11. **Đọc kỹ triệu chứng để chẩn đoán:** "typical patterns" nghĩa là context degradation. "Quên điều vừa nói trong hội thoại ngắn" nghĩa là thiếu history. "Phát hiện giữa bị bỏ sót" nghĩa là lost in the middle. "Hai số khác nhau ở hai năm" nghĩa là temporal, không phải conflict.

---

## PHẦN 7. CROSS-DOMAIN LINKS

| Chủ đề Domain 5 | Liên kết | Ghi chú |
|---|---|---|
| Structured error (TS 5.3) | **Domain 2 TS 2.2**: MCP `isError`, `errorCategory` (transient/validation/permission), `isRetryable` | D2 lo error ở **cấp tool**, D5 lo **propagation giữa các agent**. Practice bank Q65 là câu D2, Sample Q8 là câu D5. |
| Escalation qua hook, structured handoff (TS 5.2) | **Domain 1 TS 1.4 / 1.5**: hooks chặn tool call vượt ngưỡng rồi chuyển sang escalation; structured handoff cho người | Exercise 1 bước 4. Practice bank Q47, Q51 (handoff gồm customer ID, root cause, amount, recommended action). |
| Codebase exploration (TS 5.4) | **Domain 3 TS 3.4**: Explore subagent, plan mode vs direct execution | Plan mode cho thay đổi lớn (Sample Q5, D3). |
| Resume và session (TS 5.4) | **Domain 1 TS 1.7**: `--resume` vs fresh session kèm structured summary, fork_session | Practice bank Q60: context cũ lỗi thời thì dùng session mới kèm structured summary và gọi lại tool. |
| Field-level confidence, nullable, validation (TS 5.5) | **Domain 4 TS 4.3 / 4.4 / 4.6**: structured output qua tool_use và JSON schema, validation-retry loops, multi-pass review | Exercise 3. Schema thiết kế ở D4, routing và calibration ở D5. |
| Truyền context cho subagent kèm metadata (TS 5.1, 5.4, 5.6) | **Domain 1 TS 1.3**: subagent không tự kế thừa context, phải truyền tường minh trong prompt; `allowedTools` có `"Task"` | Exercise 4 bước 1. |
| Coverage gap có thể lấp | **Domain 1**: iterative refinement, coordinator re-delegate | Practice bank Q66, Q111. Sample Q7 (decomposition quá hẹp) là D1. |
| Few-shot cho escalation | **Domain 4**: few-shot prompting cho ambiguous scenarios | Kỹ thuật thuộc D4, ứng dụng thuộc D5. |

Muốn đi sâu phần còn lại: hỏi **domain-1 agent** (orchestration, hooks, sessions), **domain-2 agent** (MCP errors, tool descriptions), **domain-3 agent** (Claude Code, `/compact` trong workflow, Explore subagent, plan mode), **domain-4 agent** (schema, validation-retry, few-shot, batch).

---

## PHẦN 8. CHECKLIST TỰ HỌC VÀ LUYỆN TẬP

### TS 5.1: Conversation context
- [ ] Giải thích được vì sao progressive summarization làm mờ số tiền, phần trăm, ngày tháng và kỳ vọng của khách.
- [ ] Viết được một case facts block và giải thích vì sao nó nằm **ngoài** summarized history và có trong **mọi** prompt.
- [ ] Thiết kế được per-issue layer cho phiên nhiều vấn đề.
- [ ] Viết được wrapper hoặc hook trim output của `lookup_order` xuống còn field liên quan, và nói được vì sao phải trim **trước** khi tích lũy.
- [ ] Giải thích lost in the middle, và biết hai biện pháp: key findings ở đầu, section header.
- [ ] Nắm được rằng API stateless nên phải gửi history đầy đủ (practice bank Q77).
- [ ] Phân biệt được "summarization bị cấm" (sai) với "fact quan trọng không được chỉ nằm trong summary" (đúng) (practice bank Q76, Q79, Q156).
- [ ] Liệt kê được metadata subagent phải trả về: date, source location, methodology. Biết khi nào sửa upstream để trả structured data.

### TS 5.2: Escalation
- [ ] Thuộc ba trigger: customer request, policy exception/gap, inability to progress. Biết rằng "complex" **không** phải trigger.
- [ ] Phân biệt được "đòi gặp người" (escalate ngay) với "bực bội" (ghi nhận, đề nghị giải quyết, escalate nếu khách nhắc lại).
- [ ] Giải thích được vì sao sentiment và self-confidence là proxy không đáng tin (Sample Q3 B, D).
- [ ] Viết được escalation criteria kèm 4 few-shot examples (hàng hỏng có ảnh, price match đối thủ, đòi người, bực vì giao trễ).
- [ ] Nhận ra policy gap (competitor price match) và chọn escalate thay vì tự diễn giải hoặc từ chối.
- [ ] Biết hỏi thêm định danh khi có nhiều kết quả khớp.
- [ ] Phân biệt được prompt criteria (judgment) với programmatic hook (quy tắc cứng).

### TS 5.3: Error propagation
- [ ] Thuộc bốn thành phần của structured error: failure type, attempted query, partial results, alternatives.
- [ ] Phân biệt được access failure với valid empty result, và viết được JSON cho cả hai.
- [ ] Giải thích được vì sao "search unavailable" là che giấu, và vì sao retry với backoff tự nó không sai.
- [ ] Nhận diện được hai anti-pattern: empty-as-success và terminate whole workflow.
- [ ] Thiết kế được local recovery (transient) và propagate (không giải quyết được).
- [ ] Viết được mục coverage annotations. Phân biệt khi nào chỉ ghi chú gap với khi nào coordinator re-delegate (practice bank Q66, Q111).

### TS 5.4: Codebase exploration
- [ ] Nhận diện được triệu chứng context degradation ("typical patterns", câu trả lời không nhất quán).
- [ ] Biết dùng scratchpad file: ghi gì, khi nào đọc lại.
- [ ] Biết spawn subagent cho câu hỏi **cụ thể** trong khi main agent điều phối (practice bank Q62).
- [ ] Biết tóm tắt phase rồi inject vào initial context của subagent mới (practice bank Q5, Q9).
- [ ] Thiết kế được manifest cho crash recovery (export, load, inject).
- [ ] Phân biệt `/compact`, `/clear`, `--resume` và fresh session kèm summary.

### TS 5.5: Human review và calibration
- [ ] Giải thích được vì sao 97% aggregate có thể che giấu segment yếu, và biết phân tích theo doc_type × field.
- [ ] Giải thích được stratified random sampling dùng để làm gì (đo error rate high-confidence, phát hiện novel patterns) và vì sao phải phân tầng.
- [ ] Biết calibrate threshold từng field bằng labeled validation set.
- [ ] Phân biệt được practice bank Q17 (phân bổ reviewer: calibrated confidence) với Q85 (đo và phát hiện lỗi high-confidence: stratified sampling).
- [ ] Thiết kế được output gồm `confidence` từng field, `requires_review` và `review_reasons` (practice bank Q117).
- [ ] Route được cả low-confidence **và** nguồn mâu thuẫn sang người.

### TS 5.6: Provenance và uncertainty
- [ ] Giải thích được attribution bị mất qua các bước tóm tắt thế nào.
- [ ] Viết được schema finding gồm claim, evidence excerpt, source URL/document name, publication date, methodology.
- [ ] Xử lý được hai nguồn mâu thuẫn: giữ cả hai kèm nguồn, coordinator reconcile, mục contested.
- [ ] Phân biệt được mâu thuẫn thật với khác biệt thời gian.
- [ ] Cấu trúc được báo cáo gồm key findings, established, contested, coverage.
- [ ] Render đúng loại nội dung: bảng, văn xuôi, danh sách.

### Luyện tập
**Làm lại sample questions chính thức:** Sample Q3 (TS 5.2) và Sample Q8 (TS 5.3). Với mỗi phương án sai, tự nói được lý do sai mà không nhìn đáp án.

**Practice bank** (`labs/claude_study/ccar-f/CCAR-F_Questions_and_Answers.txt`, đáp án trong `[ ]`):
| TS | Câu nên làm |
|---|---|
| 5.1 | Q48 (trim fields), Q76 và Q79 (progressive/hybrid summarization), Q77 (thiếu messages history), Q156 (story bible), Q45 (tách content với metadata) |
| 5.2 | Q49 (đòi người NOW → escalate ngay), Q50 (ba trigger), Q47 và Q51 (structured handoff, giao thoa D1) |
| 5.3 | Q116 (retry transient tại chỗ, trả validation error ngay), Q65 (structured error metadata, giao thoa D2), Q66 và Q111 (gap → re-delegate, giao thoa D1) |
| 5.4 | Q7 (scratchpad), Q62 (subagent cho câu hỏi cụ thể), Q5 và Q9 (tóm tắt phase rồi spawn subagent), Q60 (fresh session kèm structured summary, giao thoa D1) |
| 5.5 | Q17 (field-level calibrated confidence), Q27 (accuracy theo segment), Q85 (stratified sampling), Q117 (requires_review + review_reasons) |
| 5.6 | Q16 (multi-value kèm source và effective date), Q33 (publication dates), Q35 (established vs contested), Q37 (render theo content type), Q40 (claim-source mappings) |

Gợi ý Grep thêm trong practice bank: `escalat`, `summar`, `scratchpad`, `manifest`, `/compact`, `confidence`, `stratified`, `provenance`, `conflict`, `timeout`, `coverage`.

**Thực hành:** làm Exercise 1 (bước 3–5), Exercise 3 (bước 5) và Exercise 4 (bước 3–5) theo bảng ở Phần 4, và tự kiểm theo cột "Cần verify gì".

---
*Nguồn:* `labs/claude_study/ccar-f/Claude_Certified_Architect_-_Foundations_Exam_Guide.pdf` (Domain 5 trang 20–23, Preparation Exercises trang 25–27, Sample Questions trang 28–33); `.claude/skills/ccar-f-guide/references/exam-overview.md` section 17; `labs/claude_study/ccar-f/CCAR-F_Questions_and_Answers.txt` (practice bank). Toàn bộ code, JSON và prompt minh họa là **ngoài Exam Guide**.
