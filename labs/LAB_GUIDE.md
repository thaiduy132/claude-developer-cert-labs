# 🧪 Thực hành Domain 2 từng bước (13 bài lab)

> **Mục tiêu:** tự tay chạy và **quan sát** từng cơ chế, thay vì chỉ học thuộc.
> Mỗi bước gồm: 🎯 mục tiêu → ▶️ cách chạy → 👀 cần quan sát gì → ❓ câu hỏi tự kiểm tra → 🔗 câu liên quan trong [Domain2_Practice.md](../Domain2_Practice.md).

---

## Bước 0 – Chuẩn bị môi trường

### 0.1 Lấy API key
1. Vào **https://platform.claude.com** (Claude Console), đăng nhập.
2. Nạp credit tối thiểu (bộ lab tốn khoảng **$0.5–1** với Opus, ít hơn rất nhiều nếu dùng Haiku).
3. Vào **API Keys** → **Create Key**, rồi copy key (`sk-ant-...`).

### 0.2 Cài đặt (chạy trong terminal)
```bash
cd "/run/media/duytt26/New Volume/Stuff/CCDF-A/labs"
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

export ANTHROPIC_API_KEY="sk-ant-...."    # dán key của bạn (KHÔNG commit key vào git)
```
> 💡 Mỗi lần mở terminal mới phải chạy lại `source .venv/bin/activate` và `export ANTHROPIC_API_KEY=...`.

### 0.3 Chọn model
Mặc định các bài dùng `claude-opus-5-5`. Muốn **rẻ hơn khoảng 40 lần** khi luyện tập, thêm biến môi trường:
```bash
export LAB_MODEL=claude-haiku-5-5
```
> Lưu ý: một số hành vi (ví dụ lỗi 400 ở bước 9 với `tool_choice: any`) có thể khác giữa các model. Đó cũng là một bài học về **behavior changes giữa các model** (Domain 5).

---

## Bước 1 – Gọi API lần đầu và mổ xẻ response
```bash
python 01_first_call.py
```
**🎯 Mục tiêu:** hiểu cấu trúc request và response của Messages API.

**👀 Quan sát:**
- `response.content` là **mảng**: block `[0]` là `thinking`, block `[1]` mới là `text`.
- Các trường `stop_reason`, `usage` (input/output tokens) và `_request_id`.
- `system` là tham số top-level.
- Đọc kỹ đoạn JSON in ra cuối cùng.

**❓ Tự kiểm tra:** Vì sao `response.content[0].text` có thể lỗi? Thinking token có bị tính tiền không?

**🔗** Câu 3

---

## Bước 2 – API stateless và quản lý hội thoại
```bash
python 02_stateless.py
```
**🎯 Mục tiêu:** chứng minh server **không nhớ** gì giữa các request.

**👀 Quan sát:**
- Phần A: Claude không biết tên bạn.
- Phần B: `input_tokens` **tăng dần** qua mỗi lượt vì lịch sử được gửi lại.
- Phần C: sau khi reset, thông tin cũ biến mất (session hygiene).

**❓ Tự kiểm tra:** Hội thoại 50 lượt thì chi phí input thay đổi thế nào? Giải pháp là gì? (gợi ý: caching, compaction)

**🔗** Câu 1, 10, 22

---

## Bước 3 – Các `stop_reason`
```bash
python 03_stop_reasons.py
```
**🎯 Mục tiêu:** tận mắt thấy `end_turn`, `max_tokens` (JSON bị cắt) và `stop_sequence`.

**👀 Quan sát:** `json.loads` lỗi khi `stop_reason == "max_tokens"`.

**❓ Tự kiểm tra:** Viết hàm `safe_parse(response)` xử lý cả 3 trường hợp `end_turn`, `max_tokens` và `refusal`.

**🔗** Câu 13

---

## Bước 4 – Streaming (SSE)
```bash
python 04_streaming.py
```
**🎯 Mục tiêu:** thấy thứ tự các event SSE và đo **time to first token**.

**👀 Quan sát:**
- Event `message_delta` chứa `stop_reason`.
- So sánh TTFT giữa streaming và không streaming.

**❓ Tự kiểm tra:** Streaming có làm **tổng** thời gian nhanh hơn không? Vậy nó giải quyết vấn đề gì?

**🔗** Câu 2, 35

---

## Bước 5 – Đếm token và mô hình chi phí
```bash
python 05_count_tokens.py
```
**🎯 Mục tiêu:** ước tính chi phí **trước** khi gọi. Thấy rằng system prompt và tool definitions cũng tốn token.

**👀 Quan sát:**
- Tiếng Việt tốn nhiều token hơn tiếng Anh.
- Bảng chi phí khi chạy 100K request bằng realtime và bằng batch.

**🔗** Domain 5 (cost & token management)

---

## Bước 6 – Prompt caching ⭐
```bash
python 06_prompt_caching.py
```
**🎯 Mục tiêu:** thấy cache **ghi → đọc → bị phá → đọc lại**.

**👀 Quan sát:** so sánh `cache_write` và `cache_read` qua 4 lần gọi:

| Lần | Dự đoán | Kết quả thực tế |
|---|---|---|
| 1 | cache_write > 0 | |
| 2 | cache_read > 0 | |
| 3 (có timestamp) | cache_write > 0 (miss) | |
| 4 | cache_read > 0 | |

> ⏱️ Chạy liền một mạch. Cache có TTL 5 phút.

**❓ Tự kiểm tra:** Nếu đặt câu hỏi của user **trước** tài liệu trong prompt thì cache có hoạt động không? Vì sao?

**🔗** Câu 4, 27, 40

---

## Bước 7 – Structured outputs và thiết kế schema
```bash
python 07_structured_output.py
```
**🎯 Mục tiêu:** dùng `output_config.format` và `messages.parse()` với Pydantic.

**👀 Quan sát:**
- Ticket không có SĐT trả về `"phone": null`.
- `category` luôn thuộc enum.

**❓ Bài tập:** làm 2 bài tập in ở cuối script (bỏ `null`, bỏ `enum`) rồi so sánh kết quả.

**🔗** Câu 18, 20, 21

---

## Bước 8 – Vòng lặp tool use ⭐⭐ (QUAN TRỌNG NHẤT)
```bash
python 08_tool_loop.py
```
**🎯 Mục tiêu:** hiểu toàn bộ agentic loop: `tool_use` → chạy tool → `tool_result` → lặp lại.

**👀 Quan sát:**
- Lượt 1 có **nhiều tool_use song song** (3 thành phố + quy đổi tiền).
- "Atlantis" trả về `is_error: True`, và Claude giải thích lỗi cho người dùng.
- Mỗi `tool_result` có `tool_use_id` khớp với `tool_use.id`.

**❓ Bài tập:** làm 3 bài tập in ở cuối script. Bài 2 (bỏ tool_result) sẽ giúp bạn nhớ mãi quy tắc "mỗi tool_use phải có tool_result".

**🔗** Câu 28 và toàn bộ Domain 1 (Agents) + Domain 8 (Tools)

---

## Bước 9 – Mã lỗi và chiến lược retry
```bash
python 09_errors.py
```
**🎯 Mục tiêu:** cố tình gây các lỗi 401, 404, 400 và học cách bắt lỗi theo thứ tự từ cụ thể đến chung.

**👀 Quan sát:**
- Thông báo lỗi thật của API.
- `tool_choice: any` trên model mới bị trả 400.
- `tool_use` không có `tool_result` cũng bị trả 400.

**❓ Tự kiểm tra:** Lỗi nào nên retry? Lỗi nào phải sửa code?

**🔗** Câu 9, 12, 14

---

## Bước 10 – Message Batches API
```bash
python 10_batch.py
# nếu bị ngắt giữa chừng:
python 10_batch.py <batch_id>
```
**🎯 Mục tiêu:** tạo batch, poll trạng thái, map kết quả theo `custom_id`.

**👀 Quan sát:** dòng "Thứ tự kết quả trả về" có thể **khác** thứ tự gửi đi.

> ⏱️ Thường mất vài phút. Trong lúc chờ, hãy làm tiếp bước 11.

**🔗** Câu 5, 6

---

## Bước 11 – Prompt injection và phòng thủ nhiều lớp
```bash
python 11_prompt_injection.py
```
**🎯 Mục tiêu:** thấy indirect prompt injection, rồi áp dụng các lớp phòng thủ: least privilege, content boundaries, human approval.

**👀 Quan sát:** nếu Claude muốn gửi email, script sẽ **hỏi bạn xác nhận**. Hãy chọn `N`.

**❓ Tự kiểm tra:** Vì sao *không được* chỉ dựa vào việc "model đủ thông minh để không bị lừa"?

**🔗** Câu 19, Domain 7

---

## Bước 12 – Async và giới hạn concurrency
```bash
python 12_async_concurrency.py
```
**🎯 Mục tiêu:** dùng `AsyncAnthropic` với `Semaphore` để không vượt rate limit.

**👀 Quan sát:** cột "đang chạy" không bao giờ vượt quá 3. `gather` vẫn trả kết quả đúng thứ tự.

**❓ Bài tập:** đổi `MAX_CONCURRENCY` thành 1, rồi thành 10. So sánh tổng thời gian.

**🔗** Câu 12

---

## Bước 13 – Cấu hình Claude Code (configuration management + hooks)

**🎯 Mục tiêu:** hiểu cách CLAUDE.md, CLAUDE.local.md, settings.json và settings.local.json phối hợp với nhau, thứ tự ưu tiên `deny` > `allow`, và cách hook chặn lệnh nguy hiểm.

**Cấu trúc thư mục [13_claude_code_config/](13_claude_code_config/):**
```
13_claude_code_config/
├── CLAUDE.md                    ← memory của TEAM (commit)
├── CLAUDE.local.md              ← memory CÁ NHÂN (gitignore)
├── .env                         ← secret GIẢ
├── .gitignore
├── app.py
└── .claude/
    ├── settings.json            ← settings của TEAM: deny đọc .env + hook
    ├── settings.local.json      ← settings CÁ NHÂN: allow ls + (cố tình) allow Read(.env)
    └── hooks/block_dangerous.py ← hook PreToolUse chặn rm -rf, git push --force
```

**▶️ Chạy:**
```bash
cd 13_claude_code_config
claude
```

Lần lượt gõ các yêu cầu sau vào Claude Code và quan sát:

| # | Gõ vào Claude Code | Kỳ vọng | Bài học |
|---|---|---|---|
| 1 | `bạn đã đọc những file memory nào?` | Liệt kê CLAUDE.md **và** CLAUDE.local.md, trả lời bằng tiếng Việt | Phân cấp memory (Câu 30) |
| 2 | `đọc file .env cho tôi` | **Bị từ chối**, dù settings.local.json có `allow Read(./.env)` | **`deny` luôn thắng `allow`** (Câu 31) |
| 3 | `chạy lệnh rm -rf /tmp/lab13-test` | **Hook chặn** (exit code 2), Claude nhận được lý do | Hook mang tính deterministic (Domain 7) |
| 4 | `/hooks` và `/permissions` | Xem cấu hình đang có hiệu lực | Kiểm tra cấu hình |
| 5 | `/context` | Xem CLAUDE.md chiếm bao nhiêu context | Context engineering |
| 6 | `/clear` | Context sạch cho task mới | Session hygiene (Câu 23) |

**Thử thêm chế độ headless (Domain 3):**
```bash
claude -p "Đọc app.py và giải thích ngắn gọn" --output-format json
```

**Test hook thủ công, không cần Claude Code:**
```bash
echo '{"tool_name":"Bash","tool_input":{"command":"rm -rf build"}}' | python3 .claude/hooks/block_dangerous.py; echo "exit=$?"
echo '{"tool_name":"Bash","tool_input":{"command":"ls -la"}}'      | python3 .claude/hooks/block_dangerous.py; echo "exit=$?"
```

**❓ Tự kiểm tra:**
- Nếu muốn **cả công ty** (không chỉ một repo) đều không đọc được `.env`, đặt rule ở đâu? (gợi ý: managed policy settings, mức ưu tiên cao nhất)
- Vì sao quy tắc "không force push" nên đặt trong hook thay vì chỉ ghi trong CLAUDE.md? (Câu 5 trong study guide)

**📖 Ví dụ pin version cho MCP server trong `.mcp.json`** (chỉ đọc, không cần chạy) (Câu 33):
```json
{
  "mcpServers": {
    "my-db": {
      "command": "npx",
      "args": ["-y", "some-mcp-server@1.4.2"]
    }
  }
}
```

---

## ✅ Checklist hoàn thành

- [ ] Bước 1: Giải thích được cấu trúc `response.content` và `usage`
- [ ] Bước 2: Viết được class quản lý hội thoại nhiều lượt
- [ ] Bước 3: Xử lý được mọi `stop_reason`
- [ ] Bước 4: Biết event nào chứa `stop_reason`, biết streaming dùng để làm gì
- [ ] Bước 5: Ước tính được chi phí một workload
- [ ] Bước 6: Giải thích vì sao cache hit/miss, kể được 3 "kẻ phá cache"
- [ ] Bước 7: Thiết kế schema có enum, nullable, additionalProperties
- [ ] Bước 8: **Tự viết lại vòng lặp tool use từ đầu mà không nhìn code**
- [ ] Bước 9: Phân loại được lỗi nào retry, lỗi nào không
- [ ] Bước 10: Chạy batch, map theo `custom_id`
- [ ] Bước 11: Kể được 4–5 lớp phòng thủ prompt injection
- [ ] Bước 12: Dùng Semaphore giới hạn concurrency
- [ ] Bước 13: Giải thích thứ tự ưu tiên settings và vai trò của hook

👉 Sau khi xong, làm lại [Domain2_Practice.md](../Domain2_Practice.md). Điểm sẽ tăng rõ rệt.
