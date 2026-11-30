# DOMAIN 4: Prompt Engineering & Structured Output (20% số câu tính điểm)

> Nguồn chính: Exam Guide CCAR-F v1.1, Domain 4 (trang 16–20 của PDF), Sample Questions 11–12 (trang 34–35), Exercise 3 (trang 26–27) và Appendix (section 17 của `exam-overview.md`).
> Mọi chỗ ghi **"ngoài Exam Guide"** là kiến thức chung hoặc suy luận của tôi, không phải nội dung chính thức.
> Câu hỏi luyện tập trong practice bank (`labs/claude_study/ccar-f/CCAR-F_Questions_and_Answers.txt`) được ghi là **"practice bank Qn"**. Đây không phải đề chính thức.

---

## PHẦN 1. TỔNG QUAN DOMAIN

### 1.1 Trọng số và vị trí
| Domain | Tên | Trọng số |
|---|---|---|
| 1 | Agentic Architecture & Orchestration | 27% |
| 2 | Tool Design & MCP Integration | 18% |
| 3 | Claude Code Configuration & Workflows | 20% |
| **4** | **Prompt Engineering & Structured Output** | **20%** |
| 5 | Context Management & Reliability | 15% |

Domain 4 chiếm 20%, ngang Domain 3 và chỉ đứng sau Domain 1. Đề thi có 4 trong 6 scenario, chọn ngẫu nhiên. Domain 4 là domain chính của 2 scenario, nên xác suất bạn gặp ít nhất một trong hai là rất cao.

### 1.2 Các scenario mà Domain 4 xuất hiện

**Scenario 5: Claude Code for Continuous Integration** (domain chính: 3, 4)
- *Bối cảnh:* Claude Code được nhúng vào pipeline CI/CD để làm automated code review, sinh test (test generation) và viết PR feedback. Yêu cầu cốt lõi là feedback phải **actionable** và **ít false positive**.
- *Phần thuộc Domain 4:* viết review criteria rõ ràng (TS 4.1), dùng few-shot để chuẩn hóa format finding (TS 4.2), thêm `detected_pattern` cho vòng phản hồi (TS 4.4), chọn sync API hay batch API cho từng workflow (TS 4.5, Sample Q11), kiến trúc review nhiều instance và nhiều pass (TS 4.6, Sample Q12).
- *Phần thuộc Domain 3* (agent khác lo): cờ `-p`, `--output-format json`, `--json-schema`, CLAUDE.md cho testing standards.

**Scenario 6: Structured Data Extraction** (domain chính: 4, 5)
- *Bối cảnh:* trích xuất thông tin từ tài liệu phi cấu trúc (hóa đơn, hợp đồng, bài báo khoa học, công thức nấu ăn, tin tức...), validate bằng JSON schema, đòi hỏi độ chính xác cao, xử lý edge case và tích hợp xuống hệ thống downstream.
- *Phần thuộc Domain 4:* tool_use kết hợp JSON schema, tool_choice, nullable fields, enum "other"/"unclear" (TS 4.3), few-shot cho tài liệu có cấu trúc khác nhau (TS 4.2), validation-retry (TS 4.4), Message Batches API (TS 4.5).
- *Phần thuộc Domain 5:* field-level confidence, human review routing, calibration với labeled validation set (TS 5.5).

**Xuất hiện gián tiếp** (suy luận của tôi, ngoài Exam Guide): kỹ thuật Domain 4 như explicit criteria + few-shot và structured output cũng có trong Scenario 1 (Customer Support: tiêu chí escalation, chọn tool khi request mơ hồ) và Scenario 3 (Multi-Agent Research: structured output của subagent). Sample Q3 (Scenario 1) có đáp án là "explicit criteria + few-shot", nhưng guide xếp câu này vào Domain 5.

### 1.3 Sáu task statement
| TS | Tên | Câu hỏi cốt lõi |
|---|---|---|
| 4.1 | Design prompts with explicit criteria to improve precision and reduce false positives | Làm sao để model báo **đúng thứ cần báo**? |
| 4.2 | Apply few-shot prompting to improve output consistency and quality | Làm sao để output **nhất quán** và xử lý được **ca mơ hồ**? |
| 4.3 | Enforce structured output using tool use and JSON schemas | Làm sao **đảm bảo** output đúng schema mà không bịa dữ liệu? |
| 4.4 | Implement validation, retry, and feedback loops for extraction quality | Output đúng schema nhưng **sai nghĩa** thì xử lý thế nào? |
| 4.5 | Design efficient batch processing strategies | Khi nào dùng **batch** (rẻ hơn 50%), khi nào dùng **sync**? |
| 4.6 | Design multi-instance and multi-pass review architectures | Làm sao review **đáng tin** khi tự review kém và PR lớn? |

### 1.4 Ý tưởng xuyên suốt
Cả domain xoay quanh một chuỗi: **output của model phải đáng tin, đọc được bằng máy, và có chi phí hợp lý**.
1. **Nói rõ muốn gì** (4.1: tiêu chí cụ thể thay cho tính từ mơ hồ).
2. **Cho xem ví dụ** khi lời mô tả chưa đủ (4.2: few-shot).
3. **Khóa cứng hình dạng output** (4.3: tool_use + schema). Hình dạng đúng chưa có nghĩa là nội dung đúng.
4. **Kiểm tra nội dung và sửa có hướng dẫn** (4.4: validation ngữ nghĩa, retry kèm lỗi cụ thể, biết khi nào retry vô ích).
5. **Chạy ở quy mô lớn với chi phí thấp** (4.5: batch cho việc không gấp).
6. **Kiểm tra chéo bằng một góc nhìn độc lập** (4.6: instance độc lập, chia pass).

Mẫu chung của đáp án đúng trong domain này: **cơ chế cụ thể, có cấu trúc, đánh vào gốc rễ**. Đáp án sai thường là lời dặn mơ hồ ("be conservative"), nâng cấp phần cứng hoặc model ("bigger context"), đẩy việc sang người khác ("bắt dev chia nhỏ PR") hoặc hack hậu xử lý (regex, tự sửa số).

---

## PHẦN 2. CHI TIẾT TỪNG TASK STATEMENT

---

### TASK STATEMENT 4.1: Design prompts with explicit criteria to improve precision and reduce false positives

#### Knowledge

**K4.1.1**
> The importance of explicit criteria over vague instructions (e.g., "flag comments only when claimed behavior contradicts actual code behavior" vs "check that comments are accurate")

- **Ý nghĩa:** Prompt phải nêu **điều kiện cụ thể, kiểm chứng được** để báo một vấn đề, thay cho mục tiêu chung chung. "Check that comments are accurate" là mục tiêu. "Flag only when claimed behavior contradicts actual code behavior" là tiêu chí: comment nói X, code làm Y, X mâu thuẫn Y thì mới báo.
- **Vì sao:** Với lời dặn mơ hồ, model tự định nghĩa "accurate". Nó sẽ báo comment hơi lỗi thời, thiếu chi tiết, sai ngữ pháp, thiếu `@param`... Đó là hàng loạt false positive mà dev thấy vô nghĩa. Tiêu chí rõ ràng thu hẹp vùng cần báo về đúng loại vấn đề có giá trị (comment gây hiểu sai hành vi).
- **Ví dụ (Scenario 5):** comment `// returns null if user not found` trong khi code `throw UserNotFoundException`. Đây là mâu thuẫn hành vi, nên báo. Comment `// get user` cho hàm `fetchUserById` chỉ là comment sơ sài, không mâu thuẫn, nên không báo.
- **Đề thi hỏi thế nào:** "Review bot báo quá nhiều comment-accuracy issue mà dev bỏ qua. Cách nào tốt nhất?" Đáp án đúng: **viết lại tiêu chí thành điều kiện cụ thể** (mâu thuẫn hành vi). Đáp án sai hấp dẫn: "yêu cầu model cẩn thận hơn", "chỉ báo khi chắc chắn", thêm ngưỡng confidence, tắt hẳn tính năng.

**K4.1.2**
> How general instructions like "be conservative" or "only report high-confidence findings" fail to improve precision compared to specific categorical criteria

- **Ý nghĩa:** Các lời dặn chung kiểu "be conservative" hay "only report high-confidence findings" **không cải thiện precision** đáng kể. Thứ có hiệu quả là **tiêu chí theo loại (categorical)**: báo loại A, B; bỏ qua loại C, D.
- **Vì sao:** "Conservative" và "high-confidence" không cho model biết ranh giới nằm ở đâu. Model không có thang confidence được calibrate sẵn (xem Domain 5). Lời dặn này thường gây tác dụng phụ: **giảm recall** (bỏ sót bug thật) trong khi false positive thuộc loại sai vẫn còn, vì model vẫn tự tin về những thứ thực ra không đáng báo. Practice bank Q69 mô tả đúng hiện tượng này: prompt "only report high-confidence issues" làm lọt race condition gây outage.
- **Ví dụ (Scenario 5):** Thêm "be conservative" vào prompt thì số finding giảm 30%, nhưng bị cắt ngẫu nhiên cả bug thật lẫn style nit. Thay bằng "Report: logic bugs, security vulnerabilities, data loss risks. Skip: naming, formatting, patterns consistent with the rest of the file" thì style nit biến mất có chủ đích và bug vẫn được giữ.
- **Đề thi hỏi thế nào:** Đáp án sai kinh điển là **"Add instructions to be conservative / only flag definite issues"** (practice bank Q158 B). Đáp án đúng là categorical criteria, hoặc few-shot phân biệt pattern chấp nhận được với issue thật (TS 4.2).

**K4.1.3**
> The impact of false positive rates on developer trust: high false positive categories undermine confidence in accurate categories

- **Ý nghĩa:** Khi **một loại** finding có tỉ lệ false positive cao, dev mất niềm tin vào **toàn bộ** công cụ, kể cả các loại vốn chính xác.
- **Vì sao:** Dev không phân tích thống kê theo từng loại. Họ chỉ thấy "bot này hay báo sai" rồi bắt đầu bỏ qua mọi comment, kể cả cảnh báo security đúng. Một loại nhiễu có thể kéo sập giá trị của cả hệ thống.
- **Ví dụ (Scenario 5):** Loại "performance suggestion" sai 60%, loại "SQL injection" đúng 95%. Sau vài tuần, dev resolve hàng loạt comment mà không đọc, và một SQL injection thật bị bỏ qua.
- **Đề thi hỏi thế nào:** Câu hỏi thường mô tả "dev bắt đầu phớt lờ finding" và yêu cầu nhận ra **nguyên nhân là một category nhiễu**. Từ đó dẫn tới S4.1.2 (tạm tắt category đó). Đáp án sai: giữ nguyên vì "các category khác vẫn đúng", hoặc gỡ bỏ toàn bộ công cụ.

#### Skills

**S4.1.1**
> Writing specific review criteria that define which issues to report (bugs, security) versus skip (minor style, local patterns) rather than relying on confidence-based filtering

- **Ý nghĩa:** Viết prompt có hai danh sách rõ ràng: **REPORT** (bugs, security...) và **SKIP** (style nhỏ, pattern cục bộ đã là convention). Không dựa vào lọc theo confidence.
- **Vì sao:** Danh sách SKIP quan trọng ngang danh sách REPORT. Không có SKIP, model mặc định "cái gì cải thiện được thì báo". "Local patterns" là cách code mà repo hoặc file đã dùng nhất quán (ví dụ dùng `any` trong file test, `print` trong script). Báo những thứ này là chống lại convention của team.
- **Ví dụ (Scenario 5):**
  - REPORT: null dereference, race condition, unvalidated input vào SQL hoặc shell, sai off-by-one ảnh hưởng logic, secret bị hardcode.
  - SKIP: đặt tên biến, thứ tự import, độ dài dòng (linter lo), pattern giống phần còn lại của file, gợi ý refactor không có bug cụ thể.
- **Đề thi hỏi thế nào:** Đáp án đúng: "define explicit report/skip categories". Đáp án sai: "only report findings with confidence > 0.8", "be conservative", hậu xử lý bằng keyword filter (practice bank Q158 C).

**S4.1.2**
> Temporarily disabling high false-positive categories to restore developer trust while improving prompts for those categories

- **Ý nghĩa:** Khi một category có false positive cao, **tạm tắt riêng category đó** để lấy lại niềm tin, **song song** với việc cải thiện prompt cho nó. Cải thiện xong, đo lại, đạt yêu cầu thì bật lại.
- **Vì sao:** Đây là cách cắt lỗ nhanh mà vẫn giữ giá trị của các category tốt (K4.1.3). Để category nhiễu chạy tiếp trong lúc sửa prompt thì niềm tin tiếp tục giảm. Tắt cả hệ thống thì mất luôn phần có giá trị.
- **Ví dụ (Scenario 5):** Category "documentation completeness" có 70% bị dismiss. Team tắt category này, giữ bug và security, rồi dùng dữ liệu `detected_pattern` (TS 4.4) để xem pattern nào gây nhiễu, viết lại tiêu chí và few-shot, thử trên tập mẫu, sau đó bật lại.
- **Đề thi hỏi thế nào:** Đáp án đúng có hai vế: "temporarily disable X **while** improving its prompt". Đáp án sai: tắt toàn bộ tool; giữ nguyên và "nhắc dev đọc kỹ"; tắt vĩnh viễn (mất khả năng phát hiện); hạ ngưỡng confidence chung cho mọi category.

**S4.1.3**
> Defining explicit severity criteria with concrete code examples for each severity level to achieve consistent classification

- **Ý nghĩa:** Mỗi mức severity (critical, high, medium, low) cần **định nghĩa rõ** và **ví dụ code cụ thể** để model phân loại nhất quán.
- **Vì sao:** Không có định nghĩa thì cùng một loại lỗi lúc bị gắn "high", lúc "medium", tùy cách diễn đạt của PR. Ví dụ code cụ thể neo ranh giới giữa các mức tốt hơn nhiều so với định nghĩa bằng chữ (gắn với TS 4.2).
- **Ví dụ (Scenario 5):** `critical`: `query = f"SELECT * FROM users WHERE id={user_input}"` (SQL injection, khai thác được). `high`: thiếu `await` khiến lỗi bị nuốt mất trong payment flow. `medium`: thiếu xử lý timeout ở HTTP call nội bộ. `low`: log thiếu context.
- **Đề thi hỏi thế nào:** "Severity label không nhất quán giữa các PR" → **severity criteria + concrete code examples per level**. Đáp án sai: "instruct the model to be consistent", dùng nhiều run rồi lấy trung bình, đổi model.

#### Snippet minh họa TS 4.1 (minh họa, không có trong Exam Guide)
```text
<review_criteria>
REPORT only these categories:
1. bug: logic that produces wrong results, crashes, or data loss
2. security: injection, authz bypass, secrets in code, unsafe deserialization
3. comment_mismatch: ONLY when a comment's claimed behavior contradicts what the code
   actually does (e.g., comment says "returns null", code throws)

SKIP (never report):
- naming, formatting, import order (handled by linters)
- patterns already used consistently elsewhere in the same file/module
- "could be cleaner" refactors with no concrete defect
- missing/terse comments that do not contradict behavior
</review_criteria>

<severity_levels>
critical: exploitable or data-destroying.
  Example: cursor.execute(f"DELETE FROM orders WHERE id={req.args['id']}")
high: wrong results in a core path, no data loss.
  Example: `if total > limit:` where spec requires `>=` for the credit limit check
medium: failure only in edge/error paths.
  Example: requests.get(url) with no timeout in a background job
low: diagnosability issues.
  Example: `except Exception: log.error("failed")` without the exception details
</severity_levels>
```

**Tóm tắt TS 4.1:** Precision đến từ **tiêu chí theo loại (REPORT/SKIP)** và **định nghĩa severity kèm ví dụ code**, không đến từ lời dặn "conservative/high-confidence". Một category nhiễu làm mất niềm tin vào cả hệ thống, nên **tạm tắt riêng category đó trong lúc sửa prompt**.

---

### TASK STATEMENT 4.2: Apply few-shot prompting to improve output consistency and quality

#### Knowledge

**K4.2.1**
> Few-shot examples as the most effective technique for achieving consistently formatted, actionable output when detailed instructions alone produce inconsistent results

- **Ý nghĩa:** Khi đã có hướng dẫn chi tiết mà output vẫn lệch format hoặc lệch chất lượng, **few-shot examples là kỹ thuật hiệu quả nhất** để làm output nhất quán và actionable.
- **Vì sao:** Mô tả bằng lời luôn để lại khoảng trống diễn giải ("ngắn gọn" là bao nhiêu? "suggested fix" ở dạng code hay mô tả?). Ví dụ cho model thấy chính xác output trông thế nào, nên nó bắt chước được cả cấu trúc, độ dài lẫn giọng văn.
- **Ví dụ (Scenario 5):** Prompt đã ghi "mỗi finding gồm location, issue, severity, fix", nhưng output lúc là đoạn văn, lúc là bullet, lúc thiếu fix. Thêm 2–3 ví dụ finding hoàn chỉnh thì format ổn định.
- **Đề thi hỏi thế nào:** Câu hỏi luôn có tín hiệu **"detailed instructions already exist but output is inconsistent"** → few-shot. Đáp án sai: viết hướng dẫn dài hơn, đặt temperature 0 (practice bank Q21 C), đổi model mạnh hơn (practice bank Q21 B).

**K4.2.2**
> The role of few-shot examples in demonstrating ambiguous-case handling (e.g., tool selection for ambiguous requests, branch-level test coverage gaps)

- **Ý nghĩa:** Few-shot đặc biệt có giá trị cho **ca mơ hồ**, nơi quy tắc khó diễn đạt bằng lời. Guide nêu hai ví dụ: chọn tool khi request mơ hồ, và phát hiện thiếu test ở cấp nhánh (branch-level).
- **Vì sao:** Ca rõ ràng thì model tự làm đúng. Ca mơ hồ cần được minh họa cách ra quyết định. Với branch coverage, model dễ nhận ra "hàm không có test" nhưng bỏ sót "hàm có test, nhưng nhánh `else` hoặc nhánh xử lý lỗi thì không". Một ví dụ cụ thể (code có nhánh chưa test, kèm comment chỉ ra test case còn thiếu) dạy được đúng điểm mù này.
- **Ví dụ:** (Scenario 5) practice bank Q94: model nhận ra hàm không có test nhưng bỏ sót nhánh chưa test. Đáp án đúng: **few-shot với code có nhánh chưa được test, đi kèm review comment chỉ ra test case còn thiếu**. (Scenario 1) "Tôi muốn lấy lại tiền đơn #123" nằm giữa `process_refund` và `issue_credit`, và ví dụ cho thấy cách chọn.
- **Đề thi hỏi thế nào:** Đáp án sai trong Q94: multi-pass pipeline tách nhánh rồi đối chiếu (quá phức tạp, trái với yêu cầu "without overcomplicating"); chỉ thêm lời dặn "enumerate each branch" (vẫn là instruction thuần); xen kẽ code và test (không đánh vào điểm mù). *Lưu ý liên domain:* nếu chọn sai tool vì **tool description sơ sài**, bước đầu tiên là sửa description (Domain 2 TS 2.1, Sample Q2), không phải few-shot.

**K4.2.3**
> How few-shot examples enable the model to generalize judgment to novel patterns rather than matching only pre-specified cases

- **Ý nghĩa:** Ví dụ tốt dạy **cách phán đoán**, không chỉ dạy các ca cụ thể. Nhờ đó model **khái quát hóa** được sang pattern chưa từng thấy.
- **Vì sao:** Danh sách quy tắc ("không báo X, Y, Z") chỉ khớp đúng X, Y, Z. Gặp W, model không biết làm gì. Ví dụ có kèm lý do ("pattern này an toàn **vì** input đã được validate ở middleware") truyền đạt **nguyên tắc** đằng sau, nên model áp dụng được cho W.
- **Ví dụ (Scenario 5):** practice bank Q158: 35% false positive rơi vào các pattern như style trái convention, cảnh báo security cho pattern an toàn trong bối cảnh deploy, gợi ý performance gây hại. Đáp án đúng: **few-shot với code snippet có chú thích, phân biệt pattern chấp nhận được với issue thật trong từng category**. Câu hỏi nhấn vào chữ "generalize to novel code patterns".
- **Đề thi hỏi thế nào:** Đáp án sai: "comprehensive written specification of all patterns not to flag" (chỉ khớp ca đã liệt kê, không khái quát), "be conservative", keyword filter hậu xử lý.

**K4.2.4**
> The effectiveness of few-shot examples for reducing hallucination in extraction tasks (e.g., handling informal measurements, varied document structures)

- **Ý nghĩa:** Trong extraction, few-shot giúp **giảm hallucination**, đặc biệt với dữ liệu "không chuẩn" (đo lường không chính thức như "a handful", "a splash") và tài liệu có cấu trúc khác nhau.
- **Vì sao:** Gặp "a handful of basil", model có xu hướng **bịa số cụ thể** ("30g") để điền vào field `quantity`, hoặc bỏ trống. Ví dụ cho thấy cách xử lý đúng (giữ nguyên văn "a handful", unit = null) loại bỏ cả hai lỗi.
- **Ví dụ (Scenario 6):** practice bank Q126: 23% số lần sửa của reviewer là do informal measurements. Đáp án đúng: **few-shot minh họa cách giữ nguyên văn informal measurement thay vì quy đổi hoặc bỏ qua**.
- **Đề thi hỏi thế nào:** Đáp án sai: fine-tune trên dữ liệu đã sửa (fine-tuning nằm **ngoài phạm vi** kỳ thi theo Appendix); thêm enum `measurement_type` (không dạy cách điền); hậu xử lý bằng pattern matching để tự điền giá trị.

#### Skills

**S4.2.1**
> Creating 2-4 targeted few-shot examples for ambiguous scenarios that show reasoning for why one action was chosen over plausible alternatives

- **Ý nghĩa:** Dùng **2–4 ví dụ có chủ đích** cho ca mơ hồ. Mỗi ví dụ **giải thích vì sao chọn hành động này thay vì các lựa chọn hợp lý khác**.
- **Vì sao:**
  - *2–4, không phải 1:* một ví dụ dễ bị bắt chước máy móc. *Không phải 20:* tốn token và dễ khiến model khớp ca cụ thể thay vì khái quát (K4.2.3).
  - *"Targeted":* nhắm vào đúng ranh giới mơ hồ, không phải ca dễ.
  - *"Reasoning vs plausible alternatives":* ví dụ chỉ có đáp án thì model học được "cái gì". Có lý do so với phương án khác thì model học được "vì sao", tức là ranh giới quyết định.
- **Ví dụ (Scenario 1/5):** "Request: 'Hoàn tiền đơn #123, hàng bị vỡ'. Action: process_refund. Why not issue_credit: khách yêu cầu hoàn tiền rõ ràng và đơn còn trong hạn đổi trả; credit chỉ dùng khi khách đồng ý nhận store credit."
- **Đề thi hỏi thế nào:** Đáp án đúng thường có cụm "2-4 examples ... showing reasoning". Đáp án sai: "add 15-20 examples covering every case", ví dụ chỉ có input/output không kèm lý do, ví dụ chỉ chứa ca dễ.

**S4.2.2**
> Including few-shot examples that demonstrate specific desired output format (location, issue, severity, suggested fix) to achieve consistency

- **Ý nghĩa:** Ví dụ few-shot phải thể hiện **đúng format mong muốn**, ví dụ bốn thành phần của một finding: **location, issue, severity, suggested fix**.
- **Vì sao:** Finding thiếu location thì dev không tìm được chỗ. Thiếu fix thì không actionable. Severity không đồng nhất thì không phân loại ưu tiên được. Ví dụ đúng format đảm bảo đủ thành phần mỗi lần.
- **Ví dụ (Scenario 5):** xem snippet bên dưới. Khi kết hợp với `--output-format json --json-schema` (Domain 3 TS 3.6), cấu trúc còn được ép cứng.
- **Đề thi hỏi thế nào:** "PR comments thiếu nhất quán, lúc thiếu fix, lúc thiếu dòng" → few-shot minh họa format. Đáp án sai: thêm câu "always include a fix" (instruction thuần, vốn đã có mà vẫn lệch).

**S4.2.3**
> Providing few-shot examples distinguishing acceptable code patterns from genuine issues to reduce false positives while enabling generalization

- **Ý nghĩa:** Dùng **cặp ví dụ đối lập**: một đoạn code trông đáng ngờ nhưng **chấp nhận được** (kèm lý do không báo) và một đoạn tương tự nhưng là **issue thật** (kèm lý do báo).
- **Vì sao:** False positive thường đến từ pattern "trông giống lỗi". Cặp đối lập dạy model đặc điểm phân biệt, nên giảm false positive mà không giảm recall, và khái quát sang pattern mới (K4.2.3).
- **Ví dụ (Scenario 5):** `eval(config_string)` với config từ file nội bộ build-time là chấp nhận được trong bối cảnh này. `eval(request.body)` là issue thật (RCE). Practice bank Q158 D có đúng mẫu này.
- **Đề thi hỏi thế nào:** Đáp án đúng: "few-shot annotated snippets distinguishing acceptable patterns from genuine issues". Đáp án sai: spec dài liệt kê mọi pattern, "be conservative", keyword filter.

**S4.2.4**
> Using few-shot examples to demonstrate correct handling of varied document structures (inline citations vs bibliographies, methodology sections vs embedded details)

- **Ý nghĩa:** Khi tài liệu nguồn có **cấu trúc đa dạng**, dùng ví dụ minh họa cách tìm cùng một thông tin ở các vị trí hoặc dạng khác nhau: citation inline `(Smith, 2020)` so với danh mục bibliography cuối bài; methodology có section riêng so với methodology nằm rải trong introduction.
- **Vì sao:** Model học cách tìm thông tin theo mẫu phổ biến (có section "Methods"). Gặp tài liệu khác mẫu, nó trả rỗng hoặc null dù thông tin có ở đó. Ví dụ đa dạng mở rộng "bản đồ tìm kiếm" của model.
- **Ví dụ (Scenario 6):** practice bank Q23: tool use đã loại bỏ lỗi syntax, nhưng 5% bản ghi có citations hoặc methodology rỗng dù tài liệu có chứa. Đáp án đúng: **few-shot minh họa extraction từ tài liệu có cấu trúc đa dạng**.
- **Đề thi hỏi thế nào:** Đáp án sai trong Q23: retry khi field rỗng (model không biết tìm ở đâu, nên retry vẫn rỗng); regex hậu xử lý; chuyển field sang optional rồi gửi review thủ công (che giấu vấn đề thay vì sửa).

**S4.2.5**
> Adding few-shot examples showing correct extraction from documents with varied formats to address empty/null extraction of required fields

- **Ý nghĩa:** Khi **field bắt buộc bị trả rỗng hoặc null** mà thông tin **thực sự có** trong tài liệu (chỉ khác format), cách sửa là few-shot minh họa extraction đúng từ các format đó.
- **Vì sao:** Đây là ca ngược với S4.3.4. Cần phân biệt hai trường hợp:
  - Thông tin **không có** trong tài liệu → field phải **nullable**, và null là đúng (TS 4.3).
  - Thông tin **có** nhưng model không nhận ra → **few-shot** (TS 4.2). Ép required hay retry đều không dạy model nhận ra format lạ.
- **Ví dụ (Scenario 6):** practice bank Q21: field "materials" lúc là "cotton blend", lúc "Cotton/Polyester mix", lúc bỏ trống dù tài liệu có ghi. Đáp án đúng: **2–3 cặp input-output hoàn chỉnh với format materials đã chuẩn hóa**.
- **Đề thi hỏi thế nào:** Đáp án sai: "make the field required" (practice bank Q21 A; sẽ ép bịa khi thật sự thiếu), temperature 0, đổi model.

#### Snippet minh họa TS 4.2 (minh họa, không có trong Exam Guide)
```text
<examples>
<example>
<code file="api/orders.py">
def get_order(order_id: str):
    row = db.execute("SELECT * FROM orders WHERE id = %s", (order_id,))
    return row.fetchone()
</code>
<finding>NONE</finding>
<reasoning>Looks like SQL built from input, but it uses a parameterized query (%s + tuple).
Not an injection. Do not flag. Contrast with string formatting below.</reasoning>
</example>

<example>
<code file="api/admin.py" line="42">
db.execute(f"DELETE FROM users WHERE name = '{request.args['name']}'")
</code>
<finding>
location: api/admin.py:42
issue: SQL injection: user-controlled `name` is interpolated into a DELETE statement
severity: critical
suggested_fix: db.execute("DELETE FROM users WHERE name = %s", (request.args["name"],))
</finding>
<reasoning>Same API as above, but f-string interpolation of request data. Flag it,
because the distinguishing factor is how the value reaches the query, not the presence of SQL.</reasoning>
</example>

<example>
<code file="billing/discount.py" line="17">
def apply_discount(total, pct):
    if pct > 0:
        return total * (1 - pct / 100)
    return total
</code>
<existing_tests>test_apply_discount_10_percent()</existing_tests>
<finding>
location: billing/discount.py:17-20
issue: Branch-level coverage gap: the `pct <= 0` path and pct > 100 (negative total) are untested
severity: medium
suggested_fix: add test_apply_discount_zero() and test_apply_discount_over_100()
</finding>
<reasoning>The function HAS a test, so a "function-level" check passes, but one branch
and one boundary are never exercised.</reasoning>
</example>
</examples>
```
Ví dụ cho extraction (Scenario 6), cũng chỉ để minh họa:
```text
<example>
<document>"Add a handful of basil and a splash of olive oil..."</document>
<extraction>{"ingredients":[
  {"name":"basil","quantity_text":"a handful","quantity_value":null,"unit":null},
  {"name":"olive oil","quantity_text":"a splash","quantity_value":null,"unit":null}]}</extraction>
<reasoning>Informal measurements are kept verbatim; never convert to grams/ml.</reasoning>
</example>
```

**Tóm tắt TS 4.2:** Khi instruction chi tiết vẫn cho output lệch, dùng **2–4 few-shot có chủ đích, kèm lý do so với phương án khác**. Few-shot làm chuẩn format (location/issue/severity/fix), dạy ranh giới của ca mơ hồ, phân biệt pattern chấp nhận được với issue thật, xử lý tài liệu đa cấu trúc, và giảm hallucination. Nhờ dạy cách phán đoán, model khái quát được sang pattern mới.

---

### TASK STATEMENT 4.3: Enforce structured output using tool use and JSON schemas

#### Knowledge

**K4.3.1**
> Tool use (tool_use) with JSON schemas as the most reliable approach for guaranteed schema-compliant structured output, eliminating JSON syntax errors

- **Ý nghĩa:** Định nghĩa một "tool" có `input_schema` là JSON schema của dữ liệu cần trích xuất. Model "gọi" tool đó, và **tham số của lời gọi chính là dữ liệu có cấu trúc**. Guide coi đây là **cách đáng tin cậy nhất** để có output đúng schema và loại bỏ lỗi cú pháp JSON.
- **Vì sao:** Viết "Respond only in valid JSON" trong prompt vẫn có thể ra JSON hỏng (thiếu dấu ngoặc, có lời dẫn "Here is the JSON:", trailing comma). Tool use đưa output vào kênh có cấu trúc, nên downstream nhận được object hợp lệ.
- **Ví dụ (Scenario 6):** tool `extract_invoice` với schema gồm vendor, line_items, total. Response chứa block `{"type":"tool_use","name":"extract_invoice","input":{...}}`, và code chỉ cần đọc `input`.
- **Đề thi hỏi thế nào:** "Pipeline thỉnh thoảng parse lỗi JSON" → **tool_use + JSON schema**. Đáp án sai: thêm "respond only in JSON" vào prompt, regex sửa JSON, retry khi parse lỗi.
- *Ngoài Exam Guide:* API hiện có thêm "structured outputs" native (`output_config.format` với json_schema, hoặc `strict: true` trên tool) để ép schema bằng constrained decoding. `labs/07_structured_output.py` dùng cách native này. Trong đề, đáp án chuẩn theo guide là **tool_use + JSON schema**. Appendix có nhắc "strict mode" trong mục JSON Schema.

**K4.3.2**
> The distinction between tool_choice: "auto" (model may return text instead of calling a tool), "any" (model must call a tool but can choose which), and forced tool selection (model must call a specific named tool)

- **Ý nghĩa:**
  | tool_choice | Hành vi | Dùng khi |
  |---|---|---|
  | `"auto"` | Model **có thể** trả text thay vì gọi tool | Agent hội thoại, tool là tùy chọn |
  | `"any"` | Model **bắt buộc** gọi **một** tool, **tự chọn** tool nào | Nhiều schema extraction, chưa biết loại tài liệu |
  | forced `{"type":"tool","name":"X"}` | Model **bắt buộc** gọi **đúng tool X** | Một bước cụ thể phải chạy (ví dụ extract_metadata trước) |
- **Vì sao:** `"auto"` là nguồn gốc của lỗi "model trả lời bằng văn xuôi thay vì gọi tool extraction", làm downstream parse hỏng. Muốn **đảm bảo**, phải dùng `"any"` hoặc forced.
- **Ví dụ (Scenario 6):** practice bank Q74: các tool extraction riêng cho invoice, contract, receipt; với `"auto"` model đôi khi trả text. Đáp án: **`tool_choice: "any"` với đủ các tool extraction**.
- **Đề thi hỏi thế nào:** Đáp án sai: giữ `"auto"` và thêm lời dặn "always use a tool" trong system prompt; sắp xếp lại thứ tự tool vì "Claude ưu tiên tool đứng trước" (sai, không có cơ chế này); thêm một call phân loại rồi force (practice bank Q74 C, thêm round trip không cần thiết khi `"any"` đã giải quyết được).
- *Ngoài Exam Guide:* trong API, giá trị thực tế là object: `{"type":"auto"}`, `{"type":"any"}`, `{"type":"tool","name":"..."}`, và còn có `{"type":"none"}`. Khi bật extended thinking, chỉ `auto` và `none` được hỗ trợ.

**K4.3.3**
> That strict JSON schemas via tool use eliminate syntax errors but do not prevent semantic errors (e.g., line items that don't sum to total, values in wrong fields)

- **Ý nghĩa:** Schema chặt **loại bỏ lỗi cú pháp** (JSON hỏng, sai kiểu, thiếu field required) nhưng **không ngăn lỗi ngữ nghĩa**: dữ liệu hợp lệ về hình thức nhưng sai về nội dung.
- **Vì sao:** Schema chỉ kiểm tra "total là number", không biết total có bằng tổng line items hay không. Nó cũng không biết "số điện thoại có bị điền vào field fax hay không". Đây là ranh giới giữa TS 4.3 và TS 4.4: nghĩ rằng schema chặt đã đủ là cái bẫy.
- **Ví dụ (Scenario 6):** practice bank Q18: 8% hóa đơn có tổng line items khác grand total. Schema hợp lệ 100% nhưng dữ liệu vẫn sai.
- **Đề thi hỏi thế nào:** "Đã dùng strict schema mà dữ liệu vẫn sai" → nhận ra đây là **lỗi ngữ nghĩa**, cần validation (`calculated_total` so với `stated_total`, TS 4.4). Đáp án sai: "schema chặt hơn nữa", thêm few-shot có tổng đúng (practice bank Q18 D, Q61 C), tự động chỉnh line items cho khớp tổng (practice bank Q18 C, che giấu lỗi).

**K4.3.4**
> Schema design considerations: required vs optional fields, enum fields with "other" + detail string patterns for extensible categories

- **Ý nghĩa:** Khi thiết kế schema cần cân nhắc: (1) field nào **required**, field nào **optional**; (2) enum cho danh mục có thể mở rộng nên có giá trị **"other"** kèm một field string **detail**.
- **Vì sao:**
  - Required cho thông tin mà tài liệu không phải lúc nào cũng có sẽ **ép model bịa** (S4.3.4).
  - Enum đóng kín gặp giá trị mới thì schema validation thất bại hoặc model nhét vào giá trị gần nhất (sai). "other" + detail giữ được thông tin mà vẫn hợp lệ.
- **Ví dụ (Scenario 6):** practice bank Q26: enum `property_type` gồm 4 giá trị, gặp "studio", "loft", "tiny house" thì 8% thất bại. Đáp án: **thêm "other" + `property_type_detail`**.
- **Đề thi hỏi thế nào:** Đáp án sai trong Q26: đổi sang free-form string (mất tính nhất quán), liên tục mở rộng enum (không bền vững), few-shot ánh xạ sang giá trị gần nhất (làm mất thông tin, sai dữ liệu).

#### Skills

**S4.3.1**
> Defining extraction tools with JSON schemas as input parameters and extracting structured data from the tool_use response

- **Ý nghĩa:** Biết **định nghĩa tool** (name, description, input_schema) và **đọc dữ liệu** từ block `tool_use` trong response (trường `input`).
- **Vì sao:** Đây là kỹ năng nền cho cả Scenario 6. Lưu ý: với tool extraction, **không cần thực thi tool**. Ta chỉ lấy `input` làm kết quả, không cần gửi `tool_result` quay lại (trừ khi muốn hội thoại tiếp).
- **Ví dụ:** xem snippet. `stop_reason` sẽ là `"tool_use"`.
- **Đề thi hỏi thế nào:** Câu hỏi kiểm tra bạn hiểu rằng "structured data nằm trong `tool_use.input`", không phải trong text block.

**S4.3.2**
> Setting tool_choice: "any" to guarantee structured output when multiple extraction schemas exist and the document type is unknown

- **Ý nghĩa:** Có **nhiều schema** (invoice, contract, receipt), **chưa biết** tài liệu thuộc loại nào → `tool_choice: "any"`. Model bắt buộc gọi một tool và tự chọn tool phù hợp.
- **Vì sao:** `"auto"` thì có thể trả text. Forced thì phải biết trước loại. `"any"` vừa đảm bảo có structured output vừa để model phân loại.
- **Ví dụ (Scenario 6):** practice bank Q74, đáp án A.
- **Đề thi hỏi thế nào:** Đáp án sai: forced một tool "generic"; thêm bước classification riêng (thêm chi phí và độ trễ); `"auto"` kèm lời dặn.

**S4.3.3**
> Forcing a specific tool with tool_choice: {"type": "tool", "name": "extract_metadata"} to ensure a particular extraction runs before enrichment steps

- **Ý nghĩa:** Khi **một bước cụ thể phải chạy trước** (ví dụ `extract_metadata` trước các bước enrichment), force đúng tool đó ở lượt gọi đó.
- **Vì sao:** Lời dặn "call extract_metadata first" chỉ là xác suất. Forced tool_choice là bảo đảm. Sau khi có metadata, các lượt **sau** mới xử lý enrichment, với tool_choice khác.
- **Ví dụ (Scenario 6):** practice bank Q19 và Q95: "agent đôi khi không gọi extract_metadata vì muốn trả lời thẳng". Đáp án: **force `{"type":"tool","name":"extract_metadata"}` và xử lý enrichment ở các lượt sau**.
- **Đề thi hỏi thế nào:** Bẫy tinh vi trong Q95 B: force extract_metadata **cho mọi call** trong pipeline. Sai, vì như vậy các bước enrichment không bao giờ gọi được tool khác. Các đáp án sai khác: `"any"` kèm lời dặn ưu tiên (không bảo đảm đúng tool), `"auto"` kèm sắp xếp lại thứ tự tool.

**S4.3.4**
> Designing schema fields as optional (nullable) when source documents may not contain the information, preventing the model from fabricating values to satisfy required fields

- **Ý nghĩa:** Field cho thông tin **có thể không tồn tại** trong tài liệu phải **nullable/optional**, để model trả `null` thay vì **bịa giá trị** cho đủ schema.
- **Vì sao:** Field required kiểu `string` buộc model phải trả một chuỗi. Không có dữ liệu, nó sẽ bịa một giá trị hợp lý (PO number giả, ngày giả). Đây là hallucination do chính schema gây ra. Nullable cho model một lối thoát hợp lệ.
- **Ví dụ (Scenario 6):** `po_number: {"type": ["string","null"]}`. Hóa đơn không có PO thì trả null. Exercise 3 bước 1 yêu cầu **kiểm chứng model trả null chứ không bịa**.
- **Đề thi hỏi thế nào:** Đáp án sai: "make all fields required with strict validation" (practice bank Q22 A), "add 'do not hallucinate' to prompt" như giải pháp duy nhất. *Sắc thái từ practice bank Q22:* nếu schema **đã nullable** mà model **vẫn** bịa (attendee_count = "500"), đáp án là **thêm instruction rõ ràng: trả null cho mọi field không được nêu trực tiếp trong nguồn**, không phải chuyển sang required, không phải đổi model, không phải dùng LLM call thứ hai để kiểm tra. Nullable là điều kiện cần. Instruction (và few-shot) giúp model dùng nó đúng cách.

**S4.3.5**
> Adding enum values like "unclear" for ambiguous cases and "other" + detail fields for extensible categorization

- **Ý nghĩa:** Hai giá trị enum đặc biệt:
  - **"unclear"**: dữ liệu nguồn **mơ hồ**, không đủ để phân loại chắc chắn.
  - **"other" + `*_detail`**: dữ liệu **rõ ràng** nhưng **không thuộc** danh mục định sẵn.
- **Vì sao:** Thiếu "unclear", model bị ép đoán một nhãn cụ thể, tạo dữ liệu sai trông có vẻ chắc chắn. Thiếu "other", gặp giá trị mới thì validation thất bại hoặc phân loại sai. Hai giá trị này còn tạo **tín hiệu cho downstream**: "unclear" có thể route sang human review (Domain 5), còn "other" + detail cho biết khi nào cần mở rộng enum.
- **Ví dụ (Scenario 6):** hóa đơn ghi "Professional services & equipment rental" thì `category: "unclear"`. Hóa đơn "Catering" thì `category: "other", category_detail: "catering"`.
- **Đề thi hỏi thế nào:** Phân biệt hai ca: **mơ hồ → "unclear"**, **mới hoặc ngoài danh mục → "other" + detail**. Đáp án sai: enum đóng, free-text, ánh xạ sang giá trị gần nhất.

**S4.3.6**
> Including format normalization rules in prompts alongside strict output schemas to handle inconsistent source formatting

- **Ý nghĩa:** Schema chặt quy định **kiểu** dữ liệu. **Quy tắc chuẩn hóa** trong prompt quy định **cách quy đổi** các format không nhất quán ở nguồn về dạng chuẩn ("$12", "12.00", "12 USD" thành `12.00`; ngày "15/3/23", "March 15, 2023" thành `2023-03-15`).
- **Vì sao:** Schema nói "price là number" nhưng không nói "$12" phải thành 12.0 hay 1200 (cents). Không có quy tắc, model chuẩn hóa mỗi lần một kiểu. Cần **cả hai**: schema (hình dạng) và quy tắc (cách chuyển đổi).
- **Ví dụ (Scenario 6):** practice bank Q25: menu nhà hàng có giá "$12" và "12.00", thông tin dietary ở dạng icon hoặc text. Đáp án: **strict output schema + format normalization rules trong prompt**.
- **Đề thi hỏi thế nào:** Đáp án sai trong Q25: chạy nhiều lần rồi lấy format phổ biến nhất, tách call riêng cho từng field, trích xuất nguyên dạng rồi chuẩn hóa bằng hậu xử lý (đẩy độ phức tạp sang code, không phải đáp án "most reliable" trong đề này).

#### Snippet minh họa TS 4.3 (minh họa, không có trong Exam Guide)
```python
import anthropic
client = anthropic.Anthropic()

extract_invoice = {
    "name": "extract_invoice",
    "description": "Extract structured data from an INVOICE document.",
    "input_schema": {
        "type": "object",
        "properties": {
            "vendor":        {"type": "string"},
            "invoice_date":  {"type": "string", "description": "ISO 8601 YYYY-MM-DD"},
            "po_number":     {"type": ["string", "null"],
                              "description": "null if no PO number appears in the document"},
            "category":      {"type": "string",
                              "enum": ["hardware", "software", "services", "other", "unclear"]},
            "category_detail": {"type": ["string", "null"],
                                "description": "Required when category is 'other'"},
            "line_items": {"type": "array", "items": {
                "type": "object",
                "properties": {"description": {"type": "string"},
                               "amount": {"type": "number"}},
                "required": ["description", "amount"]}},
            "stated_total":     {"type": "number"},
            "calculated_total": {"type": "number", "description": "Sum of line_items amounts"},
            "conflict_detected": {"type": "boolean"}
        },
        "required": ["vendor", "category", "line_items",
                     "stated_total", "calculated_total", "conflict_detected"]
    }
}
extract_contract = {...}   # each with its own schema
extract_receipt  = {...}

SYSTEM = """Normalization rules:
- Dates -> YYYY-MM-DD. Money -> number in major units ("$1,234.50" -> 1234.5).
- If a field is not explicitly stated in the document, return null. Never infer or estimate.
- category: use "unclear" if the document is ambiguous; "other" + category_detail if clearly
  outside the listed categories."""

# 1) Unknown document type -> "any": must call SOME extraction tool
resp = client.messages.create(
    model="claude-...", max_tokens=2048, system=SYSTEM,
    tools=[extract_invoice, extract_contract, extract_receipt],
    tool_choice={"type": "any"},
    messages=[{"role": "user", "content": f"<document>{doc}</document>"}],
)
block = next(b for b in resp.content if b.type == "tool_use")
doc_type, data = block.name, block.input        # structured data lives in tool_use.input

# 2) A specific step MUST run first -> forced tool (first call only)
resp = client.messages.create(
    model="claude-...", max_tokens=1024,
    tools=[extract_metadata, enrich_with_citations, lookup_author],
    tool_choice={"type": "tool", "name": "extract_metadata"},
    messages=[{"role": "user", "content": paper}],
)
# ...subsequent turns: tool_choice {"type": "auto"} or {"type": "any"} for enrichment
```
*Ngoài Exam Guide:* nên kiểm tra `stop_reason == "tool_use"` trước khi đọc `input`. Nếu `stop_reason == "max_tokens"`, tool input có thể bị cắt cụt.

**Tóm tắt TS 4.3:** **tool_use + JSON schema** cho output đúng schema và không lỗi cú pháp. Dùng `"any"` khi chưa biết loại tài liệu, **forced** khi một bước cụ thể phải chạy trước, `"auto"` thì có thể ra text. Thiết kế schema: **nullable** cho thông tin có thể vắng (chống bịa), **"other" + detail** cho danh mục mở rộng, **"unclear"** cho ca mơ hồ, **quy tắc chuẩn hóa trong prompt** đi cùng schema. Schema **không** ngăn được lỗi ngữ nghĩa.

---

### TASK STATEMENT 4.4: Implement validation, retry, and feedback loops for extraction quality

#### Knowledge

**K4.4.1**
> Retry-with-error-feedback: appending specific validation errors to the prompt on retry to guide the model toward correction

- **Ý nghĩa:** Khi validation thất bại, retry **kèm thông báo lỗi cụ thể** ("line_items sum to 1,180.00 but stated_total is 1,250.00", "invoice_date '15/03/2023' does not match YYYY-MM-DD"). Không retry "mù".
- **Vì sao:** Retry mù (gửi lại prompt y hệt) dễ ra lại kết quả y hệt. Lỗi cụ thể chỉ cho model **sai ở đâu và sai thế nào**, nên tỉ lệ sửa thành công cao (practice bank Q24 ghi nhận "resolves most failures within 2-3 attempts").
- **Ví dụ (Scenario 6):** Pydantic báo `invoice_date: value is not a valid date`. Lần retry gửi kèm chính thông báo này.
- **Đề thi hỏi thế nào:** Đáp án đúng có cụm "include the specific validation error". Đáp án sai: retry nguyên prompt, retry với temperature cao hơn, retry N lần rồi lấy kết quả đa số.

**K4.4.2**
> The limits of retry: retries are ineffective when the required information is simply absent from the source document (vs format or structural errors)

- **Ý nghĩa:** Retry **chỉ hiệu quả** khi lỗi nằm ở **format hoặc cấu trúc** của output. Retry **vô ích** khi **thông tin không có trong tài liệu nguồn**.
- **Vì sao:** Model không thể trích xuất thứ không tồn tại. Ép retry chỉ dẫn tới hai kết cục: vẫn thất bại (tốn tiền), hoặc tệ hơn là **bịa** cho qua validation. Giải pháp đúng cho thông tin vắng: field nullable trả null, gắn cờ, hoặc **cung cấp tài liệu chứa thông tin đó**.
- **Ví dụ (Scenario 6):** practice bank Q24: "model trích xuất 'et al.' cho co-authors khi danh sách đầy đủ chỉ có trong tài liệu ngoài, không có trong input". Đây là ca retry **ít hiệu quả nhất**. Các ca còn lại (ISO datetime thay vì date, nested object thay vì flat array, "1,234" thay vì integer) đều là lỗi format, retry sửa được.
- **Đề thi hỏi thế nào:** Câu hỏi dạng "for which failure would retries be LEAST effective?" → chọn ca **thông tin vắng hoặc nằm ở tài liệu ngoài**.

**K4.4.3**
> Feedback loop design: tracking which code constructs trigger findings (detected_pattern field) to enable systematic analysis of dismissal patterns

- **Ý nghĩa:** Mỗi finding nên có field **`detected_pattern`** ghi lại **cấu trúc code nào** kích hoạt nó (ví dụ `"string_concat_in_sql"`, `"missing_null_check_optional"`, `"broad_except"`). Khi dev **dismiss** finding, ta có dữ liệu để phân tích **có hệ thống** pattern nào gây false positive.
- **Vì sao:** Không có field này, dismissal chỉ là con số tổng ("30% finding bị dismiss"), không biết sửa ở đâu. Có `detected_pattern` thì group-by được: "pattern X bị dismiss 85%", nên tinh chỉnh tiêu chí (TS 4.1) hoặc few-shot (TS 4.2) cho đúng pattern X, hoặc tạm tắt nó (S4.1.2).
- **Ví dụ (Scenario 5):** sau một tháng, `detected_pattern = "unused_variable_in_test"` bị dismiss 92%, nên đưa vào danh sách SKIP.
- **Đề thi hỏi thế nào:** "Làm sao biết finding nào hay bị dismiss để cải thiện?" → **thêm `detected_pattern` vào structured finding**. Đáp án sai: khảo sát dev, đọc thủ công từng comment, chỉ log tỉ lệ dismiss tổng.

**K4.4.4**
> The difference between semantic validation errors (values don't sum, wrong field placement) and schema syntax errors (eliminated by tool use)

- **Ý nghĩa:**
  | Loại lỗi | Ví dụ | Cách xử lý |
  |---|---|---|
  | **Schema syntax error** | JSON hỏng, sai kiểu, thiếu field required | **Tool use + schema loại bỏ** |
  | **Semantic validation error** | Line items không cộng ra total, giá trị nằm sai field, ngày kết thúc trước ngày bắt đầu | **Validation logic riêng** + retry kèm lỗi + flag |
- **Vì sao:** Đây là nền tảng để chọn đúng giải pháp. Lỗi syntax là vấn đề của "kênh output". Lỗi ngữ nghĩa là vấn đề của "hiểu nội dung", cần kiểm tra bằng quy tắc nghiệp vụ.
- **Ví dụ (Scenario 6):** số điện thoại nằm trong field `fax`: đúng kiểu string, schema pass, nhưng sai ngữ nghĩa.
- **Đề thi hỏi thế nào:** Câu hỏi mô tả "đã dùng tool use, hết lỗi JSON, nhưng..." → lỗi còn lại là **ngữ nghĩa**, cần validation và retry. Đáp án sai: "chuyển sang tool use" (đã dùng rồi), "schema chặt hơn".

#### Skills

**S4.4.1**
> Implementing follow-up requests that include the original document, the failed extraction, and specific validation errors for model self-correction

- **Ý nghĩa:** Request retry phải chứa đủ **3 thành phần**: (1) **tài liệu gốc**, (2) **kết quả extraction lỗi**, (3) **lỗi validation cụ thể**.
- **Vì sao:** Thiếu (1) thì model không đối chiếu được nguồn để sửa. Thiếu (2) thì model làm lại từ đầu, có thể sinh lỗi mới ở chỗ đang đúng. Thiếu (3) thì là retry mù. Đủ cả ba thì model **tự sửa có mục tiêu**.
- **Ví dụ (Scenario 6):** xem snippet. Exercise 3 bước 2 mô tả đúng ba thành phần này.
- **Đề thi hỏi thế nào:** Đáp án đúng liệt kê đủ ba thành phần. Đáp án sai thiếu một trong ba (thường thiếu tài liệu gốc hoặc thiếu lỗi cụ thể).

**S4.4.2**
> Identifying when retries will be ineffective (e.g., information exists only in an external document not provided) versus when they will succeed (format mismatches, structural output errors)

- **Ý nghĩa:** Trước khi retry, **phân loại lỗi**: sửa được bằng retry (format mismatch, sai cấu trúc output) hay không (thông tin chỉ có ở tài liệu ngoài, không được cung cấp).
- **Vì sao:** Retry lỗi không sửa được thì tốn chi phí, tăng độ trễ, và có nguy cơ model bịa để thoát vòng lặp. Retry loop tốt cần **điều kiện thoát** theo loại lỗi, không chỉ theo số lần.
- **Ví dụ (Scenario 6):** Exercise 3 bước 2: "Track which errors are resolvable via retry (format mismatches) versus which are not (information absent from source)". Gặp ca không sửa được thì trả null và flag, route human review (Domain 5), hoặc lấy tài liệu bổ sung.
- **Đề thi hỏi thế nào:** Đáp án sai: tăng số lần retry, đổi model mạnh hơn cho lần retry, dùng few-shot để "dạy" model tìm thông tin vốn không có.

**S4.4.3**
> Adding detected_pattern fields to structured findings to enable analysis of false positive patterns when developers dismiss findings

- **Ý nghĩa:** Đây là kỹ năng triển khai của K4.4.3: thêm `detected_pattern` vào schema finding và thu dữ liệu dismiss theo pattern.
- **Vì sao:** Nó khép kín vòng **đo lường → phân tích → sửa prompt** cho TS 4.1. Không có vòng này, việc giảm false positive chỉ dựa vào cảm tính.
- **Ví dụ (Scenario 5):** finding JSON gồm `{file, line, severity, category, detected_pattern, issue, suggested_fix}`. Dashboard tính dismissal rate theo `detected_pattern`.
- **Đề thi hỏi thế nào:** Giống K4.4.3. Từ khóa là "systematic analysis of dismissal / false positive patterns".

**S4.4.4**
> Designing self-correction validation flows: extracting "calculated_total" alongside "stated_total" to flag discrepancies, adding "conflict_detected" booleans for inconsistent source data

- **Ý nghĩa:** Thiết kế schema để **model tự lộ ra mâu thuẫn**:
  - `stated_total`: tổng **ghi trên** tài liệu.
  - `calculated_total`: tổng **model tự cộng** từ line items.
  - Hai giá trị lệch nhau thì flag.
  - `conflict_detected: boolean`: model báo khi **chính tài liệu nguồn** có dữ liệu mâu thuẫn (ví dụ ngày ở header khác ngày ở footer).
- **Vì sao:** Tách "điều tài liệu nói" khỏi "điều model tính ra" biến lỗi ngữ nghĩa thành **thứ phát hiện được bằng code**. `conflict_detected` phân biệt "model trích sai" với "nguồn tự mâu thuẫn". Ca thứ hai không nên retry mà nên đưa người xem.
- **Ví dụ (Scenario 6):** practice bank Q18/Q61: 8% hóa đơn tổng không khớp. Đáp án: **thêm `calculated_total` (model cộng line items) cạnh `stated_total`, flag human review khi lệch**.
- **Đề thi hỏi thế nào:** Đáp án sai: hậu xử lý **tự chỉnh** line items cho khớp (che giấu lỗi, có thể làm sai dữ liệu đúng); few-shot với hóa đơn có tổng đúng (không có cơ chế phát hiện); dùng model validation thứ hai để "hòa giải" (phức tạp hơn, không minh bạch).

#### Snippet minh họa TS 4.4 (minh họa, không có trong Exam Guide)
```python
import json
from typing import Literal, Optional
from pydantic import BaseModel, ValidationError, model_validator

class LineItem(BaseModel):
    description: str
    amount: float

class Invoice(BaseModel):
    vendor: str
    invoice_date: str                 # YYYY-MM-DD (format checked below)
    po_number: Optional[str] = None   # nullable: may be absent from source
    category: Literal["hardware", "software", "services", "other", "unclear"]
    category_detail: Optional[str] = None
    line_items: list[LineItem]
    stated_total: float
    calculated_total: float
    conflict_detected: bool

    @model_validator(mode="after")
    def semantic_checks(self):
        s = round(sum(i.amount for i in self.line_items), 2)
        if abs(s - self.calculated_total) > 0.01:
            raise ValueError(f"calculated_total {self.calculated_total} != sum(line_items) {s}")
        if self.category == "other" and not self.category_detail:
            raise ValueError("category_detail is required when category is 'other'")
        return self

def extract(doc: str, max_attempts: int = 3) -> dict:
    prompt = f"<document>{doc}</document>\nExtract the invoice."
    for attempt in range(max_attempts):
        resp = client.messages.create(
            model="claude-...", max_tokens=2048, system=SYSTEM,
            tools=[extract_invoice],
            tool_choice={"type": "tool", "name": "extract_invoice"},
            messages=[{"role": "user", "content": prompt}],
        )
        raw = next(b for b in resp.content if b.type == "tool_use").input
        try:
            inv = Invoice.model_validate(raw)
        except ValidationError as e:
            # Follow-up = ORIGINAL DOCUMENT + FAILED EXTRACTION + SPECIFIC ERRORS
            prompt = (f"<document>{doc}</document>\n"
                      f"<previous_extraction>{json.dumps(raw)}</previous_extraction>\n"
                      f"<validation_errors>{e}</validation_errors>\n"
                      "Fix only the listed errors. If a value is not present in the "
                      "document, use null. Do not invent values.")
            continue
        # A discrepancy between the document's own total and the line items is NOT a retry case:
        # the source itself is inconsistent -> flag for human review (Domain 5)
        if abs(inv.stated_total - inv.calculated_total) > 0.01 or inv.conflict_detected:
            return {"status": "needs_review", "data": inv.model_dump()}
        return {"status": "ok", "data": inv.model_dump()}
    return {"status": "failed_after_retries", "data": raw}
```
Schema của finding cho Scenario 5 (minh họa):
```json
{
  "file": "src/payments/refund.py",
  "line": 88,
  "category": "bug",
  "severity": "high",
  "detected_pattern": "unawaited_coroutine",
  "issue": "refund_gateway.submit() is not awaited; failures are silently dropped",
  "suggested_fix": "await refund_gateway.submit(...)",
  "confidence": 0.82
}
```

**Tóm tắt TS 4.4:** Tool use loại bỏ lỗi **syntax**. Lỗi **ngữ nghĩa** cần validation riêng (`calculated_total` so với `stated_total`, `conflict_detected`). Retry phải kèm **tài liệu gốc + extraction lỗi + lỗi cụ thể**. Retry chỉ sửa được lỗi **format/cấu trúc**, **không** sửa được lỗi do thông tin vắng hoặc nằm ở tài liệu ngoài. Field `detected_pattern` biến dismissal thành dữ liệu để phân tích false positive.

---

### TASK STATEMENT 4.5: Design efficient batch processing strategies

#### Knowledge

**K4.5.1**
> The Message Batches API: 50% cost savings, up to 24-hour processing window, no guaranteed latency SLA

- **Ý nghĩa:** Ba con số cần thuộc: **rẻ hơn 50%**, **tối đa 24 giờ** để xử lý, **không có SLA về độ trễ** (có thể xong sau vài phút, cũng có thể gần 24 giờ).
- **Vì sao:** Đánh đổi giữa chi phí và độ trễ. Chữ "no guaranteed latency SLA" là lý do batch **không bao giờ** đúng cho workflow blocking, dù thực tế "thường xong nhanh".
- **Ví dụ:** báo cáo technical debt hằng đêm qua batch tiết kiệm một nửa chi phí mà vẫn kịp cho buổi sáng.
- **Đề thi hỏi thế nào:** Sample Q11. Đáp án sai B dựa vào việc batch "often faster", điều không chấp nhận được cho workflow blocking.
- *Ngoài Exam Guide:* kết quả có các trạng thái `succeeded`, `errored`, `canceled`, `expired` (xem `labs/10_batch.py`). Batch hết 24 giờ mà chưa xong thì các request còn lại bị `expired`. Appendix liệt kê "pricing calculations" là **out of scope**, nên bạn cần biết "50%" như một khái niệm, không cần tính tiền.

**K4.5.2**
> Batch processing is appropriate for non-blocking, latency-tolerant workloads (overnight reports, weekly audits, nightly test generation) and inappropriate for blocking workflows (pre-merge checks)

- **Ý nghĩa:**
  - **Phù hợp:** overnight reports, weekly audits, nightly test generation, xử lý lô tài liệu tồn đọng.
  - **Không phù hợp:** pre-merge check (dev phải chờ), cảnh báo khẩn trong 30 phút, bất cứ việc gì có người hoặc hệ thống đang chờ.
- **Vì sao:** Tiêu chí quyết định là **có ai hoặc cái gì đang bị chặn chờ kết quả không**, không phải khối lượng hay chi phí.
- **Ví dụ:** practice bank Q30: báo cáo tháng (archive) đi Batch, còn báo cáo ngoại lệ khẩn (cảnh báo trong 30 phút) đi Messages API real-time. Đáp án B: **route theo loại**.
- **Đề thi hỏi thế nào:** Đáp án sai: "tất cả qua real-time cho nhất quán" (lãng phí), "tất cả qua batch rồi xử lý urgent khi kết quả về" (vi phạm 30 phút), "batch mỗi giờ + đánh dấu urgent" (vẫn không có SLA).

**K4.5.3**
> The batch API does not support multi-turn tool calling within a single request (cannot execute tools mid-request and return results)

- **Ý nghĩa:** Trong một request batch, model **không thể** gọi tool, chờ bạn thực thi và trả `tool_result`, rồi tiếp tục. Mỗi request batch là **một lượt đơn**.
- **Vì sao:** Batch xử lý bất đồng bộ, không có "người ở giữa" để thực thi tool. Vì vậy **agentic loop** (Domain 1) không chạy trong batch được.
- **Ví dụ:** review cần agent tự `Read` file, `Grep`, chạy test giữa chừng thì không dùng batch được. Nếu đóng gói sẵn toàn bộ ngữ cảnh vào prompt (diff, file liên quan) thì một lượt đơn chạy được trong batch.
- **Đề thi hỏi thế nào:** "Workflow cần agent gọi tool nhiều lượt, chọn batch để tiết kiệm?" → **Không**.
- *Ngoài Exam Guide (suy luận):* một request batch **vẫn có thể** khai báo `tools` + `tool_choice` forced để lấy structured output một lượt, vì không cần thực thi tool. Thứ bị cấm là **vòng nhiều lượt**, không phải việc dùng tool definition.

**K4.5.4**
> custom_id fields for correlating batch request/response pairs

- **Ý nghĩa:** Mỗi request trong batch có một **`custom_id`** do bạn đặt. Kết quả trả về mang theo `custom_id` đó để **ghép** request với response.
- **Vì sao:** Kết quả batch **không đảm bảo theo thứ tự gửi**. `custom_id` là cách duy nhất đáng tin để biết kết quả nào thuộc tài liệu nào, và **request nào thất bại** để gửi lại.
- **Ví dụ:** `custom_id = "invoice-2026-11-30-000123"`. `labs/10_batch.py` minh họa việc ghép theo `custom_id` và ghi chú "order is NOT guaranteed".
- **Đề thi hỏi thế nào:** Sample Q11 option C ("avoid batch result ordering issues") là **misconception**, vì `custom_id` giải quyết việc ghép kết quả.

#### Skills

**S4.5.1**
> Matching API approach to workflow latency requirements: synchronous API for blocking pre-merge checks, batch API for overnight/weekly analysis

- **Ý nghĩa:** Chọn API **theo yêu cầu độ trễ của từng workflow**, không chọn một API cho tất cả.
- **Vì sao:** Một hệ thống thường có cả việc gấp lẫn việc không gấp. Dùng sync cho tất cả thì lãng phí 50% ở phần không gấp. Dùng batch cho tất cả thì phá vỡ workflow blocking.
- **Ví dụ (Scenario 5):** Sample Q11: pre-merge check dùng sync, technical debt report qua đêm dùng batch.
- **Đề thi hỏi thế nào:** Đáp án đúng là **tách theo use case**. Đáp án sai: batch + polling, batch + timeout fallback (phức tạp không cần thiết), sync cho tất cả.

**S4.5.2**
> Calculating batch submission frequency based on SLA constraints (e.g., 4-hour windows to guarantee 30-hour SLA with 24-hour batch processing)

- **Phát biểu trong guide (nguyên văn):** *"Calculating batch submission frequency based on SLA constraints (e.g., 4-hour windows to guarantee 30-hour SLA with 24-hour batch processing)."* Guide chỉ nêu ví dụ này, **không trình bày cách tính**.
- **Diễn giải (của tôi, ngoài Exam Guide):**
  - Tài liệu đến liên tục. Gửi batch mỗi **W** giờ, nên một tài liệu có thể phải **chờ tối đa W giờ** tới lần gửi kế tiếp.
  - Sau khi gửi, batch mất **tối đa 24 giờ**.
  - Độ trễ xấu nhất là **W + 24** và phải ≤ SLA 30 giờ, nên **W ≤ 6** về lý thuyết.
  - Với **W = 4**: xấu nhất là 4 + 24 = **28 giờ**, còn **khoảng 2 giờ dư** cho việc thu kết quả, xử lý lỗi và gửi lại những request thất bại.
  - Với **W = 6**: 6 + 24 = 30 giờ, **không còn biên an toàn**. Bất kỳ độ trễ nào khi submit hoặc thu kết quả cũng vi phạm SLA.
- **Ví dụ:** practice bank Q28: tài liệu đến liên tục trong giờ hành chính, SLA 30 giờ với độ tin cậy 99.9%. Đáp án: **batch mỗi 4 giờ**. Sai: mỗi 6 giờ (không có biên), một batch cuối ngày (tài liệu đến sáng sớm phải chờ gần cả ngày cộng 24 giờ, vượt 30), real-time cho tất cả (bỏ qua mục tiêu giảm chi phí).
- **Đề thi hỏi thế nào:** Tính W + 24 ≤ SLA **và** chọn phương án **có biên an toàn**.

**S4.5.3**
> Handling batch failures: resubmitting only failed documents (identified by custom_id) with appropriate modifications (e.g., chunking documents that exceeded context limits)

- **Ý nghĩa:** Khi một phần batch thất bại: (1) xác định request lỗi bằng **`custom_id`**; (2) **chỉ gửi lại những request đó**; (3) **sửa nguyên nhân** trước khi gửi lại (ví dụ tài liệu vượt context limit thì **chia nhỏ (chunk)** rồi gộp kết quả).
- **Vì sao:** Gửi lại toàn bộ batch là lãng phí (trả tiền lại cho 97% đã thành công). Gửi lại y nguyên mà không sửa thì sẽ thất bại y như cũ (cùng logic với K4.4.2: retry phải xử lý được nguyên nhân).
- **Ví dụ (Scenario 6):** practice bank Q20: 300/10.000 tài liệu lỗi `context_length_exceeded`. Đáp án: **chỉ gửi lại 300 tài liệu sau khi chunk, rồi gộp extraction từng phần**.
- **Đề thi hỏi thế nào:** Đáp án sai trong Q20: chạy lại cả batch với prompt caching; chạy lại cả batch với model có context lớn hơn; tăng `max_tokens` (bẫy: `max_tokens` giới hạn **output**, không giúp **input** quá dài).

**S4.5.4**
> Using prompt refinement on a sample set before batch-processing large volumes to maximize first-pass success rates and reduce iterative resubmission costs

- **Ý nghĩa:** Trước khi đẩy 10.000 tài liệu vào batch, **tinh chỉnh prompt trên một tập mẫu** (đại diện cho các loại và format) cho tới khi tỉ lệ thành công ở lần chạy đầu cao.
- **Vì sao:** Với batch, mỗi vòng sửa là một chu kỳ có thể kéo tới 24 giờ và tốn tiền cho cả khối. Phát hiện lỗi prompt **sau** khi chạy 10.000 tài liệu nghĩa là phải chạy lại hàng loạt. Thử trên mẫu (có thể bằng sync API để lặp nhanh) rẻ và nhanh hơn nhiều.
- **Ví dụ (Scenario 6):** lấy 50 tài liệu trải đều các loại (scan, bảng, văn xuôi, đa ngôn ngữ), sửa schema, normalization rules và few-shot cho tới khi đạt khoảng 98% hợp lệ, rồi mới chạy batch lớn.
- **Đề thi hỏi thế nào:** Đáp án đúng: "refine prompt on a representative sample first". Đáp án sai: chạy hết rồi sửa dần qua nhiều vòng batch, chạy toàn bộ bằng real-time để lặp nhanh.

#### Snippet minh họa TS 4.5 (minh họa, không có trong Exam Guide)
```python
import time
import anthropic
client = anthropic.Anthropic()

def params_for(doc_text):
    return {
        "model": "claude-...", "max_tokens": 2048, "system": SYSTEM,
        "tools": [extract_invoice],                       # single-turn structured output is OK
        "tool_choice": {"type": "tool", "name": "extract_invoice"},
        "messages": [{"role": "user", "content": f"<document>{doc_text}</document>"}],
    }

# 1) Submit: one request per document, keyed by custom_id
batch = client.messages.batches.create(requests=[
    {"custom_id": f"doc-{d.id}", "params": params_for(d.text)} for d in docs
])

# 2) Poll (no latency SLA: can take up to 24h)
while client.messages.batches.retrieve(batch.id).processing_status != "ended":
    time.sleep(300)

# 3) Correlate by custom_id (results are NOT in submission order)
failed = []
for r in client.messages.batches.results(batch.id):
    if r.result.type == "succeeded":
        tool_block = next(b for b in r.result.message.content if b.type == "tool_use")
        save(r.custom_id, tool_block.input)
    else:                                   # errored / canceled / expired
        failed.append(r.custom_id)

# 4) Resubmit ONLY the failures, with a fix (e.g., chunk oversized docs)
retry_requests = []
for cid in failed:
    d = docs_by_id[cid.removeprefix("doc-")]
    for i, chunk in enumerate(split_into_chunks(d.text, max_chars=200_000)):
        retry_requests.append({"custom_id": f"{cid}-chunk{i}", "params": params_for(chunk)})
if retry_requests:
    client.messages.batches.create(requests=retry_requests)   # later: merge chunk results per doc

# SLA scheduling: submit every 4h -> worst case 4h wait + 24h processing = 28h <= 30h SLA
```

**Tóm tắt TS 4.5:** Batch: **−50%, ≤ 24 giờ, không SLA, không có multi-turn tool calling, ghép kết quả bằng `custom_id`**. Việc blocking (pre-merge) dùng sync, việc qua đêm hoặc hằng tuần dùng batch. Lịch gửi theo SLA: chờ + 24 giờ ≤ SLA và có biên (guide: 4 giờ cho SLA 30 giờ). Khi lỗi, **chỉ gửi lại các `custom_id` lỗi, sau khi đã sửa** (chunk). **Tinh chỉnh prompt trên tập mẫu trước** khi chạy khối lớn.

---

### TASK STATEMENT 4.6: Design multi-instance and multi-pass review architectures

#### Knowledge

**K4.6.1**
> Self-review limitations: a model retains reasoning context from generation, making it less likely to question its own decisions in the same session

- **Ý nghĩa:** Khi model tự review code nó vừa viết **trong cùng session**, nó vẫn mang **ngữ cảnh lập luận** lúc viết, nên **ít khi nghi ngờ** quyết định của chính mình.
- **Vì sao:** Lập luận cũ ("mình chọn cách này vì...") vẫn nằm trong context và "biện hộ" cho code. Lỗi xuất phát từ một giả định sai lúc sinh code sẽ không bị phát hiện, vì giả định đó vẫn có mặt trong context lúc review. Giống như tác giả tự soát bài của mình: mắt đọc theo ý định chứ không theo chữ thật sự viết.
- **Ví dụ (Scenario 2/5):** Claude sinh hàm xử lý timezone với giả định "server luôn chạy UTC". Self-review trong cùng session vẫn chấp nhận giả định đó.
- **Đề thi hỏi thế nào:** Đáp án sai: "add instruction: 'carefully review your own code for bugs'", "ask the model to double-check before finishing".

**K4.6.2**
> Independent review instances (without prior reasoning context) are more effective at catching subtle issues than self-review instructions or extended thinking

- **Ý nghĩa:** Một **instance độc lập**, không có ngữ cảnh lập luận trước đó, bắt lỗi tinh vi **tốt hơn** cả lời dặn tự review **lẫn extended thinking**.
- **Vì sao:** Extended thinking giúp suy nghĩ sâu hơn **nhưng vẫn trong cùng context**, nên vẫn bị neo vào lập luận cũ. Instance mới chỉ thấy **code và spec**, nên đánh giá code như nó thực sự là, không theo ý định của người viết.
- **Ví dụ (Scenario 5):** bước generation dùng một session. Bước review gọi một request API **mới** (hoặc `claude -p` mới) chỉ với diff và yêu cầu, không kèm lịch sử hội thoại generation.
- **Đề thi hỏi thế nào:** Đáp án sai hấp dẫn nhất là **"enable extended thinking for self-review"**. Nghe có vẻ mạnh, nhưng guide nói rõ instance độc lập hiệu quả hơn. Liên hệ Domain 3 TS 3.6 (session context isolation trong CI).

**K4.6.3**
> Multi-pass review: splitting large reviews into per-file local analysis passes plus cross-file integration passes to avoid attention dilution and contradictory findings

- **Ý nghĩa:** Review lớn được chia thành: (1) **per-file pass** tìm lỗi cục bộ trong từng file; (2) **integration pass** riêng để phân tích **luồng dữ liệu giữa các file**.
- **Vì sao:** Đưa nhiều file vào một lần review gây **attention dilution** (sự chú ý bị pha loãng): file thì soi kỹ, file thì lướt qua, bỏ sót bug hiển nhiên, và **mâu thuẫn** (cùng pattern lúc bị flag, lúc được duyệt). Per-file pass cho độ sâu đồng đều. Integration pass bắt lỗi chỉ thấy được khi nhìn nhiều file (đổi signature ở file A nhưng caller ở file B chưa cập nhật).
- **Ví dụ (Scenario 5):** Sample Q12: PR 14 file trong module stock tracking.
- **Đề thi hỏi thế nào:** Đáp án sai: model hoặc context lớn hơn, bắt dev chia PR, majority voting 2/3 (Sample Q12 B, C, D).

#### Skills

**S4.6.1**
> Using a second independent Claude instance to review generated code without the generator's reasoning context

- **Ý nghĩa:** Kiến trúc **generator → reviewer độc lập**. Reviewer nhận **output** (code) và **tiêu chí hoặc spec**, **không** nhận chuỗi lập luận hay lịch sử hội thoại của generator.
- **Vì sao:** Đây là cách triển khai K4.6.1–K4.6.2. Truyền cả reasoning của generator sang reviewer thì lại tạo ra đúng sự thiên lệch cần tránh.
- **Ví dụ:** xem snippet. Trong CI: job "generate tests" và job "review tests" là hai lần gọi riêng.
- **Đề thi hỏi thế nào:** Đáp án đúng nhấn mạnh "**without** the generator's reasoning context". Đáp án sai: "reviewer instance được cung cấp toàn bộ reasoning của generator để hiểu ý định".

**S4.6.2**
> Splitting large multi-file reviews into focused per-file passes for local issues plus separate integration passes for cross-file data flow analysis

- **Ý nghĩa:** Triển khai K4.6.3 thành pipeline: N lần per-file (có thể chạy song song) và 1 lần integration (nhận thông tin tóm tắt về interface, data flow và findings cục bộ).
- **Vì sao:** Mỗi pass có trọng tâm hẹp nên chất lượng đồng đều. Đây cũng là một dạng **prompt chaining** (Domain 1 TS 1.6). Practice bank Q128 có cùng tinh thần: một prompt gánh quá nhiều mối quan tâm thì thêm ví dụ cho loại này làm tụt recall loại kia, nên **tách thành các prompt tập trung** (security/API và business logic), mỗi prompt có ví dụ riêng, rồi gộp kết quả.
- **Ví dụ (Scenario 5):** 14 file thành 14 per-file pass song song, cộng một integration pass xem `StockLevel` được truyền từ `inventory_service` sang `reorder_job` và `reporting` có nhất quán không.
- **Đề thi hỏi thế nào:** Sample Q12 A.

**S4.6.3**
> Running verification passes where the model self-reports confidence alongside each finding to enable calibrated review routing

- **Ý nghĩa:** Thêm một **verification pass**: với mỗi finding, model **tự báo confidence**. Confidence này dùng để **route** finding (tự động đăng, gửi người xem, hoặc loại bỏ) theo ngưỡng **đã calibrate**.
- **Vì sao:** Không phải finding nào cũng đáng tin như nhau. Route theo confidence giúp dồn công sức review của con người vào chỗ không chắc chắn. **Lưu ý quan trọng để không mâu thuẫn với TS 4.1:**
  - TS 4.1 bác bỏ việc **dùng lời dặn "only report high-confidence" trong prompt** để tăng precision.
  - TS 4.6 dùng confidence như một **trường dữ liệu có cấu trúc** cho mỗi finding, đưa vào **cơ chế routing ngoài model**, với ngưỡng được **calibrate** (Domain 5 TS 5.5: calibrate bằng labeled validation set).
  - Practice bank Q69 minh họa cách kết hợp đúng: **stage tìm kiếm** ưu tiên coverage (gắn confidence và severity cho mọi finding), và **stage riêng** áp ngưỡng.
  - Domain 5 TS 5.2 lưu ý self-reported confidence **chưa calibrate** thì không đáng tin để quyết định escalation.
- **Ví dụ (Scenario 5):** confidence ≥ 0.85 (đã calibrate) thì đăng comment tự động; 0.5–0.85 thì gửi tech lead xem; < 0.5 thì log để phân tích, không đăng.
- **Đề thi hỏi thế nào:** Đáp án đúng có "verification pass + per-finding confidence + calibrated routing". Đáp án sai: xử lý mọi finding như nhau, dùng confidence thô chưa calibrate làm ngưỡng tuyệt đối, "chỉ báo khi chắc chắn" trong prompt.

#### Snippet minh họa TS 4.6 (minh họa, không có trong Exam Guide)
```python
# --- Generator (session A) ---
gen = client.messages.create(
    model="claude-...", max_tokens=4096,
    messages=[{"role": "user", "content": f"Implement:\n{spec}"}],
)
code = get_code(gen)

# --- Independent reviewer (fresh instance: NO generator messages, NO generator reasoning) ---
review = client.messages.create(
    model="claude-...", max_tokens=4096, system=REVIEW_CRITERIA,   # TS 4.1 criteria
    tools=[report_findings], tool_choice={"type": "tool", "name": "report_findings"},
    messages=[{"role": "user",
               "content": f"<spec>{spec}</spec>\n<code>{code}</code>\nReview against the spec."}],
)

# --- Multi-pass review for a large PR ---
local = [review_file(f, criteria=REVIEW_CRITERIA) for f in pr.changed_files]   # per-file, parallel
integration = review_cross_file(
    interfaces=extract_signatures(pr.changed_files),   # exported APIs, data models
    local_findings=local,
    focus="cross-file data flow, contract changes, callers not updated",
)

# --- Verification pass: per-finding self-reported confidence -> calibrated routing ---
verified = verify_findings(local + integration)    # each finding gets {"confidence": float}
for f in verified:
    if f.confidence >= T_AUTO:        # thresholds calibrated on a labeled validation set (D5 TS 5.5)
        post_pr_comment(f)
    elif f.confidence >= T_HUMAN:
        queue_for_human(f)
    else:
        log_only(f)
```
Trong Claude Code CI (Domain 3), "instance độc lập" tương ứng với một lần chạy `claude -p` mới, không resume session generation.

**Tóm tắt TS 4.6:** Self-review trong cùng session (kể cả có extended thinking) bị neo vào lập luận cũ, nên dùng **instance thứ hai độc lập** không kèm reasoning của generator. PR lớn chia thành **per-file pass + integration pass** để tránh attention dilution và mâu thuẫn. Thêm **verification pass có confidence cho từng finding** để route theo ngưỡng đã calibrate.

---

## PHẦN 3. SAMPLE QUESTIONS CHÍNH THỨC CỦA DOMAIN 4

### Sample Question 11 (Scenario: Claude Code for Continuous Integration), TS 4.5

**Đề (nguyên văn):**
> Your team wants to reduce API costs for automated analysis. Currently, real-time Claude calls power two workflows: (1) a blocking pre-merge check that must complete before developers can merge, and (2) a technical debt report generated overnight for review the next morning. Your manager proposes switching both to the Message Batches API for its 50% cost savings. How should you evaluate this proposal?

*Dịch:* Team muốn giảm chi phí API cho phân tích tự động. Hiện các lần gọi Claude real-time phục vụ hai workflow: (1) pre-merge check **blocking**, phải xong trước khi dev được merge; (2) báo cáo technical debt sinh **qua đêm** để xem vào sáng hôm sau. Manager đề xuất chuyển **cả hai** sang Message Batches API để tiết kiệm 50%. Bạn đánh giá đề xuất này thế nào?

- **A. Use batch processing for the technical debt reports only; keep real-time calls for pre-merge checks.** (Chỉ dùng batch cho báo cáo technical debt; giữ real-time cho pre-merge check.) **ĐÚNG**
- B. Switch both workflows to batch processing with status polling to check for completion. (Chuyển cả hai sang batch, polling trạng thái để biết khi nào xong.)
- C. Keep real-time calls for both workflows to avoid batch result ordering issues. (Giữ real-time cho cả hai để tránh vấn đề thứ tự kết quả batch.)
- D. Switch both to batch processing with a timeout fallback to real-time if batches take too long. (Chuyển cả hai sang batch, có timeout fallback về real-time nếu batch quá lâu.)

**Giải thích từng phương án (theo guide):**
- **A (đúng):** Message Batches API tiết kiệm 50% nhưng thời gian xử lý **tới 24 giờ** và **không có latency SLA**. Do đó nó **không phù hợp** cho pre-merge check blocking (dev đang chờ) nhưng **lý tưởng** cho job qua đêm như báo cáo technical debt.
- **B (sai):** Polling chỉ giúp **biết** khi nào xong, không làm batch **nhanh hơn**. Dựa vào việc batch "thường xong sớm" (often faster) là **không chấp nhận được** cho workflow blocking.
- **C (sai):** Đây là một **misconception**: kết quả batch **ghép được với request bằng `custom_id`**, nên "ordering issues" không phải lý do để từ bỏ batch. Phương án này còn bỏ lỡ 50% tiết kiệm cho báo cáo qua đêm.
- **D (sai):** Thêm **độ phức tạp không cần thiết** khi giải pháp đơn giản hơn là **ghép mỗi API với use case phù hợp**. *(Bổ sung của tôi, ngoài Exam Guide: dev vẫn phải chờ hết thời gian timeout rồi mới chạy real-time, nên vừa chậm vừa phức tạp.)*

**Nguyên tắc được kiểm tra:** chọn API theo **yêu cầu độ trễ** của từng workflow (S4.5.1, K4.5.1, K4.5.2, K4.5.4).

---

### Sample Question 12 (Scenario: Claude Code for Continuous Integration), TS 4.6 (liên quan TS 1.6)

**Đề (nguyên văn):**
> A pull request modifies 14 files across the stock tracking module. Your single-pass review analyzing all files together produces inconsistent results: detailed feedback for some files but superficial comments for others, obvious bugs missed, and contradictory feedback—flagging a pattern as problematic in one file while approving identical code elsewhere in the same PR. How should you restructure the review?

*Dịch:* Một PR sửa 14 file trong module stock tracking. Review một lượt (single-pass) phân tích tất cả file cùng lúc cho kết quả không nhất quán: file thì feedback chi tiết, file thì hời hợt, bỏ sót bug hiển nhiên, và feedback **mâu thuẫn** (một pattern bị flag ở file này, code y hệt lại được duyệt ở file khác trong cùng PR). Bạn tái cấu trúc review thế nào?

- **A. Split into focused passes: analyze each file individually for local issues, then run a separate integration-focused pass examining cross-file data flow.** (Chia thành các pass tập trung: phân tích từng file riêng cho lỗi cục bộ, sau đó chạy một pass riêng tập trung vào tích hợp, kiểm tra luồng dữ liệu giữa các file.) **ĐÚNG**
- B. Require developers to split large PRs into smaller submissions of 3-4 files before the automated review runs. (Bắt dev chia PR lớn thành các PR 3–4 file trước khi review tự động chạy.)
- C. Switch to a higher-tier model with a larger context window to give all 14 files adequate attention in one pass. (Chuyển sang model cao cấp hơn với context window lớn hơn để đủ chú ý cho cả 14 file trong một lượt.)
- D. Run three independent review passes on the full PR and only flag issues that appear in at least two of the three runs. (Chạy ba pass review độc lập trên toàn PR và chỉ flag issue xuất hiện ở ít nhất 2/3 lần.)

**Giải thích từng phương án (theo guide):**
- **A (đúng):** Chia thành các pass tập trung **đánh thẳng vào nguyên nhân gốc là attention dilution** khi xử lý nhiều file cùng lúc. Phân tích từng file cho **độ sâu nhất quán**. Pass integration riêng **bắt các vấn đề xuyên file**.
- **B (sai):** **Đẩy gánh nặng sang dev** mà không cải thiện hệ thống.
- **C (sai):** **Hiểu sai** vấn đề: context window lớn hơn **không giải quyết chất lượng chú ý**. Vấn đề không phải "không vừa", mà là "chú ý không đều".
- **D (sai):** **Triệt tiêu bug thật**, vì yêu cầu đồng thuận cho những issue có thể chỉ được bắt **thỉnh thoảng**. Bug thật mà chỉ 1/3 lần thấy sẽ bị lọc mất.

**Nguyên tắc được kiểm tra:** multi-pass review (K4.6.3, S4.6.2), chữa nguyên nhân gốc thay vì nâng cấp tài nguyên hay đẩy việc sang người dùng.

---

## PHẦN 4. PREPARATION EXERCISES LIÊN QUAN DOMAIN 4

### 4.1 Exercise 3: Build a Structured Data Extraction Pipeline (Domains 4, 5)
**Objective (nguyên văn):** *Practice designing JSON schemas, using tool_use for structured output, implementing validation-retry loops, and designing batch processing strategies.*

| Bước | Nội dung (theo guide) | Dạy điều gì | Cần kiểm chứng gì | TS |
|---|---|---|---|---|
| 1 | Define an extraction tool with a JSON schema containing **required and optional fields**, an **enum with an "other" + detail string pattern**, and **nullable fields** for information that may not exist in source documents. Process documents where some fields are absent. | Thiết kế schema: required/optional, enum mở rộng được, nullable chống bịa | Với tài liệu **thiếu** thông tin, model trả **null chứ không bịa giá trị**. Giá trị lạ đi vào "other" + detail. | 4.3 (K4.3.1, K4.3.4, S4.3.1, S4.3.4, S4.3.5) |
| 2 | Implement a **validation-retry loop**: when Pydantic or JSON schema validation fails, send a follow-up including **the document, the failed extraction, and the specific validation error**. Track which errors are resolvable via retry (format mismatches) versus not (information absent from source). | Retry kèm lỗi, ba thành phần của follow-up, giới hạn của retry | Lỗi format (ngày, số, cấu trúc) được sửa sau 1–2 lần. Lỗi do **thông tin vắng** không được sửa, nên có điều kiện thoát và flag. | 4.4 (K4.4.1, K4.4.2, S4.4.1, S4.4.2) |
| 3 | Add **few-shot examples** demonstrating extraction from documents with varied formats (inline citations vs bibliographies, narrative descriptions vs structured tables). | Few-shot cho đa cấu trúc, giảm null hoặc rỗng sai | Tỉ lệ field rỗng sai giảm trên các tài liệu "khác mẫu", **cải thiện xử lý đa dạng cấu trúc** | 4.2 (K4.2.4, S4.2.4, S4.2.5) |
| 4 | Design a batch strategy: submit **100 documents** via the **Message Batches API**, handle failures by **custom_id**, **resubmit failed documents with modifications** (e.g., chunking oversized documents), and **calculate total processing time relative to SLA constraints**. | Batch, custom_id, gửi lại có sửa, tính SLA | Ghép đúng kết quả theo custom_id (không dựa vào thứ tự). Chỉ gửi lại phần lỗi. Tài liệu quá dài được chunk rồi gộp. Tổng thời gian (chờ + ≤ 24 giờ + gửi lại) ≤ SLA. | 4.5 (K4.5.1, K4.5.4, S4.5.2, S4.5.3) |
| 5 | Implement **human review routing**: model outputs **field-level confidence scores**, route low-confidence extractions to human review, and **analyze accuracy by document type and field** to verify consistent performance. | Routing theo confidence (chủ yếu Domain 5) | Độ chính xác đồng đều **theo từng loại tài liệu và từng field**, không chỉ ở mức tổng | 5.5 (liên hệ S4.6.3) |

### 4.2 Bước của các exercise khác có liên quan (gián tiếp)
| Exercise | Bước | Liên hệ Domain 4 | Cần kiểm chứng gì |
|---|---|---|---|
| Ex 1 (Multi-Tool Agent, D1/2/5) | Bước 1: 3–4 MCP tools, có ít nhất 2 tool tương tự cần description cẩn thận | K4.2.2 (few-shot cho chọn tool mơ hồ). *Bước đầu tiên vẫn là sửa description* (Domain 2). | Agent chọn đúng tool với request mơ hồ |
| Ex 1 | Bước 3: structured error (errorCategory, isRetryable) | Cùng tư duy với K4.4.2: phân biệt lỗi **retry được** và **không retry được** | Lỗi transient được retry; lỗi business được giải thích, không retry |
| Ex 4 (Multi-Agent Research, D1/2/5) | Bước 3: structured output cho subagent tách content khỏi metadata (claim, evidence excerpt, source URL/document name, publication date) | Thiết kế schema có cấu trúc (TS 4.3) | Bước synthesis giữ được attribution |
| Ex 4 | Bước 5: dữ liệu nguồn mâu thuẫn, giữ cả hai giá trị kèm nguồn | Cùng tinh thần với `conflict_detected` (S4.4.4): **lộ ra** mâu thuẫn thay vì tự chọn một giá trị | Báo cáo phân biệt well-established với contested |

### 4.3 "How to Prepare" (phần liên quan)
- *Build a structured data extraction pipeline:* tool_use với JSON schemas, validation-retry loops, optional/nullable fields, Message Batches API.
- *Practice prompt engineering:* few-shot cho ca mơ hồ, explicit review criteria để giảm false positive, kiến trúc multi-pass review cho code review lớn.

---

## PHẦN 5. APPENDIX: CÁC MỤC THUỘC DOMAIN 4

### 5.1 Technologies and Concepts that might appear (phần liên quan Domain 4)
| Mục trong Appendix | Nội dung guide liệt kê | Gắn với |
|---|---|---|
| **Claude API** | tool_use with JSON schemas, tool_choice ("auto", "any", forced), stop_reason ("tool_use", "end_turn"), max_tokens, system prompts | TS 4.3 (stop_reason và agentic loop thuộc D1) |
| **Message Batches API** | 50% savings, up to 24h window, custom_id, polling, no multi-turn tool calling | TS 4.5 |
| **JSON Schema** | required vs optional, enums, nullable, "other" + detail, strict mode | TS 4.3 |
| **Pydantic** | schema validation, semantic validation errors, validation-retry loops | TS 4.4 |
| **Few-shot prompting** | ambiguous scenarios, format demonstration, generalization | TS 4.2 |
| **Prompt chaining** | sequential focused passes | TS 4.6 (và D1 TS 1.6) |
| **Confidence scoring** | field-level confidence, calibration with labeled validation sets, stratified sampling | S4.6.3 cùng D5 TS 5.5 |
| **Claude Code CLI** | `-p` / `--print`, `--output-format json`, `--json-schema` | D3 TS 3.6, nhưng là structured output trong CI (gắn với S4.2.2, K4.4.3) |
| **Session management** | session context isolation | K4.6.2 (reviewer độc lập) và D3 |

### 5.2 In-scope topics thuộc Domain 4
| Topic | Domain |
|---|---|
| Structured output via tool_use (schema, tool_choice, nullable fields) | 4 |
| Few-shot prompting | 4 |
| Batch processing (Message Batches API) | 4 |

### 5.3 Out-of-scope topics cần nhớ để loại đáp án
Theo Appendix, các mục sau **không** xuất hiện trong đề. Nếu một phương án dựa vào chúng, thường đó là phương án sai:
- **Fine-tuning / training custom models**: ví dụ practice bank Q126 A "fine-tune on corrected extractions" là sai.
- **Pricing calculations**: chỉ cần biết batch rẻ hơn 50%, không cần tính tiền.
- **Prompt caching implementation details**: chỉ cần biết nó tồn tại (practice bank Q20 A dùng prompt caching như mồi nhử).
- **Token counting / tokenization**, **streaming API / SSE**, **vision/image analysis**, **embeddings/vector DB**, **rate limiting/quotas**.

---

## PHẦN 6. DECISION RULES VÀ EXAM TRAPS

### 6.1 Bảng quyết định đầy đủ
| Khi câu hỏi nói về... | Chọn | Phương án sai thường gặp | TS |
|---|---|---|---|
| Review báo quá nhiều false positive | **Explicit categorical criteria** (REPORT bugs/security; SKIP minor style/local patterns) | "Be conservative", "only high-confidence", ngưỡng confidence trong prompt | 4.1 |
| Comment-accuracy check quá nhiễu | **Chỉ flag khi hành vi được mô tả mâu thuẫn hành vi thực tế** | "Check that comments are accurate" | 4.1 |
| Một category có false positive cao làm mất niềm tin | **Tạm tắt category đó** trong lúc sửa prompt | Giữ nguyên; gỡ toàn bộ tool; tắt vĩnh viễn | 4.1 |
| Severity không nhất quán | **Severity criteria + ví dụ code cụ thể cho từng mức** | "Hãy nhất quán", lấy trung bình nhiều lần chạy | 4.1 |
| Format lệch dù đã có instruction chi tiết | **Few-shot** (location, issue, severity, fix) | Instruction dài hơn, temperature 0, đổi model | 4.2 |
| Ca mơ hồ (chọn tool, branch coverage) | **2–4 few-shot có chủ đích, kèm lý do so với phương án khác** | Rất nhiều ví dụ khớp ca cụ thể; chỉ instruction; pipeline nhiều bước phức tạp | 4.2 |
| Cần khái quát sang pattern mới | **Few-shot có chú thích, phân biệt pattern chấp nhận được và issue thật** | Spec dài liệt kê mọi pattern; keyword filter | 4.2 |
| Informal measurements hoặc dữ liệu không chuẩn bị bịa | **Few-shot minh họa cách xử lý (giữ nguyên văn)** | Fine-tune (out of scope); regex tự điền | 4.2 |
| Field rỗng hoặc null **dù thông tin CÓ trong tài liệu** (khác format) | **Few-shot cho tài liệu đa cấu trúc** | Retry khi rỗng; làm field optional; regex; ép required | 4.2 |
| Cần JSON đúng schema được bảo đảm | **tool_use + JSON schema** | "Respond only in JSON"; regex sửa JSON | 4.3 |
| Nhiều schema, chưa biết loại tài liệu | **`tool_choice: "any"`** | `"auto"` + lời dặn; thêm call phân loại | 4.3 |
| Một bước cụ thể phải chạy trước | **Forced `{"type":"tool","name":"extract_metadata"}`** ở lượt đó, enrichment ở các lượt sau | `"any"` + lời dặn; sắp xếp lại tool; force cho **mọi** call | 4.3 |
| Model trả text thay vì gọi tool | Bỏ `"auto"`, dùng **`"any"` hoặc forced** | Lời dặn trong system prompt | 4.3 |
| Model bịa giá trị cho thông tin **KHÔNG có** trong nguồn | **Field nullable/optional** (+ instruction rõ "return null if not stated") | Field required; "don't hallucinate" làm biện pháp duy nhất; đổi model | 4.3 |
| Danh mục có giá trị mới liên tục | **Enum + "other" + `*_detail`** | Free-form string; mở rộng enum mãi; ánh xạ sang giá trị gần nhất | 4.3 |
| Dữ liệu mơ hồ, không phân loại chắc được | **Enum value "unclear"** | Ép chọn một nhãn | 4.3 |
| Format nguồn không nhất quán (giá, ngày, đơn vị) | **Quy tắc chuẩn hóa trong prompt + strict schema** | Chỉ schema; nhiều lần chạy lấy đa số; tách call theo field | 4.3 |
| Line items không cộng ra total; giá trị nằm sai field | **Lỗi ngữ nghĩa**: tool use KHÔNG chặn được. Dùng **`calculated_total` cạnh `stated_total`**, flag khi lệch; retry kèm lỗi | Schema chặt hơn; few-shot có tổng đúng; tự chỉnh số | 4.3, 4.4 |
| Nguồn tự mâu thuẫn | **`conflict_detected: true`** và route human review | Model tự chọn một giá trị | 4.4 |
| Chiến lược retry | **Follow-up gồm tài liệu gốc + extraction lỗi + lỗi validation cụ thể** | Retry mù; retry tăng temperature | 4.4 |
| Thông tin không có trong nguồn hoặc chỉ ở tài liệu ngoài | **Retry vô ích**: trả null, flag, hoặc cung cấp tài liệu | Tăng số lần retry; đổi model cho lần retry | 4.4 |
| Lỗi format (ISO datetime, "1,234", nested thay vì flat) | **Retry kèm lỗi sẽ sửa được** | Xem là không sửa được | 4.4 |
| Phân tích vì sao dev dismiss finding | **Field `detected_pattern`** trên mỗi finding | Finding chỉ có free text; khảo sát thủ công | 4.4 |
| Việc qua đêm, hằng tuần, hằng đêm, chịu được độ trễ | **Message Batches API** (−50%) | Sync API | 4.5 |
| Pre-merge check blocking, cảnh báo khẩn | **Synchronous API** | Batch + polling; batch + timeout fallback; batch mỗi giờ | 4.5 |
| Hệ thống có cả việc gấp lẫn không gấp | **Route theo loại**: gấp dùng sync, không gấp dùng batch | Một API cho tất cả | 4.5 |
| Agent cần gọi tool giữa chừng (nhiều lượt) | **Không dùng batch** (không có multi-turn tool calling) | Batch | 4.5 |
| Ghép kết quả batch | **custom_id** | "Kết quả không theo thứ tự nên tránh batch" | 4.5 |
| Lịch gửi batch theo SLA | **Chờ tối đa + 24 giờ ≤ SLA, có biên** (guide: 4 giờ cho SLA 30 giờ) | Đúng sát ngưỡng (6 giờ); một batch/ngày | 4.5 |
| Một phần batch lỗi | **Chỉ gửi lại các custom_id lỗi, sau khi sửa** (chunk tài liệu quá dài) | Gửi lại toàn bộ; tăng max_tokens; model context lớn hơn cho cả batch | 4.5 |
| Chạy batch khối lượng lớn lần đầu | **Tinh chỉnh prompt trên tập mẫu trước** | Chạy hết rồi lặp nhiều vòng | 4.5 |
| Review code model vừa sinh | **Instance thứ hai độc lập**, không kèm reasoning của generator | Lời dặn tự review; extended thinking trong cùng session | 4.6 |
| Review PR nhiều file không nhất quán, mâu thuẫn | **Per-file pass + integration pass** | Model hoặc context lớn hơn; bắt dev chia PR; majority voting | 4.6 |
| Một prompt gánh nhiều mối quan tâm, recall đánh đổi lẫn nhau | **Tách thành các prompt tập trung**, mỗi prompt có ví dụ riêng, rồi gộp | Checklist dài hơn; full repo context; model mạnh hơn | 4.6 (practice bank Q128) |
| Recall thấp do "only report high-confidence" | **Stage tìm kiếm (coverage + confidence/severity) + stage lọc ngưỡng riêng** | Giữ lời dặn high-confidence; bỏ lọc rồi lọc bằng keyword | 4.1, 4.6 (practice bank Q69) |
| Dồn công sức review của con người | **Verification pass + confidence cho từng finding + routing đã calibrate** | Xử lý mọi finding như nhau; confidence thô chưa calibrate | 4.6 cùng D5 |

### 6.2 Meta rules chọn đáp án
Tổng hợp từ phần giải thích của Sample Q11/Q12 và practice bank. Đây là quy tắc kinh nghiệm, không phải nội dung nguyên văn của guide.
1. **Chữa nguyên nhân gốc**, không chữa triệu chứng (Q12: attention dilution thì chia pass).
2. **Giải pháp đơn giản nhất mà vẫn đáp ứng yêu cầu** thắng giải pháp nhiều lớp (Q11 D bị loại vì "unnecessary complexity").
3. **Không đẩy gánh nặng sang người dùng hoặc dev** (Q12 B).
4. **Model lớn hơn, context lớn hơn, tier cao hơn** hầu như không bao giờ là đáp án cho vấn đề prompt, cấu trúc hoặc chú ý (Q12 C; practice bank Q21 B, Q128 C, Q22 D).
5. **Voting hoặc đồng thuận** làm mất các phát hiện thật chỉ xuất hiện thỉnh thoảng (Q12 D).
6. **Bảo đảm thì dùng cơ chế cấu trúc** (schema, tool_choice, nullable, routing bằng code). **Phán đoán thì dùng tiêu chí cụ thể và few-shot.** Không dùng tính từ mơ hồ ("be careful", "be conservative").
7. **Hậu xử lý kiểu hack** (regex, keyword filter, tự chỉnh số cho khớp) thường sai, vì nó che giấu lỗi thay vì sửa hoặc làm lỗi lộ ra (practice bank Q18 C, Q23 C, Q158 C, Q126 D).
8. **Hỏi "thông tin có trong nguồn không?"** trước khi chọn giữa few-shot/retry (có) và nullable/flag (không).
9. **Độ trễ quyết định API**, chi phí chỉ là yếu tố thứ hai.
10. Phương án dựa vào **chủ đề out-of-scope** (fine-tuning...) gần như chắc chắn sai.
11. Các đáp án đúng trong guide thường **cụ thể và có tên kỹ thuật**: `custom_id`, `detected_pattern`, `calculated_total`, `"any"`, `{"type":"tool",...}`, "other" + detail.

---

## PHẦN 7. LIÊN KẾT VỚI CÁC DOMAIN KHÁC
| Chủ đề Domain 4 | Liên kết | Ghi chú |
|---|---|---|
| tool_choice (auto/any/forced) | **Domain 2 TS 2.3** | Cùng khái niệm, góc nhìn phân phối tool cho agent. Hỏi sâu về tool description hoặc chọn tool thì xem agent **ccar-f-domain-2**. |
| Chọn tool mơ hồ | **Domain 2 TS 2.1** | Bước đầu tiên là sửa tool description (Sample Q2). Few-shot là bổ sung. |
| Multi-pass review / prompt chaining | **Domain 1 TS 1.6** | Chia task thành các pass tuần tự, tập trung (agent **ccar-f-domain-1**). |
| Batch không có multi-turn tool calling | **Domain 1** (agentic loop, stop_reason) | Agentic loop cần vòng gọi tool nhiều lượt, nên không chạy trong batch. |
| Reviewer độc lập | **Domain 3 TS 3.6** | Session context isolation trong CI, `-p`, `--output-format json`, `--json-schema` (agent **ccar-f-domain-3**). |
| Few-shot / I/O examples trong Claude Code | **Domain 3 TS 3.5** | Iterative refinement bằng ví dụ input/output. |
| Confidence và human review routing | **Domain 5 TS 5.5** | Calibrate ngưỡng bằng labeled validation set, stratified sampling, phân tích theo loại tài liệu và field (practice bank Q27). |
| Self-reported confidence cho escalation | **Domain 5 TS 5.2** | Confidence tự báo **chưa calibrate** không đáng tin để escalate. Escalation dùng explicit criteria + few-shot (Sample Q3). |
| `conflict_detected`, giữ cả hai giá trị | **Domain 5** (information provenance) | Lộ ra mâu thuẫn thay vì tự giải quyết ngầm. |
| Structured output của subagent | **Domain 1/5** (Exercise 4) | claim, evidence, source, date. |

---

## PHẦN 8. CHECKLIST TỰ HỌC VÀ LUYỆN TẬP

### 8.1 Checklist theo task statement
**TS 4.1**
- [ ] Viết lại được "check comments are accurate" thành tiêu chí mâu thuẫn hành vi.
- [ ] Giải thích được vì sao "be conservative" hay "only high-confidence" không tăng precision và còn có thể giảm recall.
- [ ] Viết được prompt review có hai danh sách REPORT và SKIP.
- [ ] Biết đáp án "tạm tắt category nhiễu **trong lúc** sửa prompt".
- [ ] Viết được định nghĩa severity 4 mức, mỗi mức có một ví dụ code.

**TS 4.2**
- [ ] Nhận ra tín hiệu "instruction chi tiết vẫn lệch" thì few-shot.
- [ ] Nhớ con số **2–4** ví dụ, có **lý do so với phương án hợp lý khác**.
- [ ] Viết được ví dụ finding đủ location, issue, severity, suggested fix.
- [ ] Viết được cặp ví dụ "pattern chấp nhận được và issue thật".
- [ ] Phân biệt được: thông tin **có** nhưng khác format thì few-shot; thông tin **không có** thì nullable.
- [ ] Nhớ các ví dụ của guide: branch-level coverage, informal measurements, inline citation và bibliography, methodology section và embedded details.

**TS 4.3**
- [ ] Định nghĩa được tool extraction và đọc `tool_use.input`.
- [ ] Bảng `"auto"` / `"any"` / forced: hành vi và khi nào dùng.
- [ ] Biết bẫy "force cho mọi call" và "sắp xếp lại tool".
- [ ] Thiết kế được field nullable, enum "other" + detail, enum "unclear".
- [ ] Nhớ: schema chặt **không** ngăn lỗi ngữ nghĩa.
- [ ] Viết được quy tắc chuẩn hóa (ngày, tiền, đơn vị) đi kèm schema.

**TS 4.4**
- [ ] Follow-up retry gồm đủ **3 thành phần**.
- [ ] Phân loại lỗi: format hoặc cấu trúc (retry được) và thông tin vắng hoặc tài liệu ngoài (không retry được).
- [ ] Giải thích được `detected_pattern` dùng để làm gì.
- [ ] Thiết kế được `stated_total`, `calculated_total`, `conflict_detected`.
- [ ] Phân biệt được semantic error và syntax error.

**TS 4.5**
- [ ] Thuộc: −50%, ≤ 24 giờ, không SLA, không multi-turn tool calling, custom_id.
- [ ] Phân loại được workflow blocking và không blocking.
- [ ] Tính được lịch gửi theo SLA: chờ + 24 ≤ SLA, có biên (4 giờ cho 30 giờ). Tách được phát biểu của guide khỏi phần diễn giải.
- [ ] Gửi lại chỉ phần lỗi theo custom_id, **sau khi sửa** (chunk). Biết bẫy `max_tokens`.
- [ ] Biết bước "tinh chỉnh prompt trên tập mẫu trước".

**TS 4.6**
- [ ] Giải thích được vì sao self-review trong cùng session (kể cả extended thinking) kém hơn.
- [ ] Thiết kế được generator và reviewer độc lập (reviewer không nhận reasoning).
- [ ] Vẽ được pipeline per-file + integration pass. Thuộc lý do loại B, C, D của Sample Q12.
- [ ] Giải thích được sự khác biệt giữa "confidence trong prompt" (TS 4.1, kém) và "confidence cho từng finding + routing đã calibrate" (TS 4.6, đúng).

### 8.2 Luyện tập với practice bank (`labs/claude_study/ccar-f/CCAR-F_Questions_and_Answers.txt`, đáp án trong `[...]`)
| TS | Câu nên làm |
|---|---|
| 4.1 | Q69 (high-confidence làm giảm recall), Q158 (false positive theo pattern) |
| 4.2 | Q21 (materials không nhất quán), Q23 (đa cấu trúc), Q29 (skills array), Q94 (branch coverage), Q126 (informal measurements), Q158 |
| 4.3 | Q19 và Q95 (forced extract_metadata), Q22 (nullable mà vẫn bịa), Q25 (normalization), Q26 ("other" + detail), Q74 (`"any"`) |
| 4.4 | Q18 và Q61 (calculated_total), Q24 (giới hạn retry) |
| 4.5 | Q20 (gửi lại 300 tài liệu lỗi), Q28 (SLA 4 giờ), Q30 (route urgent và standard) |
| 4.6 | Q69, Q128 (tách prompt tập trung) |
| D5 liên quan | Q27 (phân tích accuracy theo segment trước khi tự động hóa) |

Cách tự kiểm tra: tìm keyword bằng Grep (`few-shot`, `tool_choice`, `custom_id`, `nullable`, `calculated_total`, `false positive`), tự trả lời trước khi xem đáp án, rồi đối chiếu với bảng ở Phần 6.

### 8.3 Labs trong repo
- **`/run/media/duytt26/New Volume/Stuff/CCDF-A/labs/07_structured_output.py`**: schema có enum, nullable (`phone: ["string","null"]`), `additionalProperties: false`, và Pydantic với `messages.parse()`.
  - *Lưu ý:* lab này dùng **native structured outputs** (`output_config.format` json_schema), **không phải tool_use**. Trong đề, đáp án chuẩn theo guide là **tool_use + JSON schema + tool_choice**.
  - Bài tập thêm (gợi ý của tôi):
    1. Viết lại PART A bằng `tools=[...]` + `tool_choice={"type":"tool","name":...}`.
    2. Bỏ `"null"` khỏi `phone` để xem model có bịa số không (bài tập có sẵn trong lab).
    3. Thêm `"other"` + `category_detail` và `"unclear"`.
    4. Thêm field `calculated_total` và vòng retry kèm lỗi Pydantic.
- **`/run/media/duytt26/New Volume/Stuff/CCDF-A/labs/10_batch.py`**: tạo batch với `custom_id`, polling `processing_status`, ghép kết quả theo `custom_id`, xử lý `errored/canceled/expired`, kèm ghi chú "order is NOT guaranteed".
  - Bài tập thêm (gợi ý của tôi):
    1. Gom các `custom_id` lỗi và tạo batch mới **chỉ** cho chúng.
    2. Giả lập một tài liệu quá dài và chia nhỏ (chunk) nó.
    3. Viết hàm tính độ trễ xấu nhất = chu kỳ gửi + 24 giờ và so với SLA.

### 8.4 Ba câu tự hỏi nhanh trước khi chọn đáp án Domain 4
1. **Vấn đề là hình dạng (syntax/format) hay nội dung (semantic/judgment)?** Hình dạng thì schema, tool_choice, few-shot format. Nội dung thì criteria, few-shot judgment, validation.
2. **Thông tin có trong nguồn không?** Có thì few-shot hoặc retry kèm lỗi. Không thì nullable, null và flag; không retry.
3. **Có ai đang chờ kết quả không?** Có thì sync API. Không thì batch.
