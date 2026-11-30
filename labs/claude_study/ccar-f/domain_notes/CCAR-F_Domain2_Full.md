# DOMAIN 2: TOOL DESIGN & MCP INTEGRATION (bản đầy đủ, không tóm lược)

Nguồn: Claude Certified Architect – Foundations Exam Guide v1.1 (Nov 2026). Tôi đã đối chiếu trực tiếp với PDF `/run/media/duytt26/New Volume/Stuff/CCDF-A/labs/claude_study/ccar-f/Claude_Certified_Architect_-_Foundations_Exam_Guide.pdf`: Domain 2 ở trang 9–12, Preparation Exercises ở trang 25–27, Sample Questions ở trang 28–33. Phần Appendix lấy từ `/run/media/duytt26/New Volume/Stuff/CCDF-A/.claude/skills/ccar-f-guide/references/exam-overview.md` (mục 17).
Quy ước: phần nào không có trong Exam Guide được ghi "(ngoài Exam Guide)". Code snippet ghi "minh họa, không có trong Exam Guide".

---

## PHẦN 1. TỔNG QUAN DOMAIN 2

### 1.1 Trọng số
- **18% số câu tính điểm.** Đây là domain nhỏ thứ hai, chỉ lớn hơn Domain 5 (15%). Các domain còn lại: D1 27%, D3 20%, D4 20%.
- Đề có ngưỡng đỗ scaled 720/1000 và tính trên **tổng điểm**. Phần trăm từng domain chỉ để tham khảo. Dù vậy, 18% vẫn là khoảng gần 1/5 số câu.

### 1.2 Các scenario mà Domain 2 là domain chính
Mỗi đề có 4 trong 6 scenario, chọn ngẫu nhiên. Domain 2 là domain chính trong 3 scenario:

1. **Scenario 1: Customer Support Resolution Agent** (domain chính: 1, 2, 5)
   - Bối cảnh: một agent viết bằng Claude Agent SDK xử lý đổi trả hàng, tranh chấp thanh toán và vấn đề tài khoản. Agent dùng các MCP tool `get_customer`, `lookup_order`, `process_refund`, `escalate_to_human`. Mục tiêu là đạt **80%+ first-contact resolution** nhưng vẫn biết lúc nào cần escalate.
   - Domain 2 xuất hiện ở đây qua: agent chọn nhầm giữa `get_customer` và `lookup_order` (Sample Q2, TS 2.1); lỗi có cấu trúc khi `process_refund` vi phạm policy (TS 2.2, lỗi business, `retriable: false`); và `tool_choice`.

2. **Scenario 3: Multi-Agent Research System** (domain chính: 1, 2, 5)
   - Bối cảnh: một coordinator giao việc cho các subagent web search, document analysis, synthesis và report generation để tạo báo cáo có trích dẫn.
   - Domain 2 xuất hiện ở đây qua: phân bổ tool cho từng subagent (TS 2.3, Sample Q9 về `verify_fact`); tool trùng chức năng `analyze_content` và `analyze_document` (TS 2.1); thay `fetch_url` bằng `load_document` (TS 2.3); subagent tự phục hồi lỗi transient và báo lỗi lên coordinator (TS 2.2, liên quan Sample Q8).

3. **Scenario 4: Developer Productivity with Claude** (domain chính: 2, 3, 1)
   - Bối cảnh: dùng Agent SDK để khám phá codebase lạ hoặc hệ thống legacy, sinh boilerplate, tự động hóa công việc. Agent dùng built-in tools (Read, Write, Bash, Grep, Glob) cùng các MCP server.
   - Domain 2 xuất hiện ở đây qua: chọn Grep hay Glob, Edit hay Read+Write, khám phá codebase từng bước (TS 2.5); cấu hình MCP server, mô tả MCP tool đủ rõ để agent không chọn Grep thay thế, MCP resources (TS 2.4).

### 1.3 Năm Task Statement
- **TS 2.1** Design effective tool interfaces with clear descriptions and boundaries.
- **TS 2.2** Implement structured error responses for MCP tools.
- **TS 2.3** Distribute tools appropriately across agents and configure tool choice.
- **TS 2.4** Integrate MCP servers into Claude Code and agent workflows.
- **TS 2.5** Select and apply built-in tools (Read, Write, Edit, Bash, Grep, Glob) effectively.

### 1.4 Ý tưởng chung của cả domain
Mô hình chỉ biết về tool những gì interface cho nó biết. Mỗi TS ứng với một "kênh thông tin" giữa tool và mô hình:
- **Description** quyết định mô hình *chọn tool nào* (TS 2.1).
- **Error response** quyết định mô hình *phục hồi ra sao* khi tool thất bại (TS 2.2).
- **Tool set và tool_choice** quyết định *phạm vi lựa chọn* và *có bắt buộc gọi tool hay không* (TS 2.3).
- **Cấu hình MCP và resources** quyết định *có những tool và dữ liệu gì* (TS 2.4).
- **Built-in tools** quyết định *cách khám phá và sửa code hiệu quả* (TS 2.5).

Các lời giải thích trong Exam Guide lặp lại ba nguyên tắc chọn đáp án:
1. **Sửa đúng root cause ở tầng interface**: description kém thì sửa description, không thêm lớp routing hay few-shot (Sample Q2).
2. **Least privilege / separation of concerns**: chỉ cấp tool agent thật sự cần (Sample Q9).
3. **Bước đầu phải tương xứng với vấn đề** ("first step"): chọn cách ít công sức, đòn bẩy cao. Không chọn giải pháp over-engineered hay tái kiến trúc khi chưa cần (Sample Q2, đáp án D).

---

## PHẦN 2. CHI TIẾT TỪNG TASK STATEMENT

---

### TASK STATEMENT 2.1: Design effective tool interfaces with clear descriptions and boundaries

#### Knowledge of

**K2.1.1**
> Tool descriptions as the primary mechanism LLMs use for tool selection; minimal descriptions lead to unreliable selection among similar tools

- **Ý nghĩa:** Khi nhận danh sách tool, Claude quyết định gọi tool nào chủ yếu dựa vào `description`, cùng với `name` và `input_schema`. Mô hình không nhìn thấy code backend. Description càng sơ sài thì việc chọn giữa các tool giống nhau càng giống đoán.
- **Vì sao:** Hai tool cùng nhận một ID dạng chuỗi, một tool mô tả "Retrieves customer information", tool kia "Retrieves order details". Mô hình không có cơ sở để biết "#12345" là mã đơn hàng chứ không phải mã khách hàng, nên dựa vào tín hiệu bề mặt (ví dụ chữ "my" gợi đến khách hàng) và chọn sai. Không sửa description thì mọi biện pháp khác chỉ đắp lên trên một nền yếu.
- **Ví dụ:** Scenario 1, Sample Q2. Người dùng viết "check my order #12345" nhưng agent gọi `get_customer` thay vì `lookup_order`.
- **Đề thi hỏi thế nào:** Đề mô tả việc chọn nhầm giữa hai tool tương tự và cho biết description "minimal". **Đúng:** mở rộng description. **Bẫy:** thêm few-shot vào system prompt (tốn token, không sửa root cause), thêm routing layer theo keyword (over-engineered, bỏ qua khả năng hiểu ngôn ngữ tự nhiên của LLM), gộp tool (nhiều công sức hơn mức một "first step" cần). (Sample Q2)

**K2.1.2**
> The importance of including input formats, example queries, edge cases, and boundary explanations in tool descriptions

- **Ý nghĩa:** Một description tốt có 4 thành phần:
  1. **Input formats**: tool nhận gì (ví dụ order ID dạng `#` + 5 chữ số, hoặc email, hoặc customer ID dạng `C-xxxx`).
  2. **Example queries**: những câu người dùng nói thì nên gọi tool này ("Where is my order #12345?", "Has order 88812 shipped?").
  3. **Edge cases**: xử lý thế nào khi thiếu ID, khi khách có nhiều đơn, khi ID sai định dạng.
  4. **Boundary explanations**: khi nào *không* dùng tool này và dùng tool nào thay thế.
- **Vì sao:** Mỗi thành phần giải một loại nhầm lẫn riêng. Input format phân biệt các identifier trông giống nhau. Example queries nối ngôn ngữ của người dùng với tool. Edge cases giúp mô hình không gọi sai hoặc gọi thừa trong tình huống biên. Boundaries trả lời trực tiếp câu hỏi "tool A hay tool B?".
- **Ví dụ:** Description của `lookup_order` ghi: "Use for any question about a specific order (status, shipping, items, refund eligibility). Accepts order IDs like '#12345' or '12345'. Do NOT use to look up the customer's profile; use get_customer for identity/account questions. If the user mentions an order but no ID, ask for it or use get_customer first to list orders."
- **Đề thi hỏi thế nào:** Đáp án B của Sample Q2 liệt kê gần như nguyên văn 4 thành phần này ("input formats it handles, example queries, edge cases, and boundaries explaining when to use it versus similar tools"). Thấy phương án chứa cả 4 yếu tố này trong một câu hỏi về misrouting thì đó gần như chắc chắn là đáp án đúng.

**K2.1.3**
> How ambiguous or overlapping tool descriptions cause misrouting (e.g., analyze_content vs analyze_document with near-identical descriptions)

- **Ý nghĩa:** Hai tool có tên và mô tả gần như trùng nhau khiến mô hình không phân biệt được, dẫn đến *misrouting*: request đi nhầm tool.
- **Vì sao:** Khi tên ("analyze_*") và description ("Analyzes content…" / "Analyzes a document…") gần giống nhau, tín hiệu chọn của hai tool gần bằng nhau, nên mô hình chọn gần như ngẫu nhiên hoặc nghiêng theo từ khóa trong câu. Hậu quả là kết quả không nhất quán giữa các lần chạy, khó debug, và tool nhận phải loại input nó không được thiết kế cho.
- **Ví dụ:** Scenario 3. Subagent có `analyze_content` (vốn dùng cho kết quả web search) và `analyze_document` (dùng cho PDF/paper). Khi gặp một bài báo web dạng PDF, agent dao động giữa hai tool.
- **Đề thi hỏi thế nào:** **Đúng:** đổi tên và viết lại description để xóa chỗ chồng lấn (S2.1.2), hoặc tách tool chung thành các tool chuyên biệt (S2.1.3). **Bẫy:** giữ nguyên tên rồi thêm quy tắc vào system prompt ("use analyze_document for PDFs"), thêm few-shot, hoặc thêm tool thứ ba.

**K2.1.4**
> The impact of system prompt wording on tool selection: keyword-sensitive instructions can create unintended tool associations

- **Ý nghĩa:** Cách viết system prompt cũng ảnh hưởng đến việc chọn tool. Một chỉ dẫn chứa từ khóa có thể khiến mô hình gắn từ khóa đó với một tool ngoài ý muốn.
- **Vì sao:** Ví dụ system prompt ghi "Whenever the customer mentions their account or anything personal, always start with get_customer". Câu "check **my** order" chứa yếu tố "cá nhân", nên mô hình nghiêng sang `get_customer` dù description của `lookup_order` đã viết tốt. Chỉ dẫn trong system prompt có trọng lượng lớn và có thể lấn át description.
- **Ví dụ:** Scenario 3. System prompt của document agent ghi "Always analyze every document thoroughly". Từ "analyze" và "document" kéo mô hình về `analyze_document` kể cả khi input là kết quả web.
- **Đề thi hỏi thế nào:** Dấu hiệu là đề nói description *đã được viết lại tốt* nhưng misrouting vẫn còn, thường xảy ra khi người dùng dùng một từ nhất định. **Đúng:** rà soát system prompt tìm chỉ dẫn nhạy cảm với keyword. **Bẫy:** viết lại description thêm lần nữa, thêm few-shot, hoặc thêm routing layer.

#### Skills in

**S2.1.1**
> Writing tool descriptions that clearly differentiate each tool's purpose, expected inputs, outputs, and when to use it versus similar alternatives

- **Ý nghĩa:** Kỹ năng viết description có đủ 4 trục: **purpose** (làm gì), **expected inputs**, **outputs** (trả về gì), và **when to use vs alternatives**. Bullet này có nhắc **outputs**, khác với K2.1.2.
- **Vì sao:** Thiếu outputs thì mô hình không biết tool trả về gì, nên khó lên kế hoạch bước tiếp theo và có thể gọi thêm tool không cần. Thiếu "when vs alternatives" thì vẫn nhầm giữa các tool tương tự.
- **Ví dụ:** `get_customer`: "Purpose: verify identity and retrieve the customer profile. Input: email, phone, or customer ID (C-####). Output: customer_id, name, tier, list of order IDs. Use FIRST when the user's identity is not yet verified or the question is about the account itself. For questions about a specific order's status/content, use lookup_order."
- **Đề thi hỏi thế nào:** Phương án đúng thường dùng cụm "clearly differentiate… when to use versus similar tools". Phương án sai thường chỉ "làm description dài hơn" mà không nói đến việc phân biệt.

**S2.1.2**
> Renaming tools and updating descriptions to eliminate functional overlap (e.g., renaming analyze_content to extract_web_results with a web-specific description)

- **Ý nghĩa:** Tên tool cũng là tín hiệu. Khi hai tool chồng chức năng, ta đổi tên để tên nói rõ phạm vi (`extract_web_results` chỉ dành cho kết quả web), và cập nhật description cho khớp.
- **Vì sao:** Một tên chung chung như "analyze_content" gợi ý rằng tool phân tích được mọi loại content, nên tự nó tạo ra chồng lấn. Đổi tên cắt chồng lấn ngay ở tín hiệu đầu tiên mô hình đọc.
- **Ví dụ:** Scenario 3. Đổi `analyze_content` thành `extract_web_results`, với description "Extracts structured findings from web search result snippets/HTML pages returned by web_search. Not for PDFs or uploaded documents; use analyze_document." Từ đó hai tool có lãnh địa tách biệt.
- **Đề thi hỏi thế nào:** **Đúng:** "rename + web-specific description". **Bẫy:** chỉ thêm câu vào system prompt, xóa hẳn một tool trong khi vẫn cần cả hai chức năng, hoặc gộp hai tool thành một tool chung.

**S2.1.3**
> Splitting generic tools into purpose-specific tools with defined input/output contracts (e.g., splitting a generic analyze_document into extract_data_points, summarize_content, and verify_claim_against_source)

- **Ý nghĩa:** Một tool "làm mọi thứ" được tách thành nhiều tool, mỗi tool một mục đích, có **I/O contract** rõ ràng: input gì, output schema gì.
- **Vì sao:** Một tool generic buộc mô hình tự diễn giải tool sẽ làm gì cho từng request, nên output không ổn định và downstream khó tiêu thụ. Tool chuyên biệt có contract rõ thì dễ chọn, output dự đoán được, và dễ kiểm thử.
- **Ví dụ:** Tách `analyze_document` thành:
  - `extract_data_points(document_id, fields[])` trả về list `{field, value, location}`.
  - `summarize_content(document_id, max_words)` trả về `{summary}`.
  - `verify_claim_against_source(claim, document_id)` trả về `{supported: bool, evidence_excerpt}`.
- **Đề thi hỏi thế nào:** Phân biệt *split* và *consolidate*. Appendix ghi rõ chủ đề "Tool interface design (descriptions, split vs consolidate, naming)". Với tool **generic, nhiều mục đích** thì hướng đúng là **split**. Với hai tool đúng mục đích nhưng description sơ sài (Sample Q2) thì gộp (`lookup_entity`) là phương án sai cho "first step": nó "valid architectural choice but requires more effort". Bẫy thường gặp là gộp tool để giảm nhầm lẫn.

**S2.1.4**
> Reviewing system prompts for keyword-sensitive instructions that might override well-written tool descriptions

- **Ý nghĩa:** Kỹ năng rà soát system prompt để tìm chỉ dẫn chứa keyword có thể lấn át description dù description đã viết tốt.
- **Vì sao:** Đây là nguyên nhân "ẩn": người ta thường sửa đi sửa lại description mà quên rằng system prompt đang kéo mô hình theo hướng khác.
- **Ví dụ:** Scenario 1. Tìm thấy câu "If the user says 'refund', call process_refund immediately". Câu này khiến agent gọi `process_refund` khi người dùng chỉ *hỏi* về chính sách hoàn tiền. Sửa lại thành chỉ dẫn theo ý định ("Only call process_refund after the order is verified and the customer explicitly requests a refund") rồi kiểm thử lại bằng các request mơ hồ.
- **Đề thi hỏi thế nào:** Đề cho biết "tool descriptions đã chi tiết, nhưng mỗi khi khách nói X thì agent gọi sai Y". **Đúng:** kiểm tra system prompt. **Bẫy:** tiếp tục mở rộng description, thêm classifier.

#### Snippet (minh họa, không có trong Exam Guide)
```json
[
  {
    "name": "get_customer",
    "description": "Verify a customer's identity and return their account profile. INPUT: one of email, phone number, or customer ID (format C-####). OUTPUT: customer_id, name, tier, list of order_ids. USE WHEN: identity is not yet verified, or the question is about the account itself (address, tier, contact info). DO NOT USE for status/contents of a specific order; use lookup_order. EDGE CASES: multiple matches -> return candidates and ask the user to confirm.",
    "input_schema": { "type": "object", "properties": { "identifier": { "type": "string" } }, "required": ["identifier"] }
  },
  {
    "name": "lookup_order",
    "description": "Return details of ONE specific order: status, items, shipping, refund eligibility. INPUT: order ID like '#12345' or '12345' (5 digits). EXAMPLE QUERIES: 'check my order #12345', 'has order 55120 shipped?'. DO NOT USE to look up who the customer is; use get_customer. EDGE CASES: user mentions an order without an ID -> call get_customer to list their orders first.",
    "input_schema": { "type": "object", "properties": { "order_id": { "type": "string", "pattern": "^#?\\d{5}$" } }, "required": ["order_id"] }
  }
]
```

**Tóm tắt TS 2.1:** Description là cơ chế chính để chọn tool, nên phải ghi đủ input formats, example queries, edge cases, boundaries và outputs. Tool chồng lấn thì đổi tên và viết lại description; tool generic thì tách thành tool chuyên biệt có I/O contract. Description tốt mà vẫn misroute thì rà system prompt tìm chỉ dẫn nhạy cảm với keyword.

---

### TASK STATEMENT 2.2: Implement structured error responses for MCP tools

#### Knowledge of

**K2.2.1**
> The MCP isError flag pattern for communicating tool failures back to the agent

- **Ý nghĩa:** Trong MCP, tool result có cờ `isError`. Khi tool thất bại, server trả `isError: true` kèm content mô tả lỗi, thay vì ném exception làm hỏng cả vòng lặp hoặc trả text lẫn với dữ liệu bình thường.
- **Vì sao:** Thiếu cờ này thì agent có thể hiểu nhầm thông báo lỗi là dữ liệu hợp lệ (ví dụ coi "timeout" là nội dung đơn hàng), hoặc không nhận ra mình cần phục hồi. Cờ `isError` đưa thất bại vào đúng kênh để agent lập luận và quyết định bước tiếp.
- **Ví dụ:** `lookup_order` gặp lỗi database timeout và trả `{"isError": true, "content": [{"type":"text","text":"{...errorCategory: transient...}"}]}`. Agent biết call thất bại và có thể thử lại.
- **Đề thi hỏi thế nào:** **Đúng:** dùng `isError` kèm metadata có cấu trúc. **Bẫy:** ném exception lên handler cao nhất làm dừng toàn bộ workflow (Sample Q8 D), hoặc trả kết quả rỗng được đánh dấu là thành công (Sample Q8 C).

**K2.2.2**
> The distinction between transient errors (timeouts, service unavailability), validation errors (invalid input), business errors (policy violations), and permission errors

- **Ý nghĩa:** Có 4 loại lỗi, và mỗi loại cần phản ứng khác nhau:
  | Loại | Ví dụ | Phản ứng phù hợp |
  |---|---|---|
  | **Transient** | timeout, service unavailable | Retry (có thể với backoff) |
  | **Validation** | input sai định dạng, thiếu trường | Sửa input rồi gọi lại; retry y nguyên là vô ích |
  | **Business** | vi phạm policy (hoàn tiền quá hạn, vượt hạn mức) | Không retry; giải thích cho khách và/hoặc escalate |
  | **Permission** | không có quyền truy cập resource | Không retry y nguyên; escalate hoặc xin quyền |
- **Vì sao:** Phản ứng sai loại sẽ gây hại. Retry một lỗi business chỉ lãng phí và có thể làm khách khó chịu. Bỏ cuộc ngay khi gặp lỗi transient làm giảm tỷ lệ resolution.
- **Ví dụ:** Scenario 1. `process_refund` cho đơn quá 30 ngày là lỗi business. `process_refund` khi payment gateway trả 503 là lỗi transient. Gọi `lookup_order("abc")` là lỗi validation.
- **Đề thi hỏi thế nào:** Đề hỏi cách phân loại hoặc phản ứng cho từng tình huống. Bẫy là đối xử mọi lỗi như nhau, hoặc retry lỗi business.
- **Lưu ý:** Bullet Skills S2.2.1 chỉ liệt kê 3 giá trị `errorCategory` (transient/validation/permission). Lỗi business được xử lý qua S2.2.2 (`retriable: false` kèm lời giải thích thân thiện với khách). Khi thi, nhận diện được *4 loại* là đủ.

**K2.2.3**
> Why uniform error responses (generic "Operation failed") prevent the agent from making appropriate recovery decisions

- **Ý nghĩa:** Nếu mọi lỗi đều trả về cùng một thông điệp "Operation failed", agent không phân biệt được đâu là lỗi nên retry, đâu là lỗi cần sửa input, đâu là lỗi cần escalate.
- **Vì sao:** Agent buộc phải đoán. Có lúc nó retry vô hạn với lỗi business, có lúc nó bỏ cuộc với lỗi transient chỉ cần thử lại, có lúc nó nói với khách điều không đúng ("hệ thống đang lỗi" trong khi thật ra là vi phạm policy).
- **Ví dụ:** Sample Q8 B: retry với exponential backoff trong subagent rồi trả trạng thái generic "search unavailable". Theo guide, "generic status hides valuable context from the coordinator, preventing informed decisions".
- **Đề thi hỏi thế nào:** Phương án chứa thông điệp chung chung ("generic error", "search unavailable", "Operation failed") gần như luôn sai.

**K2.2.4**
> The difference between retryable and non-retryable errors, and how returning structured metadata prevents wasted retry attempts

- **Ý nghĩa:** Lỗi retryable (thường là transient) có thể thành công nếu thử lại. Lỗi non-retryable (validation khi không đổi input, business, permission) thì thử lại vẫn thất bại. Metadata có cấu trúc như `isRetryable` cho agent biết ngay nên làm gì.
- **Vì sao:** Thiếu metadata thì agent có thể retry nhiều lần lỗi non-retryable, tốn latency, token và cả lượt gọi API, rồi vẫn thất bại.
- **Ví dụ:** `process_refund` trả `isRetryable: false, errorCategory: "business"`. Agent không retry nữa mà chuyển sang giải thích cho khách hoặc gọi `escalate_to_human`.
- **Đề thi hỏi thế nào:** **Đúng:** trả metadata có cờ retryable. **Bẫy:** "retry tất cả lỗi N lần", hoặc để agent tự đọc message rồi suy luận.

#### Skills in

**S2.2.1**
> Returning structured error metadata including errorCategory (transient/validation/permission), isRetryable boolean, and human-readable descriptions

- **Ý nghĩa:** Lỗi trả về gồm 3 trường: `errorCategory`, `isRetryable` (boolean) và một mô tả dễ đọc.
- **Vì sao:** `errorCategory` cho agent biết *loại* lỗi, `isRetryable` cho biết *có nên thử lại không*, còn mô tả giúp agent hiểu ngữ cảnh và diễn đạt lại cho người dùng.
- **Ví dụ:** `{"errorCategory":"validation","isRetryable":false,"message":"order_id must be 5 digits, got 'abc'"}`. Agent hỏi lại khách mã đơn đúng.
- **Đề thi hỏi thế nào:** Đây là đáp án chuẩn cho các câu "how should the tool report failures". Exercise 1 bước 3 yêu cầu đúng 3 trường này.

**S2.2.2**
> Including retriable: false flags and customer-friendly explanations for business rule violations so the agent can communicate appropriately

- **Ý nghĩa:** Với lỗi vi phạm quy tắc nghiệp vụ, tool trả `retriable: false` kèm một **lời giải thích thân thiện với khách** mà agent có thể dùng gần như nguyên văn.
- **Vì sao:** Agent cần nói đúng lý do ("đơn đã quá 30 ngày nên không đủ điều kiện hoàn tiền tự động") thay vì nói "lỗi hệ thống". Như vậy khách hiểu, không hỏi lại vòng vòng, và agent không retry.
- **Ví dụ:** `{"isError":true,"errorCategory":"business","retriable":false,"message":"Refund window exceeded (order delivered 45 days ago, policy: 30 days).","customerMessage":"This order is outside our 30-day refund window. I can connect you with a specialist to review options."}`
- **Đề thi hỏi thế nào:** **Đúng:** non-retryable kèm explanation. **Bẫy:** đánh dấu lỗi là retryable, trả generic error, hoặc để agent tự bịa lời giải thích.
- **Lưu ý chính tả:** Guide dùng cả `isRetryable` (S2.2.1) và `retriable: false` (S2.2.2). Đề kiểm tra khái niệm, không kiểm tra cách viết.

**S2.2.3**
> Implementing local error recovery within subagents for transient failures, propagating to the coordinator only errors that cannot be resolved locally along with partial results and what was attempted

- **Ý nghĩa:** Subagent tự xử lý lỗi transient (retry cục bộ). Chỉ khi không tự giải quyết được, subagent mới báo lên coordinator, kèm **partial results** và **những gì đã thử**.
- **Vì sao:** Nếu mọi trục trặc nhỏ đều đẩy lên coordinator thì coordinator bị quá tải và tốn context. Nếu subagent nuốt lỗi im lặng thì coordinator không biết có lỗ hổng coverage. Kèm partial results và lịch sử thử giúp coordinator quyết định đúng: retry với query khác, đổi cách tiếp cận, hay tiếp tục với kết quả từng phần.
- **Ví dụ:** Scenario 3. Web search subagent gặp timeout lần 1 và tự retry. Lần 2 vẫn timeout, nó thử query hẹp hơn và lấy được 3/8 nguồn. Nó trả lên coordinator: `{status:"partial", errorCategory:"transient", attempted:["query A x2 (timeout)","query A-narrowed (ok, 3 sources)"], partialResults:[...], suggestedAlternatives:["split by sub-topic"]}`.
- **Đề thi hỏi thế nào:** Sample Q8 (thuộc Domain 5, TS 5.3, nhưng nhất quán với TS 2.2): đáp án A là "structured error context including the failure type, the attempted query, any partial results, and potential alternative approaches". **Bẫy:** generic status sau khi retry hết (B), nuốt lỗi và trả rỗng "successful" (C), terminate toàn bộ workflow (D).

**S2.2.4**
> Distinguishing between access failures (needing retry decisions) and valid empty results (representing successful queries with no matches)

- **Ý nghĩa:** "Không truy cập được" (timeout, 503, permission denied) khác với "truy cập được nhưng không có kết quả khớp". Trường hợp thứ nhất cần quyết định retry. Trường hợp thứ hai là một câu trả lời hợp lệ.
- **Vì sao:** Nếu timeout bị trả về như `[]`, agent sẽ kết luận sai ("khách không có đơn nào", "không có tài liệu về chủ đề này"), báo cáo bị thiếu mà không ai biết. Ngược lại, nếu một kết quả rỗng hợp lệ bị báo là lỗi, agent sẽ retry vô ích.
- **Ví dụ:** `search_orders(customer_id)` trả `{"isError":false,"results":[]}` khi khách chưa từng mua hàng, nghĩa là không có đơn. Khi database timeout, nó trả `{"isError":true,"errorCategory":"transient","isRetryable":true}`.
- **Đề thi hỏi thế nào:** **Bẫy kinh điển:** "catch the timeout and return an empty result set marked as successful" (Sample Q8 C). Theo guide, phương án này "suppresses the error by marking failure as success, which prevents any recovery and risks incomplete research outputs".

#### Snippet (minh họa, không có trong Exam Guide)
```python
# MCP tool handler: phân loại lỗi rõ ràng
def process_refund(order_id: str, amount: float):
    order = db.get_order(order_id)               # có thể raise TimeoutError
    if order is None:
        return {"isError": False, "content": [{"type": "text",
                "text": json.dumps({"found": False})}]}          # empty hợp lệ, không phải lỗi
    if order.days_since_delivery > 30:
        return error("business", retriable=False,
                     message="Refund window exceeded (45d > 30d policy)",
                     customer_message="This order is outside our 30-day refund window.")
    ...

def error(category, retriable, message, customer_message=None):
    return {"isError": True, "content": [{"type": "text", "text": json.dumps({
        "errorCategory": category, "isRetryable": retriable,
        "message": message, "customerMessage": customer_message})}]}

# Subagent: tự phục hồi lỗi transient, chỉ báo lên coordinator khi không giải quyết được
def research(query):
    attempted, partial = [], []
    for q in [query, narrow(query)]:
        for attempt in range(2):
            try:
                partial += web_search(q); attempted.append(f"{q}: ok"); break
            except Timeout:
                attempted.append(f"{q}: timeout #{attempt+1}")
    if not partial:
        return {"status": "failed", "errorCategory": "transient",
                "attempted": attempted, "partialResults": [],
                "suggestedAlternatives": ["split into sub-topics"]}
    return {"status": "ok" if len(partial) >= MIN else "partial",
            "attempted": attempted, "results": partial}
```

**Tóm tắt TS 2.2:** Báo lỗi qua `isError` kèm metadata có cấu trúc (`errorCategory`, `isRetryable`, message dễ đọc). Phân biệt 4 loại lỗi: transient, validation, business, permission. Lỗi business là `retriable: false` kèm lời giải thích cho khách. Subagent tự xử lý lỗi transient, chỉ báo lên những lỗi không giải quyết được kèm partial results và những gì đã thử. Không bao giờ ngụy trang lỗi truy cập thành kết quả rỗng.

---

### TASK STATEMENT 2.3: Distribute tools appropriately across agents and configure tool choice

#### Knowledge of

**K2.3.1**
> The principle that giving an agent access to too many tools (e.g., 18 instead of 4-5) degrades tool selection reliability by increasing decision complexity

- **Ý nghĩa:** Agent càng có nhiều tool thì mỗi lượt càng phải chọn giữa nhiều phương án, nên độ chính xác khi chọn giảm. Con số mốc trong guide là 18 tool (quá nhiều) so với 4-5 tool (phù hợp).
- **Vì sao:** Nhiều tool đồng nghĩa với nhiều cặp dễ nhầm, nhiều description trong context, và nhiều cơ hội gọi tool không liên quan.
- **Ví dụ:** Scenario 3. Mọi subagent đều được cấp đủ 18 tool của hệ thống, nên document analysis agent đôi khi gọi `web_search` hoặc `generate_report`.
- **Đề thi hỏi thế nào:** **Đúng:** thu hẹp mỗi agent về 4-5 tool đúng vai trò. **Bẫy:** viết system prompt dài hơn để hướng dẫn chọn, thêm tool "router", hoặc cấp thêm tool.

**K2.3.2**
> Why agents with tools outside their specialization tend to misuse them (e.g., a synthesis agent attempting web searches)

- **Ý nghĩa:** Có trong tay tool ngoài chuyên môn thì agent sẽ dùng nó, thường là không đúng lúc.
- **Vì sao:** Synthesis agent được thiết kế để tổng hợp findings đã có. Nếu có `web_search`, nó tự đi tìm thêm, dẫn đến lạc phạm vi, tăng latency, đưa vào nguồn không qua document analysis, và phá vỡ provenance.
- **Ví dụ:** Synthesis agent thấy một claim thiếu dẫn chứng và tự chạy 5 lượt web search, làm vượt budget và trộn nguồn chưa kiểm chứng vào báo cáo.
- **Đề thi hỏi thế nào:** **Đúng:** giới hạn tool set theo vai trò. **Bẫy:** thêm cảnh báo trong prompt ("do not search the web unless necessary"), vì đó chỉ là hướng dẫn mang tính xác suất trong khi tool vẫn còn đó.

**K2.3.3**
> Scoped tool access: giving agents only the tools needed for their role, with limited cross-role tools for specific high-frequency needs

- **Ý nghĩa:** Mặc định là least privilege. Ngoại lệ có kiểm soát: cấp *một số ít* tool liên vai trò, *phạm vi hẹp*, chỉ cho những nhu cầu *xảy ra thường xuyên*.
- **Vì sao:** Cấm tuyệt đối sẽ gây round-trip tốn kém qua coordinator. Cấp toàn bộ sẽ gây misuse. Một tool liên vai trò có phạm vi hẹp là điểm cân bằng.
- **Ví dụ:** Sample Q9. Synthesis agent được cấp `verify_fact` (tra cứu đơn giản: ngày, tên, con số thống kê), không được cấp bộ web search đầy đủ.
- **Đề thi hỏi thế nào:** Xem Sample Q9. Đáp án là tool có phạm vi hẹp cho 85% trường hợp đơn giản. 15% trường hợp phức tạp vẫn đi qua coordinator.

**K2.3.4**
> tool_choice configuration options: "auto", "any", and forced tool selection ({"type": "tool", "name": "..."})

- **Ý nghĩa:**
  - `"auto"` (mặc định): mô hình tự quyết định gọi tool hay trả lời bằng text.
  - `"any"`: mô hình **bắt buộc gọi một tool**, nhưng được tự chọn tool nào.
  - Forced `{"type":"tool","name":"X"}`: mô hình **bắt buộc gọi đúng tool X**.
- **Vì sao:** Có những bước pipeline không chấp nhận text (cần structured output), và có những bước phải chạy một tool cụ thể trước.
- **Ví dụ:** Pipeline xử lý tài liệu: lượt 1 forced `extract_metadata`. Nếu cần chắc chắn có structured output nhưng có nhiều schema để mô hình chọn thì dùng `"any"`.
- **Đề thi hỏi thế nào:** "Phải đảm bảo gọi tool, không trả text" thì chọn `"any"`. "Phải gọi tool X đầu tiên" thì chọn forced. Bẫy: `"auto"` vì nó có thể trả text, và `"any"` khi cần đúng một tool cụ thể vì mô hình sẽ tự chọn tool.
- (ngoài Exam Guide) Trong Messages API, tham số này viết dạng object: `{"type":"auto"}`, `{"type":"any"}`, `{"type":"tool","name":"..."}`. API còn có `{"type":"none"}`, nhưng guide không nhắc.

#### Skills in

**S2.3.1**
> Restricting each subagent's tool set to those relevant to its role, preventing cross-specialization misuse

- **Ý nghĩa:** Khai báo tool riêng cho từng subagent, đúng vai trò của nó.
- **Vì sao:** Đây là cách *kiểm soát cứng*, vì tool không có thì không thể bị dùng sai. Cách này đáng tin hơn chỉ dẫn trong prompt.
- **Ví dụ:** web_search agent có `web_search`, `load_document`. doc_analysis agent có `extract_data_points`, `summarize_content`, `verify_claim_against_source`. synthesis agent có `verify_fact`. report agent có `format_report`. Coordinator có `Task` (Exercise 4).
- **Đề thi hỏi thế nào:** Phương án "restrict tool set" thắng phương án "add instructions telling the agent not to use X". Liên kết với Domain 1 TS 1.3 (AgentDefinition tool restrictions) và Domain 3 TS 3.2 (`allowed-tools` trong skill).

**S2.3.2**
> Replacing generic tools with constrained alternatives (e.g., replacing fetch_url with load_document that validates document URLs)

- **Ý nghĩa:** Thay một tool đa năng, rủi ro cao (`fetch_url` tải bất kỳ URL nào) bằng một tool bị ràng buộc (`load_document` chỉ nhận URL tài liệu hợp lệ và có kiểm tra).
- **Vì sao:** Tool generic mở ra nhiều cách dùng ngoài ý muốn: tải trang không liên quan, gọi endpoint nội bộ, tải nội dung không phải tài liệu. Ràng buộc ngay trong tool thì mô hình không thể đi lệch dù muốn.
- **Ví dụ:** `load_document(url)` kiểm tra domain nằm trong whitelist và đuôi file là `.pdf/.html` của nguồn học thuật. Nếu sai, nó trả lỗi validation có cấu trúc (liên kết TS 2.2).
- **Đề thi hỏi thế nào:** **Đúng:** "replace with constrained tool that validates". **Bẫy:** giữ `fetch_url` và thêm chỉ dẫn "only fetch document URLs".

**S2.3.3**
> Providing scoped cross-role tools for high-frequency needs (e.g., a verify_fact tool for the synthesis agent) while routing complex cases through the coordinator

- **Ý nghĩa:** Nhu cầu đơn giản, lặp lại nhiều thì xử lý tại chỗ bằng tool hẹp. Nhu cầu phức tạp vẫn đi qua coordinator.
- **Vì sao:** Giảm round-trip và latency cho phần lớn trường hợp, mà vẫn giữ được separation of concerns và coordination pattern.
- **Ví dụ:** Sample Q9. Mỗi task tốn 2-3 round trip và latency tăng 40%. 85% là fact-check đơn giản. Cấp `verify_fact` giải quyết 85% đó tại chỗ.
- **Đề thi hỏi thế nào:** Bẫy: batch các yêu cầu (tạo blocking dependency), cấp toàn bộ web search tool (over-provisioning), cache phỏng đoán.

**S2.3.4**
> Using tool_choice forced selection to ensure a specific tool is called first (e.g., forcing extract_metadata before enrichment tools), then processing subsequent steps in follow-up turns

- **Ý nghĩa:** Lượt đầu ép gọi `extract_metadata`. Sau khi có kết quả, các lượt tiếp theo chuyển về `"auto"` hoặc `"any"` để mô hình gọi các tool enrichment.
- **Vì sao:** Enrichment cần metadata làm input. Nếu để `"auto"`, mô hình có thể gọi enrichment trước khi có metadata, hoặc bỏ qua bước trích xuất. Forced selection chỉ áp dụng cho *một lượt*, nên các bước sau phải nằm ở follow-up turns.
- **Ví dụ:** Lượt 1: `tool_choice={"type":"tool","name":"extract_metadata"}`. Lượt 2 trở đi: `tool_choice={"type":"auto"}`, khi đó mô hình gọi `lookup_author`, `classify_topic`...
- **Đề thi hỏi thế nào:** "Đảm bảo X chạy trước" thì chọn forced. Bẫy: dùng `"any"` (mô hình có thể chọn tool khác), hoặc chỉ ghi trong prompt "always call extract_metadata first" (mang tính xác suất).
- Lưu ý liên kết: Sample Q1 (Domain 1) là trường hợp *thứ tự bắt buộc vì lý do business, có hậu quả tài chính*. Đáp án ở đó là **programmatic prerequisite** chặn `lookup_order`/`process_refund` cho đến khi `get_customer` trả về verified ID. Forced `tool_choice` phù hợp khi muốn ép *lượt đầu* của một pipeline. Khi cần ép thứ tự xuyên suốt một hội thoại nhiều lượt và có hậu quả quan trọng thì cần enforcement bằng code hoặc hook (TS 1.x).

**S2.3.5**
> Setting tool_choice: "any" to guarantee the model calls a tool rather than returning conversational text

- **Ý nghĩa:** `"any"` đảm bảo response chứa tool call, không phải text hội thoại.
- **Vì sao:** Trong pipeline tự động (extraction, classification), một câu kiểu "Sure, here's the data..." làm hỏng parser downstream.
- **Ví dụ:** Có 3 extraction tool cho 3 loại tài liệu (invoice, contract, receipt). Đặt `"any"` thì mô hình bắt buộc chọn một trong ba, không bao giờ trả text.
- **Đề thi hỏi thế nào:** "Guarantee a tool call" thì chọn `"any"`. Bẫy: `"auto"`, hoặc thêm vào prompt "always respond with a tool call". Liên kết với Domain 4 TS 4.3 (structured output qua tool_use).

#### Snippet (minh họa, không có trong Exam Guide)
```python
# Ép tool đầu tiên, sau đó chuyển về auto ở các lượt sau
r1 = client.messages.create(model=M, tools=TOOLS, messages=msgs,
        tool_choice={"type": "tool", "name": "extract_metadata"})
msgs += [assistant(r1), tool_results(r1)]
r2 = client.messages.create(model=M, tools=TOOLS, messages=msgs,
        tool_choice={"type": "auto"})     # các tool enrichment do mô hình tự chọn

# Bắt buộc có tool call (không trả text), mô hình tự chọn tool
r = client.messages.create(model=M, tools=EXTRACTORS, messages=msgs,
        tool_choice={"type": "any"})

# Phân bổ tool theo vai trò (dạng pseudo, minh họa)
agents = {
  "coordinator":  ["Task"],
  "web_search":   ["web_search", "load_document"],          # load_document thay cho fetch_url
  "doc_analysis": ["extract_data_points", "summarize_content", "verify_claim_against_source"],
  "synthesis":    ["verify_fact"],                           # tool liên vai trò, phạm vi hẹp
}
```

**Tóm tắt TS 2.3:** Mỗi agent chỉ nên có 4-5 tool đúng vai trò (18 tool là quá nhiều), vì tool ngoài chuyên môn sẽ bị dùng sai. Thay tool generic bằng tool có ràng buộc. Cấp tool liên vai trò phạm vi hẹp cho nhu cầu thường xuyên, còn case phức tạp đi qua coordinator. `tool_choice`: `"auto"` thì mô hình tự quyết, `"any"` thì bắt buộc gọi một tool, forced thì bắt buộc gọi đúng tool chỉ định (chỉ cho lượt đó, các bước sau ở follow-up turns).

---

### TASK STATEMENT 2.4: Integrate MCP servers into Claude Code and agent workflows

#### Knowledge of

**K2.4.1**
> MCP server scoping: project-level (.mcp.json) for shared team tooling vs user-level (~/.claude.json) for personal/experimental servers

- **Ý nghĩa:** Có hai phạm vi cấu hình:
  - **Project** (`.mcp.json` ở gốc repo, commit vào VCS): mọi thành viên clone repo đều có server này.
  - **User** (`~/.claude.json`): chỉ có trên máy cá nhân, dùng cho server thử nghiệm hoặc server riêng.
- **Vì sao:** Đặt server dùng chung ở user scope thì mỗi người phải tự cấu hình, dễ lệch nhau. Đặt server thử nghiệm ở project scope thì cả team bị ảnh hưởng bởi thứ chưa ổn định.
- **Ví dụ:** Scenario 4. GitHub/Jira MCP server cho cả team nằm trong `.mcp.json`. Một MCP server cá nhân đang thử nghiệm để đọc ghi chú nằm trong `~/.claude.json`.
- **Đề thi hỏi thế nào:** "Mọi developer đều có khi clone" thì chọn `.mcp.json`. "Cá nhân/thử nghiệm" thì chọn `~/.claude.json`. Cách lập luận giống Sample Q4 về `.claude/commands/` và `~/.claude/commands/` (Domain 3).
- (ngoài Exam Guide) Claude Code còn có scope "local" (riêng cho bạn trong một project, cũng lưu ở `~/.claude.json`) và lệnh `claude mcp add --scope ...`. Guide chỉ kiểm tra cặp project/user.

**K2.4.2**
> Environment variable expansion in .mcp.json (e.g., ${GITHUB_TOKEN}) for credential management without committing secrets

- **Ý nghĩa:** `.mcp.json` hỗ trợ cú pháp `${VAR}`. Khi chạy, giá trị được lấy từ biến môi trường của từng người.
- **Vì sao:** `.mcp.json` được commit nên nếu hard-code token thì secret bị lộ trong VCS. Env var expansion cho phép chia sẻ *cấu hình* mà không chia sẻ *bí mật*.
- **Ví dụ:** `"env": {"GITHUB_PERSONAL_ACCESS_TOKEN": "${GITHUB_TOKEN}"}`. Mỗi dev tự `export GITHUB_TOKEN=...`.
- **Đề thi hỏi thế nào:** **Đúng:** `.mcp.json` kèm `${ENV_VAR}`. **Bẫy:** hard-code token, chuyển server sang `~/.claude.json` chỉ để giấu token (mất tính chia sẻ), hoặc gitignore `.mcp.json`.
- Lưu ý: OAuth, key rotation và auth protocol **nằm ngoài phạm vi đề** (Appendix). Đề chỉ hỏi ở mức "không commit secret, dùng env var expansion".

**K2.4.3**
> That tools from all configured MCP servers are discovered at connection time and available simultaneously to the agent

- **Ý nghĩa:** Khi kết nối, agent khám phá tool của **tất cả** server đã cấu hình (project và user), và tất cả đều dùng được **cùng lúc**.
- **Vì sao:** Không có chuyện chỉ một server hoạt động tại một thời điểm. Hệ quả (suy luận từ TS 2.3/2.1, không phải nguyên văn guide): tổng số tool tăng theo số server, và description của các server khác nhau, cùng với built-in tools, cạnh tranh nhau trong việc chọn tool. Vì vậy description phải phân biệt rõ.
- **Ví dụ:** Exercise 2: cấu hình một server trong `.mcp.json` và một server trong `~/.claude.json`, sau đó kiểm tra cả hai cùng có mặt.
- **Đề thi hỏi thế nào:** Bẫy: "only one MCP server can be active", "must switch servers", hoặc "user-level overrides project-level so only one is loaded".

**K2.4.4**
> MCP resources as a mechanism for exposing content catalogs (e.g., issue summaries, documentation hierarchies, database schemas) to reduce exploratory tool calls

- **Ý nghĩa:** MCP có hai khái niệm khác nhau: **tools** dùng cho *hành động*, **resources** dùng để *phơi bày nội dung hoặc danh mục*. Resource cho agent "nhìn thấy" dữ liệu nào đang có (danh sách issue tóm tắt, cây tài liệu, database schema) mà không cần gọi tool để dò.
- **Vì sao:** Thiếu catalog thì agent phải gọi `list_*`, `search_*` nhiều lần chỉ để biết có gì. Mỗi lần gọi tốn latency và context.
- **Ví dụ:** Scenario 4. Expose resource `schema://warehouse` chứa toàn bộ schema DB. Agent viết query đúng ngay, không cần gọi `describe_table` 20 lần.
- **Đề thi hỏi thế nào:** "Agent gọi nhiều tool thăm dò để biết có dữ liệu gì" thì đáp án là expose content catalog dạng MCP resource. Bẫy: thêm tool list/search, hoặc tăng max iterations. Appendix ghi: "MCP tool and resource design (resources for catalogs, tools for actions)".

#### Skills in

**S2.4.1**
> Configuring shared MCP servers in project-scoped .mcp.json with environment variable expansion for authentication tokens

- **Ý nghĩa:** Viết `.mcp.json` ở gốc repo, khai báo server dùng chung, token lấy qua `${VAR}`.
- **Vì sao:** Đây là cách duy nhất vừa đảm bảo mọi người có cùng tooling, vừa không lộ secret.
- **Ví dụ:** Xem snippet bên dưới.
- **Đề thi hỏi thế nào:** Thường gộp K2.4.1 và K2.4.2 vào một câu hỏi: "team cần dùng chung GitHub MCP, đồng thời không lộ token". Đáp án là `.mcp.json` kèm `${GITHUB_TOKEN}`.

**S2.4.2**
> Configuring personal/experimental MCP servers in user-scoped ~/.claude.json

- **Ý nghĩa:** Server cá nhân hoặc thử nghiệm được khai báo trong `~/.claude.json`.
- **Vì sao:** Không ảnh hưởng đồng nghiệp, không đưa thứ chưa ổn định vào repo.
- **Ví dụ:** Dev thử một MCP server tự viết để đọc Notion cá nhân. Nó nằm ở `~/.claude.json` và chạy song song với server của team (K2.4.3).
- **Đề thi hỏi thế nào:** Bẫy: commit vào `.mcp.json` ("để sau này team dùng"), hoặc đặt trong CLAUDE.md (CLAUDE.md dùng cho chỉ dẫn, không dùng để cấu hình server).

**S2.4.3**
> Enhancing MCP tool descriptions to explain capabilities and outputs in detail, preventing the agent from preferring built-in tools (like Grep) over more capable MCP tools

- **Ý nghĩa:** Nếu description của MCP tool sơ sài, agent sẽ chọn built-in quen thuộc (Grep) thay vì MCP tool mạnh hơn (ví dụ semantic code search có hiểu cross-reference). Cách sửa là mô tả chi tiết năng lực và output của MCP tool.
- **Vì sao:** Đây là cùng nguyên tắc với TS 2.1 (description là cơ chế chọn chính), áp dụng cho cuộc cạnh tranh giữa MCP tool và built-in.
- **Ví dụ:** MCP tool `code_search` có description "Searches code" nên agent vẫn dùng Grep. Sửa thành: "Semantic + symbol-aware search across all repos in the org (not just the local checkout). Returns definition location, all call sites, and cross-repo references with file:line. Prefer over Grep when you need callers across repos or symbol-level (not text) matches."
- **Đề thi hỏi thế nào:** **Đúng:** tăng chất lượng MCP tool description. **Bẫy:** gỡ hoặc disable Grep (mất công cụ hữu ích cho các trường hợp khác), thêm chỉ dẫn "never use Grep" vào prompt, hoặc viết lại MCP server.

**S2.4.4**
> Choosing existing community MCP servers over custom implementations for standard integrations (e.g., Jira), reserving custom servers for team-specific workflows

- **Ý nghĩa:** Với tích hợp phổ biến (Jira, GitHub...), dùng MCP server cộng đồng có sẵn. Chỉ tự viết server cho quy trình đặc thù của team.
- **Vì sao:** Tự viết lại một server phổ biến tốn công, phải tự bảo trì, và dễ lỗi hơn giải pháp đã được nhiều người dùng.
- **Ví dụ:** Team cần agent đọc và cập nhật Jira ticket thì dùng Jira MCP server cộng đồng. Team cần agent chạy quy trình release nội bộ đặc thù thì viết custom server.
- **Đề thi hỏi thế nào:** Bẫy: "build a custom MCP server for Jira for full control". Lưu ý: việc deploy/host MCP server (hạ tầng, network, container) **ngoài phạm vi đề**.

**S2.4.5**
> Exposing content catalogs as MCP resources to give agents visibility into available data without requiring exploratory tool calls

- **Ý nghĩa:** Áp dụng K2.4.4: tạo resource cho danh mục (issue summaries, docs hierarchy, DB schema).
- **Vì sao:** Giảm số lượt gọi thăm dò, giảm context và latency, và agent định hướng nhanh hơn.
- **Ví dụ:** Scenario 4. Resource `docs://index` liệt kê cây tài liệu nội bộ kèm tóm tắt 1 dòng cho mỗi mục. Agent đọc index một lần rồi mở thẳng tài liệu cần.
- **Đề thi hỏi thế nào:** Giống K2.4.4. Từ khóa trong đề thường là "exploratory calls", "agent doesn't know what's available", "repeatedly lists".

#### Snippet (minh họa, không có trong Exam Guide)
```json
// <repo>/.mcp.json  (commit vào VCS, dùng chung cho team)
{
  "mcpServers": {
    "github": {
      "command": "npx",
      "args": ["-y", "@modelcontextprotocol/server-github"],
      "env": { "GITHUB_PERSONAL_ACCESS_TOKEN": "${GITHUB_TOKEN}" }
    },
    "jira": {
      "command": "npx",
      "args": ["-y", "<community-jira-mcp-server>"],
      "env": { "JIRA_API_TOKEN": "${JIRA_API_TOKEN}" }
    }
  }
}
```
```json
// ~/.claude.json  (chỉ trên máy cá nhân, server thử nghiệm)
{
  "mcpServers": {
    "my-notes-experiment": { "command": "python", "args": ["/home/me/mcp/notes_server.py"] }
  }
}
```

**Tóm tắt TS 2.4:** Server dùng chung nằm ở `.mcp.json` (project, commit) và token lấy qua `${ENV_VAR}`. Server cá nhân hoặc thử nghiệm nằm ở `~/.claude.json`. Tool của mọi server được discover khi kết nối và dùng được đồng thời. Mô tả MCP tool đủ chi tiết để agent không chọn Grep thay thế. Tích hợp phổ biến thì dùng server cộng đồng. Danh mục nội dung thì expose bằng MCP resources để giảm lượt gọi thăm dò.

---

### TASK STATEMENT 2.5: Select and apply built-in tools (Read, Write, Edit, Bash, Grep, Glob) effectively

#### Knowledge of

**K2.5.1**
> Grep for content search (searching file contents for patterns like function names, error messages, or import statements)

- **Ý nghĩa:** Grep tìm theo **nội dung bên trong file**: tên hàm, thông điệp lỗi, câu lệnh import.
- **Vì sao:** Đây là cách nhanh nhất để biết "chỗ nào trong code có chuỗi hoặc pattern này", không cần mở từng file.
- **Ví dụ:** Scenario 4. Log báo "PaymentDeclinedError: insufficient funds". Grep `insufficient funds` cho biết ngay file và dòng sinh ra lỗi.
- **Đề thi hỏi thế nào:** Tìm *nội dung* thì chọn Grep. Bẫy: Glob (Glob chỉ khớp *đường dẫn*), hoặc Read toàn bộ file.

**K2.5.2**
> Glob for file path pattern matching (finding files by name or extension patterns)

- **Ý nghĩa:** Glob tìm file theo **tên hoặc đường dẫn**, ví dụ `**/*.test.tsx`, `src/**/config.*`.
- **Vì sao:** Khi điều cần biết là "có những file nào thuộc loại này" thì không cần đọc nội dung.
- **Ví dụ:** Liệt kê mọi file migration: `db/migrations/**/*.sql`.
- **Đề thi hỏi thế nào:** Tìm file theo *tên/đuôi* thì chọn Glob. Bẫy: Grep (tìm nội dung, không phải tên file).

**K2.5.3**
> Read/Write for full file operations; Edit for targeted modifications using unique text matching

- **Ý nghĩa:** Read đọc toàn bộ file. Write ghi đè toàn bộ file. Edit sửa có mục tiêu bằng cách thay một đoạn `old_string` **phải xuất hiện duy nhất** trong file.
- **Vì sao:** Edit tiết kiệm và an toàn cho thay đổi nhỏ vì không phải viết lại cả file. Read/Write phù hợp khi cần thao tác toàn file.
- **Ví dụ:** Đổi một hằng số `MAX_RETRIES = 3` thành `5`: dùng Edit vì chuỗi này là duy nhất.
- **Đề thi hỏi thế nào:** Thay đổi nhỏ, có anchor duy nhất thì dùng Edit. Tạo mới hoặc viết lại toàn bộ thì dùng Write.

**K2.5.4**
> When Edit fails due to non-unique text matches, using Read + Write as a fallback for reliable file modifications

- **Ý nghĩa:** Khi `old_string` xuất hiện nhiều lần, Edit thất bại. Phương án dự phòng là Read toàn file, sửa trong nội dung, rồi Write lại.
- **Vì sao:** Read + Write đảm bảo kết quả chính xác và kiểm soát được, không phụ thuộc việc tìm anchor duy nhất.
- **Ví dụ:** File có 4 khối `return null;` giống hệt nhau, chỉ cần sửa khối thứ 3. Edit báo không duy nhất, nên Read rồi Write file đã sửa.
- **Đề thi hỏi thế nào:** **Đúng:** Read + Write. **Bẫy:** cố mở rộng `old_string` thành một đoạn cực lớn, dùng `replace_all` (sửa luôn những chỗ không muốn sửa), dùng Bash `sed`/`echo >>` để chèn, hoặc retry Edit nhiều lần.

#### Skills in

**S2.5.1**
> Selecting Grep for searching code content across a codebase (e.g., finding all callers of a function, locating error messages)

- **Ý nghĩa:** Dùng Grep để tìm mọi nơi gọi một hàm và để định vị thông điệp lỗi.
- **Vì sao:** Đây là tìm kiếm nội dung trên toàn codebase, và Grep được thiết kế cho việc đó.
- **Ví dụ:** Grep `calculateTax\(` để tìm mọi call site trước khi đổi signature.
- **Đề thi hỏi thế nào:** "Find all callers", "locate where error X is thrown" thì chọn Grep.

**S2.5.2**
> Selecting Glob for finding files matching naming patterns (e.g., **/*.test.tsx)

- **Ý nghĩa:** Dùng Glob để tìm file theo naming pattern.
- **Vì sao:** Test file nằm rải rác khắp codebase (giống Sample Q6 của Domain 3), nên chỉ pattern đường dẫn mới bắt được hết.
- **Ví dụ:** `**/*.test.tsx` liệt kê mọi test component React.
- **Đề thi hỏi thế nào:** Pattern `**/*.x` trong đề là dấu hiệu chọn Glob.

**S2.5.3**
> Using Read to load full file contents followed by Write when Edit cannot find unique anchor text

- **Ý nghĩa:** Thực hành K2.5.4: Read trước, Write sau.
- **Vì sao:** Read trước để có nội dung chính xác hiện tại, tránh ghi đè mất phần khác.
- **Ví dụ:** Như ví dụ ở K2.5.4.
- **Đề thi hỏi thế nào:** Thứ tự đúng là **Read rồi Write**. Bẫy: Write thẳng mà không Read, làm mất nội dung.

**S2.5.4**
> Building codebase understanding incrementally: starting with Grep to find entry points, then using Read to follow imports and trace flows, rather than reading all files upfront

- **Ý nghĩa:** Khám phá codebase từng bước: Grep để tìm điểm vào (route handler, main, tên hàm liên quan), Read file đó, đi theo import để Read tiếp các file liên quan.
- **Vì sao:** Đọc tất cả file ngay từ đầu làm đầy context window, gây hiện tượng lost-in-the-middle (Domain 5), tốn token, và phần lớn nội dung không liên quan.
- **Ví dụ:** Scenario 4. Cần hiểu luồng checkout trong một hệ thống legacy: Grep `"/checkout"`, tìm thấy `routes/checkout.js`, Read file đó, thấy import `services/payment.js`, Read tiếp, rồi đi đến `gateway/stripe.js`.
- **Đề thi hỏi thế nào:** **Đúng:** incremental (Grep tìm entry, Read theo import). **Bẫy:** "read all files upfront to build complete understanding", hoặc "Glob all files then Read each".

**S2.5.5**
> Tracing function usage across wrapper modules by first identifying all exported names, then searching for each name across the codebase

- **Ý nghĩa:** Một hàm có thể được re-export qua module wrapper dưới tên khác (alias), ví dụ `export { fetchUser as getUser }`. Muốn tìm mọi nơi dùng hàm đó thì trước hết xác định tất cả tên được export, sau đó Grep từng tên.
- **Vì sao:** Chỉ Grep tên gốc sẽ bỏ sót mọi call site dùng alias, dẫn đến refactor thiếu và gây bug.
- **Ví dụ:** `api/users.ts` định nghĩa `fetchUser`. `lib/index.ts` re-export thành `getUser` và `loadUser`. Grep `fetchUser|getUser|loadUser`.
- **Đề thi hỏi thế nào:** **Đúng:** "identify all exported names first, then search each". **Bẫy:** chỉ Grep tên gốc, hoặc đọc toàn bộ codebase.

**Về Bash:** Bash có trong tiêu đề TS 2.5 nhưng guide **không có bullet riêng** cho Bash. (ngoài Exam Guide) Bash dùng để chạy lệnh như test, build, git. Khi đã có Grep/Glob/Read/Edit thì không nên dùng Bash (`grep`, `find`, `cat`, `sed`) thay thế. Theo các trap đã nêu, "chèn bằng Bash" là phương án sai cho tình huống Edit thất bại.

#### Snippet (minh họa, không có trong Exam Guide): chuỗi thao tác khám phá
```text
1. Grep  pattern="router\.(get|post)\(['\"]/checkout"     -> routes/checkout.ts:14
2. Read  routes/checkout.ts                                -> import { charge } from "../lib/payments"
3. Read  lib/payments/index.ts                             -> export { stripeCharge as charge, stripeCharge as pay }
4. Grep  pattern="\b(stripeCharge|charge|pay)\("           -> mọi call site, kể cả alias
5. Glob  pattern="**/*.test.ts"                            -> danh sách test cần cập nhật
6. Edit  old_string="const TIMEOUT_MS = 3000"  (duy nhất)  -> OK
7. Edit  old_string="return null;" -> lỗi non-unique -> Read file rồi Write bản đã sửa
```

**Tóm tắt TS 2.5:** Grep tìm theo *nội dung*, Glob tìm theo *tên/đường dẫn*. Edit dùng cho sửa nhỏ có anchor duy nhất; khi anchor không duy nhất thì Read + Write. Khám phá codebase từng bước (Grep tìm entry, Read theo import), không đọc tất cả từ đầu. Khi truy vết qua wrapper, liệt kê mọi tên export (kể cả alias) rồi Grep từng tên.

---

## PHẦN 3. SAMPLE QUESTIONS CHÍNH THỨC (Section 9)

### Sample Q2: Scenario Customer Support Resolution Agent (TS 2.1)
**Câu hỏi:** "Production logs show the agent frequently calls get_customer when users ask about orders (e.g., "check my order #12345"), instead of calling lookup_order. Both tools have minimal descriptions ("Retrieves customer information" / "Retrieves order details") and accept similar identifier formats. What's the most effective first step to improve tool selection reliability?"

- **A.** Add few-shot examples to the system prompt demonstrating correct tool selection patterns, with 5-8 examples showing order-related queries routing to lookup_order.
- **B.** Expand each tool's description to include input formats it handles, example queries, edge cases, and boundaries explaining when to use it versus similar tools. **(ĐÚNG)**
- **C.** Implement a routing layer that parses user input before each turn and pre-selects the appropriate tool based on detected keywords and identifier patterns.
- **D.** Consolidate both tools into a single lookup_entity tool that accepts any identifier and internally determines which backend to query.

**Giải thích từng phương án (theo guide):**
- **B đúng:** Tool description là cơ chế chính để LLM chọn tool. Khi description sơ sài, mô hình thiếu ngữ cảnh để phân biệt các tool tương tự. B sửa đúng root cause với chi phí thấp và hiệu quả cao.
- **A sai:** Few-shot làm tăng token overhead mà không sửa vấn đề gốc (description vẫn sơ sài).
- **C sai:** Over-engineered, và bỏ qua khả năng hiểu ngôn ngữ tự nhiên của LLM.
- **D sai:** Là một lựa chọn kiến trúc hợp lệ, nhưng tốn công hơn mức một "first step" cần, khi vấn đề trước mắt chỉ là description chưa đủ.
- **Bài học:** Các từ "first step" và "minimal descriptions" chỉ thẳng đến việc sửa description.

### Sample Q9: Scenario Multi-Agent Research System (TS 2.3)
**Câu hỏi:** "During testing, you observe that the synthesis agent frequently needs to verify specific claims while combining findings. Currently, when verification is needed, the synthesis agent returns control to the coordinator, which invokes the web search agent, then re-invokes synthesis with results. This adds 2-3 round trips per task and increases latency by 40%. Your evaluation shows that 85% of these verifications are simple fact-checks (dates, names, statistics) while 15% require deeper investigation. What's the most effective approach to reduce overhead while maintaining system reliability?"

- **A.** Give the synthesis agent a scoped verify_fact tool for simple lookups, while complex verifications continue delegating to the web search agent through the coordinator. **(ĐÚNG)**
- **B.** Have the synthesis agent accumulate all verification needs and return them as a batch to the coordinator at the end of its pass, which then sends them all to the web search agent at once.
- **C.** Give the synthesis agent access to all web search tools so it can handle any verification need directly without round-trips through the coordinator.
- **D.** Have the web search agent proactively cache extra context around each source during initial research, anticipating what the synthesis agent might need to verify.

**Giải thích từng phương án (theo guide):**
- **A đúng:** Áp dụng nguyên tắc least privilege: synthesis agent chỉ nhận đúng thứ cần cho 85% trường hợp phổ biến (fact-check đơn giản), trong khi coordination pattern hiện tại được giữ cho các case phức tạp.
- **B sai:** Batch tạo ra blocking dependency, vì các bước synthesis sau có thể phụ thuộc vào fact đã được xác minh ở bước trước.
- **C sai:** Over-provisioning synthesis agent, vi phạm separation of concerns (và dẫn đến misuse theo K2.3.2).
- **D sai:** Dựa vào cache phỏng đoán, không thể dự đoán chắc chắn synthesis sẽ cần xác minh gì.
- **Bài học:** Các con số "85% đơn giản / 15% phức tạp" là dấu hiệu chọn tool liên vai trò phạm vi hẹp cho phần phổ biến và giữ đường đi qua coordinator cho phần còn lại.

### Câu liên quan: Sample Q8 (thuộc Domain 5, TS 5.3, nhất quán với TS 2.2)
"The web search subagent times out while researching a complex topic. You need to design how this failure information flows back to the coordinator agent. Which error propagation approach best enables intelligent recovery?"
- **A.** Return structured error context to the coordinator including the failure type, the attempted query, any partial results, and potential alternative approaches. **(ĐÚNG)**
- B. Automatic retry with exponential backoff within the subagent, returning a generic "search unavailable" status only after all retries are exhausted. Sai vì status chung chung che mất ngữ cảnh.
- C. Catch the timeout within the subagent and return an empty result set marked as successful. Sai vì đánh dấu thất bại là thành công, ngăn mọi khả năng phục hồi (đúng trap của S2.2.4).
- D. Propagate the timeout exception directly to a top-level handler that terminates the entire research workflow. Sai vì dừng cả workflow không cần thiết.
- Chi tiết thuộc Domain 5 do agent Domain 5 phụ trách.

(Liên quan thêm: **Sample Q1** của Domain 1 về `get_customer` bị bỏ qua. Đáp án là programmatic prerequisite, vì thứ tự tool có hậu quả tài chính thì cần enforcement xác định, không chỉ dựa vào prompt. Câu này do agent Domain 1 phụ trách.)

---

## PHẦN 4. PREPARATION EXERCISES LIÊN QUAN DOMAIN 2 (Section 8)

### Exercise 1: Build a Multi-Tool Agent with Escalation Logic (Domains 1, 2, 5)
Objective: "Practice designing an agentic loop with tool integration, structured error handling, and escalation patterns."

| Bước | Nội dung (theo guide) | Domain | Rèn gì cho D2 | Cần kiểm tra |
|---|---|---|---|---|
| 1 | Define 3-4 MCP tools with detailed descriptions that clearly differentiate each tool's purpose, expected inputs, and boundary conditions. Include at least two tools with similar functionality that require careful description to avoid selection confusion. | **D2 (TS 2.1)** | Viết description phân biệt; cố ý tạo cặp tool dễ nhầm (như get_customer/lookup_order) | Gửi request mơ hồ ("check my order", "update my info for order 123") và đo tỷ lệ chọn đúng trước và sau khi cải thiện description |
| 2 | Implement an agentic loop that checks stop_reason… Handle both "tool_use" and "end_turn". | D1 | (Gián tiếp) tool result, gồm cả `isError`, phải được đưa lại vào loop | Loop tiếp tục khi `tool_use`, dừng khi `end_turn` |
| 3 | Add structured error responses to your tools: include errorCategory (transient/validation/permission), isRetryable boolean, and human-readable descriptions. Test that the agent handles each error type appropriately (retrying transient errors, explaining business errors to the user). | **D2 (TS 2.2)** | Thiết kế metadata lỗi; phân biệt retryable và non-retryable | Lỗi transient giả lập thì agent retry; lỗi business (policy) thì agent không retry mà giải thích cho người dùng; lỗi validation thì agent sửa input hoặc hỏi lại |
| 4 | Implement a programmatic hook that intercepts tool calls to enforce a business rule (e.g., blocking operations above a threshold amount), redirecting to an escalation workflow when triggered. | D1/D5 (liên quan D2 qua tool call interception) | Ranh giới giữa error response của tool và enforcement bằng hook | Hoàn tiền vượt ngưỡng bị chặn và chuyển sang `escalate_to_human` |
| 5 | Test with multi-concern messages… verify the agent decomposes the request, handles each concern, and synthesizes a unified response. | D1/D5 | (Gián tiếp) chọn đúng tool cho từng concern | Mỗi concern được gọi đúng tool, câu trả lời cuối thống nhất |

### Exercise 2: Configure Claude Code for a Team Development Workflow (Domains 3, 2)
Objective: "Practice configuring CLAUDE.md hierarchies, custom slash commands, path-specific rules, and MCP server integration for a multi-developer project."

| Bước | Nội dung | Domain | Ghi chú cho D2 |
|---|---|---|---|
| 1 | Project-level CLAUDE.md với coding standards và testing conventions | D3 | |
| 2 | `.claude/rules/` với YAML frontmatter glob (`paths: ["src/api/**/*"]`, `["**/*.test.*"]`) | D3 | |
| 3 | Project-scoped skill trong `.claude/skills/` với `context: fork` và `allowed-tools` | D3 | `allowed-tools` cùng ý tưởng giới hạn tool theo vai trò (TS 2.3) |
| 4 | **"Configure an MCP server in .mcp.json with environment variable expansion for credentials. Add a personal experimental MCP server in ~/.claude.json and verify both are available simultaneously."** | **D2 (TS 2.4)** | Rèn K2.4.1, K2.4.2, K2.4.3, S2.4.1, S2.4.2. **Cần kiểm tra:** (a) `.mcp.json` không chứa secret thật, chỉ chứa `${VAR}`; (b) server vẫn chạy khi biến môi trường đã được set; (c) tool của cả hai server cùng xuất hiện trong một session |
| 5 | Plan mode và direct execution trên các task có độ phức tạp khác nhau | D3 | |

### Exercise 4: Design and Debug a Multi-Agent Research Pipeline (Domains 1, 2, 5)
Objective: "Practice orchestrating subagents, managing context passing, implementing error propagation, and handling synthesis with provenance tracking."

| Bước | Nội dung (theo guide) | Domain | Rèn gì cho D2 / cần kiểm tra |
|---|---|---|---|
| 1 | Coordinator delegating to at least two subagents; coordinator's allowedTools includes "Task"; each subagent receives its findings directly in its prompt | D1 (liên quan D2) | Phân bổ tool: coordinator cần `Task` để spawn subagent. Mỗi subagent chỉ có tool đúng vai trò (TS 2.3). Kiểm tra: thiếu "Task" thì coordinator không delegate được |
| 2 | Parallel subagent execution: multiple Task calls in a single response; measure latency | D1 | (Gián tiếp) |
| 3 | Structured output for subagents separating content from metadata: claim, evidence excerpt, source URL/document name, publication date; verify synthesis preserves attribution | D5/D4 (liên quan D2) | Cùng tinh thần I/O contract rõ ràng (S2.1.3) |
| 4 | **Implement error propagation: simulate a subagent timeout and verify the coordinator receives structured error context (failure type, attempted query, partial results). Test that the coordinator can proceed with partial results and annotate the final output with coverage gaps.** | **D2 (TS 2.2) + D5 (TS 5.3)** | Rèn S2.2.3 và S2.2.4. **Cần kiểm tra:** timeout không bị trả về như kết quả rỗng thành công; coordinator nhận đủ failure type, attempted query và partial results; báo cáo cuối có ghi chú coverage gap |
| 5 | Conflicting sources: preserve both values with attribution; distinguish well-established vs contested | D5 | |

### Từ mục "How to Prepare" (Section 7)
> "Design and test MCP tools: write tool descriptions that clearly differentiate similar tools. Implement structured error responses with error categories and retryable flags. Test tool selection reliability with ambiguous requests."

Ngoài ra: "Configure Claude Code for a real project: … and integrate at least one MCP server."

---

## PHẦN 5. APPENDIX (Section 17): CÁC MỤC THUỘC DOMAIN 2

### Technologies and Concepts that might appear (các mục liên quan D2)
- **MCP:** servers, tools, resources, isError flag, tool descriptions, tool distribution, `.mcp.json`, env var expansion. Toàn bộ mục này thuộc D2.
- **Built-in tools:** Read, Write, Edit, Bash, Grep, Glob (TS 2.5).
- **Claude API:** tool_use with JSON schemas, **tool_choice ("auto", "any", forced)** (TS 2.3, và TS 4.3), stop_reason ("tool_use", "end_turn") (D1), max_tokens, system prompts (TS 2.1 về keyword trong system prompt).
- **Claude Agent SDK:** … hooks (PostToolUse, tool call interception), subagent spawning via Task tool, **allowedTools** (liên quan phân bổ tool, TS 2.3, chủ yếu D1).
- **Claude Code:** `.claude/skills/` với `allowed-tools` (D3, cùng ý tưởng giới hạn tool).

### In-scope topics gắn với Domain 2
| Topic | Domain |
|---|---|
| Tool interface design (descriptions, split vs consolidate, naming) | **2** |
| MCP tool and resource design (resources for catalogs, tools for actions) | **2** |
| MCP server configuration (project vs user scope, env vars, multi-server) | **2** |
| Error handling and propagation (structured errors, error categories, local recovery) | **2, 5** |

### Out-of-scope liên quan D2 (sẽ KHÔNG ra đề)
- Deploying/hosting MCP servers (infrastructure, networking, container orchestration).
- API authentication, OAuth, key rotation, auth protocols. Đề chỉ hỏi env var expansion, không đi sâu vào auth.
- Rate limiting, quotas.
- Detailed language/framework implementation (ngoài cấu hình tool và schema).
- Streaming API / SSE, computer use, vision.

Hệ quả khi làm bài: phương án nào kéo câu hỏi sang hạ tầng (container, OAuth flow, rate limiter) thường là nhiễu, vì đề tập trung vào thiết kế interface và cấu hình.

---

## PHẦN 6. BẢNG DECISION RULES VÀ EXAM TRAPS (đầy đủ)

| Khi câu hỏi nói về… | Chọn | Phương án sai thường gặp | TS / nguồn |
|---|---|---|---|
| Agent chọn nhầm giữa hai tool tương tự, description sơ sài | **Mở rộng description** (input formats, example queries, edge cases, when-to-use vs alternatives) làm *first step* | Few-shot routing (tốn token, không sửa root cause); routing layer theo keyword (over-engineered); gộp tool (quá nhiều công sức cho first step) | TS 2.1, Sample Q2 |
| Hai tool có description gần như trùng nhau | **Đổi tên và viết lại description** để xóa chồng lấn; hoặc **tách** tool generic thành tool chuyên biệt có I/O contract | Giữ tên, thêm quy tắc vào prompt | TS 2.1 |
| Description đã tốt nhưng vẫn misroute | **Rà system prompt** tìm chỉ dẫn nhạy cảm với keyword gây liên kết tool ngoài ý muốn | Viết lại description lần nữa | TS 2.1 |
| Agent chọn Grep thay vì MCP tool mạnh hơn | **Cải thiện description của MCP tool** (capabilities, outputs) | Gỡ built-in tool | TS 2.4 |
| Báo lỗi tool | **isError + errorCategory + isRetryable + message dễ đọc** | "Operation failed" chung chung (agent không chọn được cách phục hồi) | TS 2.2 |
| Vi phạm business rule (policy) | **Non-retryable (`retriable: false`) + lời giải thích thân thiện với khách** | Đánh dấu retryable; lỗi chung chung | TS 2.2 |
| Query thành công nhưng 0 kết quả, so với timeout | **Kết quả rỗng hợp lệ khác lỗi truy cập**, báo khác nhau | Trả kết quả rỗng cho timeout | TS 2.2, Sample Q8 C |
| Lỗi transient trong subagent | **Phục hồi tại chỗ**; chỉ báo lên lỗi không giải quyết được, kèm partial results và những gì đã thử | Đẩy mọi trục trặc nhỏ lên; nuốt lỗi im lặng | TS 2.2, Sample Q8 |
| Agent có 18 tool và chọn sai | **Thu hẹp về 4-5 tool** vai trò cần | Cấp thêm tool, prompt dài hơn | TS 2.3 |
| Agent chuyên biệt dùng sai tool ngoài vai trò | **Giới hạn tool set**; dùng tool có ràng buộc (fetch_url thành load_document có kiểm tra URL) | Cảnh báo trong prompt | TS 2.3 |
| Nhu cầu liên vai trò đơn giản, thường xuyên | **Tool liên vai trò phạm vi hẹp** (verify_fact), case phức tạp vẫn qua coordinator | Cấp toàn bộ toolset (over-provisioning); batch request (blocking deps); cache phỏng đoán | TS 2.3, Sample Q9 |
| Phải đảm bảo có tool call (không phải text) | `tool_choice: "any"` | `"auto"` (có thể trả text) | TS 2.3 |
| Một tool cụ thể phải chạy trước | **Forced** `{"type":"tool","name":"extract_metadata"}`, các bước sau ở follow-up turns | `"any"` (mô hình tự chọn tool) | TS 2.3 |
| MCP server dùng chung cho team | **`.mcp.json` (project scope, trong VCS) + `${ENV_VAR}` cho secret** | Hard-code token; đặt trong `~/.claude.json` | TS 2.4 |
| Server cá nhân/thử nghiệm | **`~/.claude.json` (user scope)** | Commit vào `.mcp.json` | TS 2.4 |
| Nhiều server cùng được cấu hình | **Mọi tool được discover khi kết nối và dùng được đồng thời** | "Mỗi lúc chỉ một server hoạt động" | TS 2.4 |
| Agent gọi nhiều tool thăm dò để biết có dữ liệu gì | **Expose content catalog dạng MCP resource** (issue summaries, doc hierarchies, DB schemas) | Thêm tool list/search | TS 2.4 |
| Tích hợp phổ biến (Jira, GitHub…) | **MCP server cộng đồng có sẵn** | Tự viết server (để dành custom cho quy trình đặc thù của team) | TS 2.4 |
| Tìm theo *nội dung* file | **Grep** | Glob | TS 2.5 |
| Tìm file theo *tên/pattern* (`**/*.test.tsx`) | **Glob** | Grep | TS 2.5 |
| Edit thất bại vì old text không duy nhất | **Read + Write** toàn file | old_string cực lớn, hack replace_all, chèn bằng Bash | TS 2.5 |
| Tìm hiểu codebase lạ | **Từng bước**: Grep tìm entry, Read theo import/luồng | Đọc tất cả file ngay từ đầu | TS 2.5 |
| Truy vết qua wrapper module | **Liệt kê mọi tên export trước**, rồi Grep từng tên | Chỉ Grep tên gốc | TS 2.5 |

Quy tắc meta để chọn đáp án (rút ra từ lời giải thích của guide):
- Câu hỏi có cụm "**first step**": chọn cách ít công sức, sửa đúng root cause (không tái kiến trúc, không thêm hạ tầng).
- Phương án có "**generic / uniform / marked as successful / terminate entire workflow**": gần như chắc chắn sai.
- Phương án "**give access to all tools**": vi phạm least privilege và separation of concerns.
- Phương án "**routing layer / classifier / keyword parser**" trong khi chưa thử sửa description: over-engineered.

---

## PHẦN 7. LIÊN KẾT VỚI CÁC DOMAIN KHÁC

- **tool_choice cho structured output**, liên kết với **Domain 4 TS 4.3**: cùng các lựa chọn `auto`/`any`/forced, dùng cho extraction schema. Ở D4, mục tiêu là đảm bảo output đúng schema. Ở D2, mục tiêu là đảm bảo thứ tự và việc gọi tool.
- **Structured errors và phục hồi tại chỗ (TS 2.2)**, liên kết với **Domain 5 TS 5.3**: lan truyền lỗi giữa các agent (Sample Q8), coverage gap, partial results.
- **Giới hạn tool theo subagent (TS 2.3)**, liên kết với **Domain 1 TS 1.3** (AgentDefinition tool restrictions, `allowedTools` có "Task" cho coordinator) và **Domain 3 TS 3.2** (`allowed-tools` trong skill frontmatter).
- **Phạm vi `.mcp.json` / `~/.claude.json` (TS 2.4)** song song với cách phân phạm vi CLAUDE.md (`~/.claude/CLAUDE.md` và project CLAUDE.md) và commands (`~/.claude/commands/` và `.claude/commands/`) ở **Domain 3**, cùng logic "chia sẻ qua VCS hay cá nhân" (Sample Q4).
- **Thứ tự tool có hậu quả business**, liên kết với **Domain 1** (Sample Q1: programmatic prerequisite/hook). D2 lo việc *chọn đúng tool*; D1 lo việc *ép thứ tự một cách xác định*.
- **Khám phá codebase từng bước (TS 2.5)**, liên kết với **Domain 5** (quản lý context, tránh làm đầy context window) và **Domain 3** (Explore subagent, plan mode).

Phần nào của câu hỏi thuộc các domain trên thì hỏi agent domain tương ứng: `ccar-f-domain-1`, `ccar-f-domain-3`, `ccar-f-domain-4`, `ccar-f-domain-5`.

---

## PHẦN 8. CHECKLIST TỰ HỌC

**TS 2.1**
- [ ] Giải thích được vì sao description là cơ chế chính để chọn tool, và hậu quả của description sơ sài.
- [ ] Viết được description đủ: purpose, input formats, outputs, example queries, edge cases, boundaries / when-vs-alternatives.
- [ ] Biết khi nào **đổi tên** (analyze_content thành extract_web_results), khi nào **tách** (analyze_document thành 3 tool), và vì sao **gộp** không phải "first step".
- [ ] Nhận ra dấu hiệu system prompt có keyword gây misrouting.
- [ ] Trả lời Sample Q2 và giải thích được vì sao A, C, D sai.

**TS 2.2**
- [ ] Biết `isError` dùng để làm gì.
- [ ] Phân biệt được 4 loại lỗi (transient, validation, business, permission) và phản ứng đúng cho từng loại.
- [ ] Viết được error payload có `errorCategory`, `isRetryable`, message, và `customerMessage` cho lỗi business.
- [ ] Giải thích vì sao "Operation failed" là sai.
- [ ] Phân biệt "access failure" với "valid empty result".
- [ ] Mô tả được pattern subagent phục hồi tại chỗ, báo lên kèm partial results và attempted.
- [ ] Trả lời Sample Q8 (D5) và giải thích lỗi của B, C, D.

**TS 2.3**
- [ ] Nhớ mốc 18 tool so với 4-5 tool và lý do.
- [ ] Giải thích misuse khi agent có tool ngoài chuyên môn (synthesis agent đi web search).
- [ ] Phân bổ được tool cho coordinator, web search, doc analysis, synthesis, report.
- [ ] Biết thay tool generic bằng tool có ràng buộc (fetch_url thành load_document).
- [ ] Biết thiết kế tool liên vai trò phạm vi hẹp (verify_fact) và giữ case phức tạp đi qua coordinator.
- [ ] Phân biệt `"auto"`, `"any"`, forced; biết forced chỉ áp dụng cho lượt đó, các bước sau ở follow-up turns.
- [ ] Trả lời Sample Q9 và giải thích được vì sao B, C, D sai.

**TS 2.4**
- [ ] Biết chọn `.mcp.json` hay `~/.claude.json` theo tiêu chí chia sẻ hay cá nhân.
- [ ] Viết được `.mcp.json` dùng `${GITHUB_TOKEN}`.
- [ ] Biết mọi server được discover khi kết nối và dùng đồng thời.
- [ ] Phân biệt MCP **tools** (hành động) với **resources** (catalog), và biết khi nào dùng resource để giảm lượt gọi thăm dò.
- [ ] Biết cách sửa khi agent chọn Grep thay vì MCP tool: cải thiện description.
- [ ] Biết ưu tiên server cộng đồng cho Jira/GitHub, custom cho quy trình đặc thù.
- [ ] Biết các chủ đề out-of-scope: hosting MCP, OAuth, key rotation.

**TS 2.5**
- [ ] Grep tìm nội dung, Glob tìm theo tên/đường dẫn: không nhầm.
- [ ] Edit cần anchor duy nhất; khi fail thì Read rồi Write.
- [ ] Mô tả được quy trình khám phá codebase từng bước.
- [ ] Truy vết qua wrapper: liệt kê export và alias, rồi Grep từng tên.

**Thực hành**
- [ ] Làm Exercise 1 bước 1 và 3: tạo cặp tool dễ nhầm, test bằng request mơ hồ, test 3-4 loại lỗi.
- [ ] Làm Exercise 2 bước 4: `.mcp.json` có env var cộng `~/.claude.json`, kiểm tra cả hai cùng hoạt động.
- [ ] Làm Exercise 4 bước 4: giả lập timeout, kiểm tra coordinator nhận structured error và ghi chú coverage gap.
- [ ] Làm thêm câu luyện tập trong practice bank `/run/media/duytt26/New Volume/Stuff/CCDF-A/labs/claude_study/ccar-f/CCAR-F_Questions_and_Answers.txt` (175 câu, đáp án trong `[ngoặc vuông]`), lọc theo các từ khóa `description`, `MCP`, `.mcp.json`, `isError`, `isRetryable`, `tool_choice`, `Grep`, `Glob`, `Edit`. Lưu ý: đây là ngân hàng luyện tập, **không phải** Exam Guide.

---

**File đã dùng:**
- `/run/media/duytt26/New Volume/Stuff/CCDF-A/labs/claude_study/ccar-f/Claude_Certified_Architect_-_Foundations_Exam_Guide.pdf` (trang 9–12, 24–33)
- `/run/media/duytt26/New Volume/Stuff/CCDF-A/.claude/skills/ccar-f-guide/references/exam-overview.md` (mục 4, 5, 7, 8, 9, 17)