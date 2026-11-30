# DOMAIN 3: Claude Code Configuration & Workflows (20% số câu tính điểm)

> Nguồn chính: Claude Certified Architect – Foundations (CCAR-F) Exam Guide v1.1, Domain 3 (PDF trang 12–15), Section 8 (Exercise 2, trang 26), Section 9 (Sample Q4, Q5, Q6, Q10, trang 30–34), Appendix (section 17 của `exam-overview.md`).
> Câu hỏi luyện thêm lấy từ ngân hàng 175 câu `labs/claude_study/ccar-f/CCAR-F_Questions_and_Answers.txt`. Tài liệu ghi rõ đó là "practice bank", không phải Exam Guide.
> Phần nào ghi **(ngoài Exam Guide)** là kiến thức chung về Claude Code. Đề thi không trực tiếp kiểm tra phần đó, nhưng nó giúp bạn hiểu cơ chế.

---

## PHẦN 1. TỔNG QUAN DOMAIN

### 1.1. Trọng số
- Domain 3 chiếm **20% số câu tính điểm** (Blueprint, section 4). Domain 4 cũng chiếm 20%.
- Đề được chấm theo criterion-referenced, thang 100–1.000, điểm đỗ **720**. Tỷ lệ % từng domain trên score report chỉ để tham khảo; đỗ hay trượt tính theo tổng điểm scaled (section 10). Vì vậy Domain 3 vẫn đáng đầu tư: đây là domain "cụ thể" nhất (tên file, tên flag, tên frontmatter), học đúng là ăn điểm chắc.

### 1.2. Các scenario có Domain 3 (đề thi chọn ngẫu nhiên 4/6 scenario)

| # | Scenario | Bối cảnh (theo Exam Guide) | Domain 3 xuất hiện thế nào |
|---|---|---|---|
| **2** | **Code Generation with Claude Code** | Dùng Claude Code để sinh code, refactor, debug, viết tài liệu. Có custom slash commands, CLAUDE.md, plan mode vs direct execution. Domain chính: 3, 5 | Scenario "nhà" của Domain 3: chọn chỗ đặt CLAUDE.md, rules, commands, skills; chọn plan mode hay direct execution; tinh chỉnh dần bằng ví dụ, test, interview. Sample Q4, Q5, Q6 thuộc scenario này |
| **5** | **Claude Code for Continuous Integration** | Automated code review, test generation, PR feedback; feedback phải actionable và ít false positive. Domain chính: 3, 4 | TS 3.6: `-p`, `--output-format json`, `--json-schema`, CLAUDE.md làm context cho CI, independent reviewer, re-review không lặp comment, sinh test không trùng. Sample Q10 thuộc scenario này |
| **4** | **Developer Productivity with Claude** | Agent SDK; khám phá codebase lạ, legacy system, boilerplate, automation; built-in tools (Read, Write, Bash, Grep, Glob) + MCP servers. Domain chính: 2, 3, 1 | Explore subagent, plan mode khi khám phá codebase lạ, `context: fork` cho skill phân tích dài dòng, interview pattern khi làm domain lạ |

### 1.3. Danh sách Task Statements
| TS | Tên | Chủ đề cốt lõi |
|---|---|---|
| 3.1 | Configure CLAUDE.md files with appropriate hierarchy, scoping, and modular organization | Ai nhận được hướng dẫn (user/project/directory), @import, `.claude/rules/`, `/memory` |
| 3.2 | Create and configure custom slash commands and skills | `.claude/commands/` vs `~/.claude/commands/`, SKILL.md frontmatter (`context: fork`, `allowed-tools`, `argument-hint`), skill vs CLAUDE.md |
| 3.3 | Apply path-specific rules for conditional convention loading | `paths:` glob trong `.claude/rules/`, tiết kiệm token, quy ước nằm rải rác nhiều thư mục |
| 3.4 | Determine when to use plan mode vs direct execution | Plan mode cho việc kiến trúc/nhiều file, direct execution cho fix nhỏ, Explore subagent |
| 3.5 | Apply iterative refinement techniques for progressive improvement | Ví dụ I/O cụ thể, test trước, interview pattern, gom lỗi tương tác vào một message hay sửa tuần tự |
| 3.6 | Integrate Claude Code into CI/CD pipelines | `-p`, JSON output + schema, CLAUDE.md cho CI, session context isolation, re-review, tránh test trùng |

### 1.4. Ý tưởng xuyên suốt
Cả domain xoay quanh một câu hỏi: **đặt thông tin hoặc khả năng vào ĐÚNG cơ chế, ĐÚNG scope, cho nó xuất hiện ĐÚNG lúc.** Có 4 trục:

1. **Trục chia sẻ (ai nhận được?).** Thứ nằm trong repo (`CLAUDE.md`, `.claude/rules/`, `.claude/commands/`, `.claude/skills/`) đi theo version control đến cả team. Thứ nằm trong `~/.claude/...` chỉ là của cá nhân. Gặp câu "mọi developer khi clone/pull" thì chọn project-level. Gặp câu "cá nhân tôi muốn" thì chọn `~` và **đặt tên khác**.
2. **Trục thời điểm nạp (khi nào vào context?).** CLAUDE.md luôn được nạp. Rule có `paths:` chỉ nạp khi sửa file khớp glob. Skill/command chỉ chạy khi được gọi (on-demand). Đặt đúng chỗ thì đỡ tốn token và đỡ nhiễu.
3. **Trục cô lập context.** `context: fork` (skill), Explore subagent (discovery), independent review instance (CI). Output dài dòng, tính khám phá, hoặc có thiên kiến thì không được làm bẩn phiên chính.
4. **Trục cách làm việc.** Plan mode trước khi đụng tới thứ lớn; direct execution cho thứ nhỏ, rõ. Truyền đạt yêu cầu bằng ví dụ, test và câu hỏi thay vì văn xuôi mơ hồ. Tự động hóa bằng `-p` + output có cấu trúc.

Mẹo đề thi chung (rút từ phần giải thích của Sample Q4, Q6, Q10): đáp án sai thường là **cơ chế không tồn tại** (`.claude/config.json` với commands array, `CLAUDE_HEADLESS`, `--batch`), **cơ chế dựa vào việc Claude tự suy luận** (gom hết vào root CLAUDE.md rồi "để Claude tự hiểu"), hoặc **cơ chế đúng nhưng sai scope** (`~/.claude/commands/` cho thứ cần chia sẻ cả team).

---

## PHẦN 2. CHI TIẾT TỪNG TASK STATEMENT

---

### TASK STATEMENT 3.1: Configure CLAUDE.md files with appropriate hierarchy, scoping, and modular organization

#### Knowledge

**K3.1.1**
> The CLAUDE.md configuration hierarchy: user-level (`~/.claude/CLAUDE.md`), project-level (`.claude/CLAUDE.md` or root `CLAUDE.md`), and directory-level (subdirectory CLAUDE.md files)

- **Ý nghĩa:** CLAUDE.md là file "bộ nhớ", tức hướng dẫn mà Claude Code tự đọc và đưa vào context. Có 3 tầng:
  - **User-level** `~/.claude/CLAUDE.md`: nằm trong home directory của từng người, áp dụng cho mọi project của người đó.
  - **Project-level** `CLAUDE.md` ở root repo **hoặc** `.claude/CLAUDE.md`. Hai vị trí này tương đương nhau về scope: đều là project-level, đều commit vào repo.
  - **Directory-level**: `CLAUDE.md` đặt trong một thư mục con (ví dụ `packages/api/CLAUDE.md`), gắn với thư mục đó.
- **Vì sao:** mỗi loại hướng dẫn có phạm vi riêng. Sở thích cá nhân (ví dụ "trả lời ngắn gọn") không nên áp lên cả team. Chuẩn của team (ví dụ "Python phải có type hints") phải áp cho mọi người. Quy ước riêng của một module chỉ nên xuất hiện khi làm ở module đó. Gộp hết vào một tầng thì hoặc rò rỉ sở thích cá nhân, hoặc team không nhận được chuẩn chung, hoặc context bị nhiễu.
- **Ví dụ (Scenario 2):** monorepo có `CLAUDE.md` ở root ghi chuẩn chung (lint, test command), `packages/billing/CLAUDE.md` ghi quy ước riêng về tiền tệ (dùng Decimal, không dùng float). Dev A thích Claude giải thích bằng tiếng Việt nên ghi điều đó vào `~/.claude/CLAUDE.md` của mình.
- **Đề thi hỏi thế nào:** đề cho một file ở vị trí nào đó rồi hỏi "ai nhận được" hoặc "vì sao X không nhận được".
  - Đúng: nhận ra `~/.claude/...` là cá nhân; root `CLAUDE.md` / `.claude/CLAUDE.md` là của team.
  - Bẫy: nghĩ `.claude/CLAUDE.md` là "ẩn" hoặc cá nhân (sai, nó là project-level). Bẫy khác: nghĩ directory-level CLAUDE.md có thể áp cho file nằm rải rác nhiều thư mục (sai, nó gắn với thư mục, xem TS 3.3).
- **(ngoài Exam Guide)** Khi khởi động, Claude Code đọc các CLAUDE.md từ thư mục làm việc đi ngược lên. CLAUDE.md ở thư mục con được nạp khi Claude làm việc với file trong thư mục đó. Còn có `CLAUDE.local.md`: hướng dẫn cá nhân cho riêng một project, thường đưa vào `.gitignore`. Lab `labs/13_claude_code_config/` có cả `CLAUDE.md` (team) và `CLAUDE.local.md` (cá nhân, gitignored) để bạn quan sát.

**K3.1.2**
> That user-level settings apply only to that user—instructions in `~/.claude/CLAUDE.md` are not shared with teammates via version control

- **Ý nghĩa:** `~/.claude/CLAUDE.md` nằm ngoài repo nên không bao giờ đi theo git. Đồng đội clone repo sẽ không có những hướng dẫn đó.
- **Vì sao:** đây là nguồn gốc của một lỗi kinh điển. Một người viết chuẩn của team vào file user-level của mình, máy họ chạy đúng, nhưng người mới vào team thì Claude "không biết" chuẩn đó. Hiện tượng là hành vi khác nhau giữa các thành viên.
- **Ví dụ (Scenario 2):** tech lead ghi "mọi API handler phải dùng `ApiError`" vào `~/.claude/CLAUDE.md` từ một năm trước. Nhân viên mới join, Claude của họ sinh `try/catch` với chuỗi lỗi chung chung. Nguyên nhân: hướng dẫn nằm ở user-level của tech lead.
- **Đề thi hỏi thế nào:** "Dev mới không nhận được hướng dẫn, nguyên nhân/cách sửa?"
  - Đúng: hướng dẫn đang ở user-level, chuyển nó sang project-level (root `CLAUDE.md` hoặc `.claude/CLAUDE.md`, hoặc `.claude/rules/`) rồi commit.
  - Bẫy: cài lại Claude Code, nhấn mạnh prompt ("IMPORTANT"), bảo dev mới tự copy file (thủ công, dễ lệch), hoặc giải pháp nghe kỹ thuật nhưng không tồn tại.

**K3.1.3**
> The `@import` syntax for referencing external files to keep CLAUDE.md modular (e.g., importing specific standards files relevant to each package)

- **Ý nghĩa:** trong CLAUDE.md, bạn có thể tham chiếu file khác (cú pháp `@đường/dẫn/file.md`). Nội dung file đó được kéo vào như một phần của CLAUDE.md. Nhờ vậy chuẩn được viết **một lần** ở một chỗ, và mỗi CLAUDE.md chỉ import phần mình cần.
- **Vì sao:** tránh hai vấn đề: (1) **nhân bản**, tức copy cùng một chuẩn vào 15 file, khi chuẩn đổi thì lệch nhau; (2) **nạp thừa**, tức package không xử lý user data vẫn phải đọc security rules về user data.
- **Ví dụ (Scenario 2, monorepo):** `/docs/standards/` có `security-rules.md`, `testing-patterns.md`, `api-conventions.md`. `packages/auth/CLAUDE.md` import cả ba; `packages/notifications/CLAUDE.md` chỉ import `testing-patterns.md`.
- **Đề thi hỏi thế nào:** đúng là "@import có chọn lọc theo package". Các bẫy: gộp ba chuẩn thành một file chung rồi import file đó ở khắp nơi (lại nạp thừa); viết vào root CLAUDE.md câu "bỏ qua security-rules ở package X" (dựa vào suy luận, không đáng tin); để nguyên việc copy trùng lặp.
- **(ngoài Exam Guide)** Đường dẫn import có thể tương đối hoặc tuyệt đối, kể cả `@~/...`; import lồng nhau được nhưng có giới hạn độ sâu; `@` nằm trong code span/code block không được coi là import.

**K3.1.4**
> `.claude/rules/` directory for organizing topic-specific rule files as an alternative to a monolithic CLAUDE.md

- **Ý nghĩa:** thay vì một CLAUDE.md dài 500+ dòng, bạn tách thành nhiều file theo chủ đề trong `.claude/rules/` (`testing.md`, `api-conventions.md`, `deployment.md`...). Thư mục này nằm trong repo nên được chia sẻ cho team.
- **Vì sao:** file khổng lồ khó bảo trì (nhiều người sửa cùng file, khó review, khó tìm), dễ mâu thuẫn nội bộ và luôn nạp toàn bộ. Tách theo chủ đề giúp mỗi file có "chủ" rõ ràng, review diff gọn, và còn có thể **path-scope** từng file (TS 3.3) để chỉ nạp khi cần.
- **Ví dụ:** repo infra có CLAUDE.md 500 dòng lẫn lộn Terraform, Kubernetes, pipelines. Tách thành `.claude/rules/terraform.md`, `kubernetes.md`, `pipelines.md`.
- **Đề thi hỏi thế nào:** "CLAUDE.md quá lớn, khó bảo trì" thì đúng là tách sang `.claude/rules/`. Sai: viết thêm header cho đẹp (vẫn là một khối, vẫn nạp toàn bộ), hoặc thêm nội dung vào CLAUDE.md cho dài hơn.
- **(ngoài Exam Guide)** File rule **không có** frontmatter `paths` sẽ được nạp vô điều kiện, giống nội dung CLAUDE.md. File có `paths` chỉ nạp khi làm việc với file khớp glob.

#### Skills

**S3.1.1**
> Diagnosing configuration hierarchy issues (e.g., a new team member not receiving instructions because they're in user-level rather than project-level configuration)

- **Ý nghĩa:** khi hành vi của Claude khác nhau giữa người này với người kia, nghi phạm số một là **tầng cấu hình**: hướng dẫn đang nằm ở đâu, ai đọc được nó.
- **Vì sao:** đây là lỗi cấu hình chứ không phải lỗi model. Sửa prompt hay nhấn mạnh không giải quyết được vì máy người kia **không hề có** hướng dẫn đó.
- **Ví dụ:** Dev B mới vào, Claude không chạy `make lint` trước khi commit như máy Dev A. Kiểm tra thì thấy dòng "always run make lint" nằm trong `~/.claude/CLAUDE.md` của A. Chuyển dòng đó vào `CLAUDE.md` của repo rồi commit.
- **Đề thi hỏi thế nào:** đúng là "move from user-level to project-level". Bẫy: "ask the new member to reinstall", "add IMPORTANT to the prompt", "each developer copies the file manually".

**S3.1.2**
> Using @import to selectively include relevant standards files in each package's CLAUDE.md based on maintainer domain knowledge

- **Ý nghĩa:** người maintain một package hiểu package đó có xử lý user data hay có expose API không, nên **họ** quyết định CLAUDE.md của package import chuẩn nào.
- **Vì sao:** khi tên package không cho biết nó thuộc loại nào (ví dụ `/packages/auth/`, `/packages/billing/` tổ chức theo feature), không thể dùng một glob chung để biết package nào cần security rules. Kiến thức nằm trong đầu maintainer, nên dùng @import theo từng package là hợp lý nhất.
- **Ví dụ (practice bank Q90):** monorepo 15 package, ba chuẩn dùng chung, các CLAUDE.md đang copy cả ba. Đáp án: "Use @imports in each package's CLAUDE.md to reference only the specific standard files relevant to that package, based on the maintainer's domain knowledge."
- **Đề thi hỏi thế nào:** bẫy trong Q90:
  - (A) tạo shared-standards gộp cả ba rồi import ở mọi nơi, vẫn nạp thừa;
  - (B) `.claude/rules/` với `paths` liệt kê từng package: chạy được nhưng phải duy trì danh sách tập trung, đi ngược tinh thần "maintainer tự cấu hình", và không có quy luật tên để viết glob;
  - (D) root CLAUDE.md kèm câu "ignore security-rules.md khi...", dựa vào suy luận.
  Phân biệt với TS 3.3: khi file **có quy luật đường dẫn hoặc tên** (`**/*.test.tsx`, `terraform/**`) thì chọn path-scoped rules. Khi việc chọn chuẩn dựa vào **hiểu biết nghiệp vụ** của maintainer cho từng package thì chọn @import có chọn lọc.

**S3.1.3**
> Splitting large CLAUDE.md files into focused topic-specific files in `.claude/rules/` (e.g., testing.md, api-conventions.md, deployment.md)

- **Ý nghĩa:** kỹ năng refactor cấu hình: tách theo chủ đề, mỗi file một mối quan tâm.
- **Vì sao:** dễ bảo trì, dễ phân công, và chuẩn bị sẵn để path-scope từng file. Ví dụ `testing.md` chỉ nạp khi sửa file test.
- **Ví dụ:** trước có `CLAUDE.md` (600 dòng). Sau: `CLAUDE.md` (50 dòng chuẩn chung) cộng `.claude/rules/testing.md`, `.claude/rules/api-conventions.md`, `.claude/rules/deployment.md`.
- **Đề thi hỏi thế nào:** đúng là tách sang `.claude/rules/`. Sai: chia thành các CLAUDE.md trong thư mục con khi quy ước không gắn với thư mục; giữ một file và "sắp xếp lại header".

**S3.1.4**
> Using the `/memory` command to verify which memory files are loaded and diagnose inconsistent behavior across sessions

- **Ý nghĩa:** `/memory` cho bạn biết phiên hiện tại đang nạp những memory file nào (CLAUDE.md các tầng, file import...).
- **Vì sao:** khi Claude "lúc theo, lúc không theo" quy ước, việc đầu tiên là **kiểm chứng giả định** rằng file quy ước có thực sự được nạp không, thay vì đoán rồi sửa nội dung.
- **Ví dụ (practice bank Q120):** quy ước `ApiError` trong root CLAUDE.md lúc được theo lúc không, ngẫu nhiên giữa các session. Đáp án: "Run /memory to check which memory files are loaded and verify your CLAUDE.md is included." Có thể session được mở từ thư mục khác nên không nạp file đó.
- **Đề thi hỏi thế nào:** bẫy: thêm ví dụ code chi tiết vào CLAUDE.md (sửa nội dung khi chưa biết file có được nạp không), đi tìm xung đột trong `~/.claude/...` một cách mò mẫm. Bước chẩn đoán đầu tiên luôn là `/memory`.
- **(ngoài Exam Guide)** `/memory` còn cho phép mở file memory ra để chỉnh sửa.

#### Minh họa TS 3.1 (minh họa, không có trong Exam Guide)
```text
repo/
├── CLAUDE.md                      # project-level, commit vào git, cả team nhận
├── .claude/
│   └── rules/
│       ├── testing.md             # topic file (có thể path-scope, TS 3.3)
│       ├── api-conventions.md
│       └── deployment.md
├── docs/standards/
│   ├── security-rules.md
│   ├── testing-patterns.md
│   └── api-conventions.md
└── packages/
    ├── auth/CLAUDE.md             # directory-level
    └── notifications/CLAUDE.md

~/.claude/CLAUDE.md                # user-level, CHỈ của bạn, không đi theo git
```
```markdown
<!-- packages/auth/CLAUDE.md : maintainer chọn chuẩn phù hợp -->
# Auth package
@../../docs/standards/security-rules.md
@../../docs/standards/testing-patterns.md
@../../docs/standards/api-conventions.md

<!-- packages/notifications/CLAUDE.md -->
# Notifications package
@../../docs/standards/testing-patterns.md
```

**Tóm tắt TS 3.1:** Có 3 tầng: user (`~/.claude/CLAUDE.md`, chỉ cá nhân), project (root hoặc `.claude/CLAUDE.md`, chia sẻ qua VCS), directory (gắn với thư mục). Muốn modular thì dùng `@import` có chọn lọc theo package, hoặc tách sang `.claude/rules/`. Chẩn đoán bằng `/memory` trước; "người mới không nhận hướng dẫn" nghĩa là hướng dẫn đang ở user-level.

---

### TASK STATEMENT 3.2: Create and configure custom slash commands and skills

#### Knowledge

**K3.2.1**
> Project-scoped commands in `.claude/commands/` (shared via version control) vs user-scoped commands in `~/.claude/commands/` (personal)

- **Ý nghĩa:** một file markdown trong `.claude/commands/` trở thành một slash command. Ví dụ `.claude/commands/review.md` thành `/review`. Đặt trong repo thì cả team có; đặt trong `~/.claude/commands/` thì chỉ mình bạn có.
- **Vì sao:** workflow lặp lại (review theo checklist, tạo migration...) nên được đóng gói thành lệnh. Muốn **mọi người** dùng chung và luôn đồng bộ khi team sửa thì phải để nó trong version control.
- **Ví dụ (Sample Q4):** lệnh `/review` chạy checklist review chuẩn của team, ai clone/pull cũng có, nên đặt ở `.claude/commands/review.md`.
- **Đề thi hỏi thế nào:** đúng là `.claude/commands/` trong repo. Bẫy: `~/.claude/commands/` (cá nhân); "CLAUDE.md ở root" (CLAUDE.md chứa instructions/context, không định nghĩa command); `.claude/config.json` với commands array (**không tồn tại**).
- **(ngoài Exam Guide)** Trong file command có thể dùng `$ARGUMENTS` để nhận tham số. Các phiên bản Claude Code mới gộp custom commands vào skills, nhưng `.claude/commands/` vẫn hoạt động. Với đề thi, hãy theo Exam Guide.

**K3.2.2**
> Skills in `.claude/skills/` with SKILL.md files that support frontmatter configuration including `context: fork`, `allowed-tools`, and `argument-hint`

- **Ý nghĩa:** một skill là một thư mục `.claude/skills/<tên>/` chứa `SKILL.md`. Phần đầu là YAML frontmatter cấu hình (tên, mô tả, `context`, `allowed-tools`, `argument-hint`), phần thân là hướng dẫn workflow. Có thể kèm file phụ (script, template).
- **Vì sao:** so với command thuần, skill có **cấu hình chạy**: chạy cô lập (`context: fork`), hạn chế tool (`allowed-tools`), gợi ý tham số (`argument-hint`). Đó là thứ biến một "prompt dài" thành một workflow an toàn và tái sử dụng được.
- **Ví dụ (Scenario 2, practice bank Q148):** team hay migrate React component sang Vue, muốn ai cũng gõ được `/migrate-component` và workflow luôn đồng bộ khi team sửa. Đáp án: `.claude/skills/migrate-component/SKILL.md` ở project root, commit vào git.
- **Đề thi hỏi thế nào:** ba key frontmatter được Exam Guide nêu tên là `context: fork`, `allowed-tools`, `argument-hint`. Bẫy: các key hoặc cơ chế bịa ra, ví dụ trong Q148 là "`.claude/settings.json` với `skillOverrides` entry để đăng ký và định nghĩa workflow"; "đặt khối hướng dẫn chi tiết vào root CLAUDE.md" (luôn nạp, không phải on-demand); `~/.claude/skills/` trên máy từng người (không đồng bộ).
- **(ngoài Exam Guide)** Frontmatter thường có `name`, `description`. Claude có thể tự quyết định dùng skill dựa vào `description`, hoặc người dùng gọi bằng `/tên-skill`.

**K3.2.3**
> The `context: fork` frontmatter option for running skills in an isolated sub-agent context, preventing skill outputs from polluting the main conversation

- **Ý nghĩa:** với `context: fork`, skill chạy trong một **sub-agent context riêng**. Những gì nó đọc, thử, in ra ở bên trong không đổ vào cuộc hội thoại chính; phiên chính chỉ nhận kết quả cuối.
- **Vì sao:** context window là tài nguyên hữu hạn. Một skill phân tích codebase có thể đọc hàng chục file và in hàng nghìn dòng; nếu chạy inline thì phiên chính bị "ô nhiễm": tốn token, đẩy thông tin quan trọng ra xa, Claude bị phân tán (liên quan Domain 5).
- **Ví dụ (Scenario 4):** skill `/analyze-deps` quét toàn repo để vẽ dependency graph. Với `context: fork`, phiên chính chỉ nhận bản tóm tắt "module A phụ thuộc B, C; có vòng lặp A→C→A".
- **Đề thi hỏi thế nào:** "Skill sinh output dài hoặc mang tính khám phá, làm phiên chính rối" thì đúng là `context: fork`. Bẫy: "chạy inline rồi `/compact` sau" (chữa cháy), "chia thành nhiều command nhỏ" (không giải quyết ô nhiễm), các tên giả như `isolation: true`, `mode: sandbox`.

**K3.2.4**
> Personal skill customization: creating personal variants in `~/.claude/skills/` with different names to avoid affecting teammates

- **Ý nghĩa:** muốn chỉnh một skill của team theo ý mình thì **không sửa bản trong repo**. Hãy copy sang `~/.claude/skills/<tên-khác>/` và sửa ở đó.
- **Vì sao:** sửa bản trong repo ảnh hưởng cả team. Trùng tên với skill của team thì gây nhầm lẫn: không rõ đang gọi bản nào, hành vi của bạn lệch khỏi team mà không ai biết. Đặt tên khác giúp hai bản cùng tồn tại rõ ràng.
- **Ví dụ:** team có `.claude/skills/review/`. Bạn muốn bản review thêm bước kiểm tra hiệu năng nên tạo `~/.claude/skills/review-perf/SKILL.md`.
- **Đề thi hỏi thế nào:** đúng là personal variant ở `~/.claude/skills/` với **tên khác**. Bẫy: sửa trực tiếp skill trong repo; tạo bản cá nhân **cùng tên**; fork cả repo.
- **(ngoài Exam Guide)** Theo tài liệu Claude Code hiện hành, khi trùng tên giữa các tầng sẽ có thứ tự ưu tiên giữa vị trí enterprise, personal và project. Đây là thêm một lý do không nên trùng tên.

#### Skills

**S3.2.1**
> Creating project-scoped slash commands in `.claude/commands/` for team-wide availability via version control

- **Ý nghĩa:** kỹ năng thực hành: tạo file `.claude/commands/<tên>.md`, commit, và cả team có `/tên`.
- **Vì sao:** thay cho thói quen dán checklist thủ công vào mỗi phiên, vốn dễ quên, dễ lệch phiên bản.
- **Ví dụ (practice bank Q167):** team muốn Claude theo checklist review 8 mục mỗi khi review PR, nhưng cũng dùng Claude cho nhiều việc khác (viết feature, debug, viết docs). Đang dán checklist thủ công. Đáp án: "Create a /review slash command containing the checklist, invoked when starting reviews."
- **Đề thi hỏi thế nào:** trong Q167 có bẫy "thêm checklist vào CLAUDE.md dưới mục Code Review". Sai vì CLAUDE.md luôn được nạp, kể cả khi debug hay viết docs, nên lãng phí và gây nhiễu. Các bẫy khác: "plan mode mặc định cho review" (plan mode không phải chỗ chứa checklist), "subagent review riêng" (phức tạp hơn mức cần).

**S3.2.2**
> Using `context: fork` to isolate skills that produce verbose output (e.g., codebase analysis) or exploratory context (e.g., brainstorming alternatives) from the main session

- **Ý nghĩa:** hai loại skill nên fork: (1) **verbose**, ví dụ phân tích codebase; (2) **exploratory**, ví dụ brainstorm nhiều phương án. Loại thứ hai đáng chú ý: brainstorm để lại nhiều ý "nháp" mà sau đó có thể làm Claude dao động trong phiên chính.
- **Vì sao:** giữ phiên chính sạch, chỉ chứa quyết định và kết quả. Ý tưởng bị loại không nên ở lại context, vì chúng có thể ảnh hưởng các bước sau.
- **Ví dụ:** skill `/brainstorm-cache` liệt kê 5 chiến lược cache kèm ưu nhược điểm, chạy với `context: fork`, chỉ trả về "khuyến nghị: write-through + TTL 5 phút, lý do...".
- **Đề thi hỏi thế nào:** nhận diện được hai từ khóa "verbose" và "exploratory/brainstorming". Đáp án sai thường bảo chạy inline, hoặc dùng `allowed-tools` để "giảm output" (sai cơ chế: `allowed-tools` giới hạn tool chứ không cô lập context).

**S3.2.3**
> Configuring `allowed-tools` in skill frontmatter to restrict tool access during skill execution (e.g., limiting to file write operations to prevent destructive actions)

- **Ý nghĩa:** khai báo danh sách tool mà skill được dùng khi chạy. Ví dụ skill sinh boilerplate chỉ cần ghi file, không cần `Bash`, nên không thể chạy `rm -rf` hay `git push --force`.
- **Vì sao:** least privilege ở cấp workflow. Hạn chế bằng **cấu hình** đáng tin hơn câu cảnh báo trong prompt ("đừng xóa file"), vì lời nhắc trong prompt có tính xác suất.
- **Ví dụ:** skill `/scaffold-endpoint` có `allowed-tools: Read, Write`. Nó đọc template và ghi file mới, không thể chạy lệnh shell.
- **Đề thi hỏi thế nào:** đúng là `allowed-tools` trong frontmatter. Bẫy: "thêm cảnh báo vào phần thân SKILL.md", "dựa vào CLAUDE.md dặn đừng làm hành động phá hủy".
- **(ngoài Exam Guide)** Tài liệu Claude Code hiện hành mô tả `allowed-tools` là danh sách tool được dùng **không cần hỏi quyền** khi skill đang chạy. Để **chặn cứng** còn có permissions `deny` trong `settings.json` hoặc hook (lab 13 có `permissions.deny` cho `.env` và một PreToolUse hook chặn lệnh nguy hiểm). Trong đề thi, hiểu theo Exam Guide: `allowed-tools` = giới hạn tool của skill.

**S3.2.4**
> Using `argument-hint` frontmatter to prompt developers for required parameters when they invoke the skill without arguments

- **Ý nghĩa:** `argument-hint` hiển thị gợi ý tham số cần nhập, ví dụ `[module path]` hoặc `[issue-number]`, để dev biết phải truyền gì.
- **Vì sao:** skill cần tham số mà bị gọi trống thì sẽ đoán sai, chạy trên phạm vi sai, hoặc thất bại âm thầm. Gợi ý giúp người dùng truyền đúng ngay từ đầu.
- **Ví dụ:** skill `/fix-issue` có `argument-hint: "[issue-number]"`. Gõ `/fix-issue` là thấy gợi ý cần số issue.
- **Đề thi hỏi thế nào:** "dev hay quên truyền tham số" thì chọn `argument-hint`. Bẫy: viết vào CLAUDE.md "nhớ truyền tham số", hoặc các key bịa như `required-args`, `params:`.

**S3.2.5**
> Choosing between skills (on-demand invocation for task-specific workflows) and CLAUDE.md (always-loaded universal standards)

- **Ý nghĩa:** quy tắc phân loại:
  - **CLAUDE.md** cho chuẩn **phổ quát, luôn đúng** với mọi tác vụ (coding style, lệnh test, quy ước đặt tên). Nó **luôn được nạp**.
  - **Skill/command** cho **workflow theo tác vụ** (review checklist, migration, release). Chỉ nạp khi gọi.
- **Vì sao:** đưa workflow vào CLAUDE.md làm mọi phiên phải mang theo nội dung không liên quan, tốn token và gây nhiễu. Ngược lại, đưa chuẩn phổ quát vào skill thì nó chỉ được áp dụng khi ai đó nhớ gọi.
- **Ví dụ:** "Dùng 4-space indentation" thuộc CLAUDE.md. "Quy trình 8 bước migrate React sang Vue" thuộc skill.
- **Đề thi hỏi thế nào:** Q167, Q148 (practice bank) và Sample Q6 (phương án C: skill cho quy ước code. Sai vì quy ước cần áp **tự động**, còn skill cần gọi thủ công hoặc phụ thuộc vào việc Claude chọn nạp).

#### Minh họa TS 3.2 (minh họa, không có trong Exam Guide)
```text
repo/.claude/
├── commands/
│   └── review.md                    # -> /review cho cả team
└── skills/
    └── analyze-codebase/
        └── SKILL.md

~/.claude/
├── commands/my-standup.md           # lệnh cá nhân
└── skills/analyze-codebase-verbose/ # biến thể cá nhân, TÊN KHÁC
    └── SKILL.md
```
```markdown
---
name: analyze-codebase
description: Phân tích kiến trúc & dependency của một module, trả về tóm tắt
context: fork                  # chạy ở sub-agent context riêng, không làm bẩn phiên chính
allowed-tools: Read, Grep, Glob   # chỉ đọc, không Bash/Write
argument-hint: "[module path]"   # gợi ý tham số khi gọi trống
---
Phân tích module $ARGUMENTS:
1. Liệt kê entry points và public API
2. Vẽ dependency (import) vào/ra
3. Trả về TÓM TẮT tối đa 20 dòng: rủi ro, vòng phụ thuộc, điểm nóng
```
```markdown
<!-- .claude/commands/review.md -->
Review thay đổi hiện tại theo checklist của team:
1. API changes có backward-compatible?
2. Test coverage cho nhánh mới?
3. Docs cập nhật?
4. Security: input validation, secrets...
```

**Tóm tắt TS 3.2:** Command/skill cho cả team đặt trong `.claude/commands/` hoặc `.claude/skills/` (repo); bản cá nhân đặt trong `~/.claude/...` và **đặt tên khác**. SKILL.md frontmatter có `context: fork` (cô lập output dài dòng hoặc khám phá), `allowed-tools` (giới hạn tool), `argument-hint` (gợi ý tham số). Chuẩn phổ quát đặt trong CLAUDE.md (luôn nạp); workflow theo tác vụ đặt trong skill (on-demand).

---

### TASK STATEMENT 3.3: Apply path-specific rules for conditional convention loading

#### Knowledge

**K3.3.1**
> `.claude/rules/` files with YAML frontmatter `paths` fields containing glob patterns for conditional rule activation

- **Ý nghĩa:** file rule có thể mở đầu bằng frontmatter `paths: [...]` chứa glob pattern. Rule chỉ "kích hoạt" khi Claude làm việc với file khớp pattern.
- **Vì sao:** việc áp dụng quy ước trở nên **tất định theo đường dẫn**, không phụ thuộc Claude tự suy ra "file này thuộc khu vực nào".
- **Ví dụ:** `.claude/rules/react.md` với `paths: ["src/components/**/*.tsx"]` chứa quy ước "functional component + hooks".
- **Đề thi hỏi thế nào:** đúng là `.claude/rules/` + YAML frontmatter `paths`. Bẫy: các field giả như `include:`, `match:`, `applies_to:`, hoặc "đặt globs trong `settings.json`".

**K3.3.2**
> How path-scoped rules load only when editing matching files, reducing irrelevant context and token usage

- **Ý nghĩa:** rule Terraform không chiếm context khi bạn đang sửa Kubernetes manifest.
- **Vì sao:** context ít nhiễu thì Claude tập trung hơn và tốn ít token hơn. Quy ước của khu vực khác có thể gây áp dụng nhầm.
- **Ví dụ (practice bank Q138):** repo IaC có `/terraform/`, `/kubernetes/`, `/pipelines/`. Root CLAUDE.md dài 500+ dòng, sửa Kubernetes vẫn phải nạp quy ước Terraform. Đáp án: "Create files in .claude/rules/ with YAML frontmatter path-scoping (e.g., paths: ["terraform/**/*"]), loading rules only when editing matching files."
- **Đề thi hỏi thế nào:** các bẫy trong Q138:
  - (B) CLAUDE.md trong thư mục con: tình huống này chạy được nhưng không phải đáp án tốt nhất. Đề nhấn mạnh **nạp có điều kiện theo file đang sửa**, và path rule còn bao được cả file liên quan nằm ngoài thư mục;
  - (C) thêm header vào root CLAUDE.md, vẫn nạp toàn bộ;
  - (D) `@import` vào root CLAUDE.md: import vẫn **luôn được nạp**, không giảm token.
  Điểm phân biệt then chốt: **@import = modular nhưng vẫn nạp luôn**; **paths rule = nạp có điều kiện**.

**K3.3.3**
> The advantage of glob-pattern rules over directory-level CLAUDE.md files for conventions that span multiple directories (e.g., test files spread throughout a codebase)

- **Ý nghĩa:** CLAUDE.md trong thư mục con **gắn với thư mục** (directory-bound). Quy ước theo **loại file** nằm rải rác khắp nơi (ví dụ test đặt cạnh source: `Button.test.tsx` cạnh `Button.tsx`) không gắn được vào một thư mục nào. Glob `**/*.test.tsx` thì bao trọn.
- **Vì sao:** muốn dùng CLAUDE.md thư mục con thì phải copy quy ước test vào **mọi** thư mục có test. Cách đó không bảo trì được và dễ lệch.
- **Ví dụ (Sample Q6):** quy ước test thống nhất cho mọi file test, bất kể chúng nằm đâu.
- **Đề thi hỏi thế nào:** Sample Q6, đáp án A. Phương án D (CLAUDE.md mỗi thư mục con) sai vì "CLAUDE.md files are directory-bound".

#### Skills

**S3.3.1**
> Creating `.claude/rules/` files with YAML frontmatter path scoping (e.g., `paths: ["terraform/**/*"]`) so rules load only when editing matching files

- **Ý nghĩa:** viết đúng cú pháp: frontmatter YAML ở đầu file, key `paths`, giá trị là mảng glob.
- **Vì sao:** sai cú pháp thì rule không nạp, hoặc nạp vô điều kiện.
- **Ví dụ:**
  ```markdown
  ---
  paths: ["terraform/**/*"]
  ---
  # Terraform conventions
  - Mọi resource phải có tag `owner`, `env`
  - Không hard-code region; dùng variable
  ```
- **Đề thi hỏi thế nào:** nhận diện đúng mẫu `paths: ["terraform/**/*"]`. Bẫy là các cấu hình trông hợp lý nhưng không tồn tại.

**S3.3.2**
> Using glob patterns in path-specific rules to apply conventions to files by type regardless of directory location (e.g., `**/*.test.tsx` for all test files)

- **Ý nghĩa:** `**` khớp bất kỳ độ sâu thư mục nào, nên `**/*.test.tsx` bắt mọi file test TSX ở bất cứ đâu. Exercise 2 dùng `**/*.test.*` cho mọi loại file test.
- **Vì sao:** quy ước theo **loại file** (test, migration, stories, `*.proto`) cần một cơ chế không phụ thuộc vị trí.
- **Ví dụ:** `paths: ["**/*.test.tsx", "**/*.spec.ts"]` cho quy ước test; `paths: ["**/migrations/*.sql"]` cho quy ước migration.
- **Đề thi hỏi thế nào:** đề mô tả "test files spread throughout the codebase" thì chọn glob theo loại file.

**S3.3.3**
> Choosing path-specific rules over subdirectory CLAUDE.md files when conventions must apply to files spread across the codebase

- **Ý nghĩa:** quy tắc lựa chọn:
  - quy ước gắn với **một cây thư mục** duy nhất: subdirectory CLAUDE.md chấp nhận được, nhưng path rule cũng làm được và nạp có điều kiện;
  - quy ước gắn với **loại file nằm rải rác**: **bắt buộc** chọn path rule.
- **Vì sao:** subdirectory CLAUDE.md không biểu diễn được "mọi file `*.test.tsx` ở mọi nơi".
- **Ví dụ:** quy ước Storybook cho `**/*.stories.tsx` nằm rải rác trong 40 thư mục component, nên dùng `.claude/rules/storybook.md`.
- **Đề thi hỏi thế nào:** từ khóa "regardless of location", "spread throughout", "alongside the code they test" là tín hiệu chọn path rule.
- **(ngoài Exam Guide, nhưng xuất hiện trong practice bank)** Rule vẫn là **hướng dẫn**, Claude có thể không tuân thủ 100%. Khi yêu cầu phải **tuyệt đối** (không bao giờ sửa `db/migrations/`, luôn chạy Prettier) thì đáp án là cơ chế tất định: `permissions.deny` hoặc hook (practice bank Q103: PostToolUse hook chạy Prettier; Q166: `Edit(./db/migrations/**)` trong `permissions.deny` + PostToolUse hook, còn sở thích logging thì giữ trong CLAUDE.md). Hook thuộc Domain 1. Bẫy trong Q166 (B) là chuyển mọi thứ thành path-scoped rule để "cấm sửa migration", vẫn chỉ là lời dặn.

#### Minh họa TS 3.3 (minh họa, không có trong Exam Guide)
```text
.claude/rules/
├── api.md          # paths: ["src/api/**/*"]
├── react.md        # paths: ["src/components/**/*.tsx"]
├── testing.md      # paths: ["**/*.test.*"]
├── terraform.md    # paths: ["terraform/**/*"]
└── general.md      # không có paths -> nạp vô điều kiện (ngoài Exam Guide)
```
```markdown
---
paths: ["**/*.test.tsx", "**/*.test.ts"]
---
# Testing conventions (áp cho MỌI file test, ở bất kỳ thư mục nào)
- Dùng React Testing Library, query theo role; không query theo className
- Dùng fixture trong `test/fixtures/`, không tạo mock thủ công cho `apiClient`
- Mỗi test kiểm hành vi, không assert "không throw" một cách vô nghĩa
```

**Tóm tắt TS 3.3:** `.claude/rules/*.md` với frontmatter `paths: [glob]` thì chỉ nạp khi sửa file khớp, giúp giảm token và nhiễu. Glob theo loại file (`**/*.test.tsx`) xử lý được quy ước rải rác mà CLAUDE.md thư mục con (directory-bound) không làm được. Phân biệt: `@import` = modular nhưng luôn nạp; `paths` = nạp có điều kiện; skill = gọi thủ công.

---

### TASK STATEMENT 3.4: Determine when to use plan mode vs direct execution

#### Knowledge

**K3.4.1**
> Plan mode is designed for complex tasks involving large-scale changes, multiple valid approaches, architectural decisions, and multi-file modifications

- **Ý nghĩa:** 4 tín hiệu cần plan mode: (1) thay đổi quy mô lớn; (2) có nhiều cách làm hợp lệ, phải chọn; (3) quyết định kiến trúc; (4) sửa nhiều file.
- **Vì sao:** những việc này có chi phí sai lầm cao. Chọn sai hướng ở bước đầu thì phải làm lại hàng chục file.
- **Ví dụ (Sample Q5):** tách monolith thành microservices: hàng chục file, quyết định service boundaries và module dependencies.
- **Đề thi hỏi thế nào:** đề thường **nói thẳng** độ phức tạp ("dozens of files", "decisions about service boundaries"). Đáp án đúng: vào plan mode **ngay**. Bẫy: "bắt đầu direct execution, gặp phức tạp mới chuyển" (độ phức tạp đã nêu sẵn trong yêu cầu).
- **(ngoài Exam Guide)** Trong Claude Code, plan mode chỉ cho đọc/phân tích, không sửa file cho đến khi bạn duyệt kế hoạch. Có thể bật bằng Shift+Tab để chuyển chế độ, hoặc `claude --permission-mode plan`.

**K3.4.2**
> Direct execution is appropriate for simple, well-scoped changes (e.g., adding a single validation check to one function)

- **Ý nghĩa:** thay đổi đơn giản, phạm vi rõ thì cứ làm thẳng.
- **Vì sao:** với việc nhỏ, plan mode là **overhead** vô ích: tốn thời gian và token, không giảm được rủi ro đáng kể.
- **Ví dụ (practice bank Q102):** thêm kiểm tra ngày sự kiện phải ở tương lai, tức một câu điều kiện trong một hàm của một file. Đáp án: "Use direct execution to make the change."
- **Đề thi hỏi thế nào:** bẫy trong Q102: "plan mode để phân tích ảnh hưởng lên toàn reservation flow", "plan mode để lập chiến lược chi tiết", "bật extended thinking". Tất cả là over-engineering cho một thay đổi một dòng.

**K3.4.3**
> Plan mode enables safe codebase exploration and design before committing to changes, preventing costly rework

- **Ý nghĩa:** plan mode cho phép **khám phá an toàn**: đọc code, hiểu dependency, thiết kế, mà chưa sửa gì. Chỉ khi kế hoạch được duyệt mới bắt đầu sửa.
- **Vì sao:** phát hiện dependency **trước** khi sửa thì rẻ hơn nhiều so với phát hiện **giữa chừng** khi đã sửa 20 file.
- **Ví dụ:** trước khi tách service Order, plan mode cho thấy `Order` và `Inventory` dùng chung transaction, nên boundary phải tính lại. Chưa có file nào bị sửa.
- **Đề thi hỏi thế nào:** Sample Q5 phương án B ("cứ làm từng bước, để implementation lộ ra boundary tự nhiên") sai vì "risks costly rework when dependencies are discovered late".

**K3.4.4**
> The **Explore subagent** for isolating verbose discovery output and returning summaries to preserve main conversation context

- **Ý nghĩa:** Explore subagent là sub-agent chuyên **khám phá**: tìm file, grep, đọc nhiều. Nó tự tiêu hóa phần output dài và chỉ trả **tóm tắt** về phiên chính.
- **Vì sao:** pha discovery sinh rất nhiều output (kết quả grep, nội dung file). Nếu đổ hết vào phiên chính thì context cạn trước khi tới pha implementation.
- **Ví dụ (Scenario 4):** "Tìm mọi chỗ dùng `legacyAuth()` và phân loại cách dùng". Explore subagent đọc 60 file, trả về: "3 nhóm cách dùng, 45 file, danh sách theo nhóm".
- **Đề thi hỏi thế nào:** "context window cạn trong task nhiều pha / discovery quá dài" thì dùng Explore subagent. Bẫy: đọc hết trong phiên chính; tăng giới hạn context; `/clear` rồi bắt đầu lại (mất hết tiến độ).
- **(ngoài Exam Guide)** Explore là subagent dựng sẵn của Claude Code, chỉ đọc, tối ưu cho tìm kiếm.

#### Skills

**S3.4.1**
> Selecting plan mode for tasks with architectural implications (e.g., microservice restructuring, library migrations affecting 45+ files, choosing between integration approaches with different infrastructure requirements)

- **Ý nghĩa:** 3 ví dụ kinh điển cần plan mode: tái cấu trúc microservice; migrate thư viện ảnh hưởng 45+ file; chọn giữa các cách tích hợp có yêu cầu hạ tầng khác nhau (ví dụ webhook hay polling, queue hay gọi trực tiếp).
- **Vì sao:** cả ba đều có hệ quả kiến trúc, nhiều file, hoặc nhiều lựa chọn hợp lệ.
- **Ví dụ (practice bank Q87):** nâng thư viện auth v2 lên v3 có breaking changes (callback chuyển sang Promise, `User` đổi cấu trúc, ba method bị xóa), grep thấy 45 file import. Đáp án: "Enter plan mode to explore library usage across modules, map affected code paths, then create a migration strategy before implementing."
- **Đề thi hỏi thế nào:** các bẫy trong Q87:
  - (A) nâng version rồi sửa từng test fail, kiểu reactive;
  - (B) slash command áp lên từng file mà không khám phá trước;
  - (D) dán migration guide vào prompt rồi direct execution cho 45 file.

**S3.4.2**
> Selecting direct execution for well-understood changes with clear scope (e.g., a single-file bug fix with a clear stack trace, adding a date validation conditional)

- **Ý nghĩa:** tiêu chí là "well-understood" và "clear scope". Stack trace rõ ràng chỉ vào một chỗ là tín hiệu mạnh.
- **Vì sao:** khi đã biết cần sửa gì ở đâu, plan mode không thêm giá trị.
- **Ví dụ (practice bank Q68):** bug production, stack trace rõ chỉ vào một vùng của module `OrderProcessing`, dù bạn chưa từng làm module này. Đáp án: "Use direct execution to examine the stack trace, read the relevant code, and implement a fix once you identify the root cause."
- **Đề thi hỏi thế nào:** bẫy "chưa quen module nên vào plan mode khám phá kiến trúc". "Chưa quen module" **không đủ** lý do khi stack trace đã chỉ đúng chỗ. Bẫy "direct rồi chuyển plan" cũng sai.

**S3.4.3**
> Using the Explore subagent for verbose discovery phases to prevent context window exhaustion during multi-phase tasks

- **Ý nghĩa:** trong task nhiều pha (khám phá, thiết kế, thực thi, kiểm thử), giao pha khám phá dài dòng cho Explore subagent.
- **Vì sao:** giữ "ngân sách context" cho các pha sau. Pha sau cần không gian để chứa code đang sửa và kết quả test.
- **Ví dụ:** migrate logging sang structured logging trong 120 file. Pha 1: Explore subagent kiểm kê các pattern log. Pha 2: phiên chính lên kế hoạch dựa trên tóm tắt. Pha 3: thực thi.
- **Đề thi hỏi thế nào:** từ khóa "context window exhaustion", "multi-phase", "verbose discovery" dẫn tới Explore subagent. Liên kết Domain 5 TS 5.4.

**S3.4.4**
> Combining plan mode for investigation with direct execution for implementation (e.g., planning a library migration, then executing the planned approach)

- **Ý nghĩa:** plan mode và direct execution không loại trừ nhau. Mẫu chuẩn: **plan mode để điều tra và thiết kế, rồi direct execution để thực thi** kế hoạch đã duyệt.
- **Vì sao:** plan mode giảm rủi ro hướng đi; direct execution hiệu quả khi hướng đi đã rõ.
- **Ví dụ:** migrate thư viện: plan mode lập danh sách 45 file theo 3 nhóm thay đổi; duyệt; chuyển direct execution xử lý từng nhóm.
- **Đề thi hỏi thế nào:** đáp án đúng thường là "plan **trước**, execute **sau**". Thứ tự ngược ("direct trước để thu thập thông tin, rồi plan", Q68 phương án A) là bẫy.

#### Minh họa TS 3.4 (minh họa, không có trong Exam Guide)
```text
Có phải một thay đổi nhỏ, phạm vi rõ (1 file / 1 hàm / stack trace rõ)?
 ├─ CÓ  -> Direct execution
 └─ KHÔNG -> Có nhiều file / quyết định kiến trúc / nhiều phương án hợp lệ?
       ├─ CÓ -> Plan mode (khám phá + thiết kế) -> duyệt -> Direct execution theo plan
       │        └─ Discovery quá dài? -> giao cho Explore subagent, nhận tóm tắt
       └─ KHÔNG rõ -> đọc yêu cầu lại: độ phức tạp đã được nêu chưa? Nêu rồi thì plan NGAY
```
```bash
# (ngoài Exam Guide) bật plan mode khi khởi động
claude --permission-mode plan
# trong phiên: Shift+Tab để chuyển giữa các chế độ
```

**Tóm tắt TS 3.4:** Plan mode dùng cho thay đổi lớn, kiến trúc, nhiều phương án hoặc nhiều file (microservices, migration 45+ file, chọn cách tích hợp): khám phá an toàn, tránh làm lại. Direct execution dùng cho fix nhỏ, phạm vi rõ (stack trace rõ, một validation). Kết hợp plan rồi execute; discovery dài dòng thì giao cho Explore subagent để giữ context.

---

### TASK STATEMENT 3.5: Apply iterative refinement techniques for progressive improvement

#### Knowledge

**K3.5.1**
> Concrete input/output examples as the most effective way to communicate expected transformations when prose descriptions are interpreted inconsistently

- **Ý nghĩa:** khi mô tả bằng lời bị Claude hiểu mỗi lần một kiểu, cách hiệu quả nhất là **cho ví dụ đầu vào và đầu ra cụ thể**.
- **Vì sao:** văn xuôi mơ hồ ("chuẩn hóa tên", "format gọn") có nhiều cách hiểu. Ví dụ cụ thể loại bỏ sự mơ hồ vì nó **cho thấy** kết quả thay vì **mô tả**.
- **Ví dụ (Scenario 2):** "Chuẩn hóa số điện thoại" lúc ra `+84...`, lúc ra `0...`. Đưa ví dụ: `"0912 345 678"` thành `"+84912345678"`; `"(+84) 91-234-5678"` thành `"+84912345678"`.
- **Đề thi hỏi thế nào:** "prose description interpreted inconsistently" thì đáp án là I/O examples. Bẫy: viết thêm mô tả dài hơn, nhấn mạnh bằng chữ in hoa, đổi sang model lớn hơn.

**K3.5.2**
> Test-driven iteration: writing test suites first, then iterating by sharing test failures to guide progressive improvement

- **Ý nghĩa:** viết test trước (định nghĩa "đúng" là gì), cho Claude implement, chạy test, **đưa output test fail** cho Claude, lặp lại.
- **Vì sao:** test là đặc tả có thể **kiểm chứng tự động**. Thông báo fail cụ thể (expected X, got Y) là phản hồi chính xác hơn nhiều so với "nó vẫn sai".
- **Ví dụ:** viết 12 test cho hàm `parse_invoice()`, Claude implement, 9/12 pass, dán 3 failure, Claude sửa, 12/12.
- **Đề thi hỏi thế nào:** đúng là "write tests first, share failures". Bẫy: "nói với Claude là còn lỗi", "yêu cầu Claude tự kiểm tra lại", "viết test sau khi xong code".

**K3.5.3**
> The **interview pattern**: having Claude ask questions to surface considerations the developer may not have anticipated before implementing

- **Ý nghĩa:** trước khi code, yêu cầu Claude **đặt câu hỏi cho bạn** để làm lộ ra những điều bạn chưa nghĩ tới.
- **Vì sao:** ở domain lạ, bạn không biết mình đang thiếu gì. Claude có thể hỏi về các khía cạnh như invalidation, failure mode, concurrency, quy mô dữ liệu.
- **Ví dụ (Scenario 4):** "Tôi cần thêm caching cho `/products`. Trước khi implement, hãy phỏng vấn tôi về các yêu cầu." Claude hỏi: dữ liệu đổi bao lâu một lần? chấp nhận stale bao lâu? invalidate khi admin sửa giá thế nào? cache down thì fallback ra sao?
- **Đề thi hỏi thế nào:** "unfamiliar domain", "chưa rõ hết yêu cầu", "surface considerations" thì chọn interview pattern. Bẫy: implement ngay rồi sửa dần; tự viết spec thật dài khi bạn chưa biết điều mình chưa biết.

**K3.5.4**
> When to provide all issues in a single message (interacting problems) versus fixing them sequentially (independent problems)

- **Ý nghĩa:**
  - Các lỗi **tương tác** (sửa cái này ảnh hưởng cái kia): gom **tất cả vào một message** chi tiết để Claude giải quyết đồng thời.
  - Các lỗi **độc lập**: sửa **tuần tự**, kiểm tra sau mỗi bước.
- **Vì sao:** lỗi tương tác mà sửa tuần tự thì sửa A làm hỏng B, sửa B lại hỏng A, lặp mãi. Lỗi độc lập mà gom một lần thì khó cô lập nguyên nhân khi có gì hỏng.
- **Ví dụ (practice bank Q88):** báo cáo PDF có cột quá hẹp, ngày không format, page break sai; độ rộng cột ảnh hưởng cách hiển thị ngày, page break phụ thuộc chiều cao nội dung. Đáp án: "Provide all three issues in a single detailed message with exact specifications for each, allowing Claude to address them together in one update."
- **Đề thi hỏi thế nào:** bẫy trong Q88:
  - (B) sửa tuần tự từng lỗi, nghe "cẩn thận" nhưng sai vì các lỗi tương tác;
  - (A) làm lại từ đầu;
  - (D) chỉ đưa ví dụ báo cáo đúng mà không nêu lỗi kỹ thuật.
  Đọc kỹ đề có câu "these issues interact" hay "independent" không.

#### Skills

**S3.5.1**
> Providing 2-3 concrete input/output examples to clarify transformation requirements when natural language descriptions produce inconsistent results

- **Ý nghĩa:** con số chuẩn là **2–3 ví dụ**: đủ để thấy quy luật, gồm cả trường hợp khác biệt, mà không quá dài.
- **Vì sao:** một ví dụ dễ bị bắt chước máy móc; 2–3 ví dụ đa dạng giúp Claude khái quát hóa đúng.
- **Ví dụ:** chuyển log thô thành JSON:
  - `"2024-03-01 ERROR db timeout"` thành `{"date":"2024-03-01","level":"ERROR","msg":"db timeout"}`
  - `"2024-03-02 WARN  disk 91%"` thành `{"date":"2024-03-02","level":"WARN","msg":"disk 91%"}`
  - `"garbage line"` thành `null`
- **Đề thi hỏi thế nào:** đáp án có cụm "2-3 concrete input/output examples". Liên kết few-shot ở Domain 4 TS 4.2.

**S3.5.2**
> Writing test suites covering expected behavior, edge cases, and performance requirements before implementation, then iterating by sharing test failures

- **Ý nghĩa:** bộ test phải phủ **3 mặt**: hành vi mong đợi, edge cases, **yêu cầu hiệu năng**. Mặt thứ ba hay bị quên.
- **Vì sao:** không có test hiệu năng thì Claude có thể "đúng mà chậm" (ví dụ O(n²) trên 1 triệu dòng) mà không ai biết.
- **Ví dụ:** test `dedupe_customers()`: đúng với input thường; edge case gồm list rỗng, email khác hoa thường, Unicode; hiệu năng là 100k bản ghi dưới 2 giây.
- **Đề thi hỏi thế nào:** đáp án đầy đủ thường nhắc cả edge cases và performance. Phương án chỉ có "happy path tests" là chưa đủ.

**S3.5.3**
> Using the interview pattern to surface design considerations (e.g., cache invalidation strategies, failure modes) before implementing solutions in unfamiliar domains

- **Ý nghĩa:** áp dụng interview pattern có chủ đích. Hai ví dụ Exam Guide nêu: **cache invalidation strategies** và **failure modes**.
- **Vì sao:** đây là những quyết định thiết kế khó đảo ngược nếu sai từ đầu.
- **Ví dụ (practice bank Q104, ngữ cảnh caching `/products`):** cần thêm caching cho một endpoint. Hỏi trước về invalidation và hành vi khi cache lỗi rồi mới implement.
- **Đề thi hỏi thế nào:** từ khóa "unfamiliar domain" + "design considerations" dẫn tới interview pattern. Bẫy: "dùng plan mode để Claude giải thích code hiện tại rồi bạn đưa yêu cầu" (plan mode giúp hiểu **code**, còn interview giúp làm lộ **yêu cầu** chưa nghĩ tới). Hãy đọc kỹ đề đang thiếu cái gì.

**S3.5.4**
> Providing specific test cases with example input and expected output to fix edge case handling (e.g., null values in migration scripts)

- **Ý nghĩa:** để sửa một edge case cụ thể, đưa **test case cụ thể** gồm input và expected output, thay vì mô tả chung chung.
- **Vì sao:** "xử lý null cho đúng" có thể hiểu là bỏ qua, gán mặc định, hay báo lỗi. Test case cho câu trả lời duy nhất.
- **Ví dụ:** script migration `users_v1` sang `users_v2`: input `{"name": null, "email": "a@x.com"}`, expected `{"display_name": "a", "email": "a@x.com"}` (lấy phần trước @ khi name null).
- **Đề thi hỏi thế nào:** đúng là "provide specific test cases with example input and expected output". Bẫy: "nhắc Claude cẩn thận với null", "thêm try/except".

**S3.5.5**
> Addressing multiple interacting issues in a single detailed message when fixes interact, versus sequential iteration for independent issues

- **Ý nghĩa:** kỹ năng **phân loại** lỗi trước khi phản hồi: chúng có tương tác không?
- **Vì sao:** đã giải thích ở K3.5.4. Chiến lược đúng phụ thuộc vào cấu trúc phụ thuộc giữa các lỗi.
- **Ví dụ:** lỗi độc lập: typo trong tiêu đề, sai màu nút, thiếu log ở một hàm khác, nên sửa từng cái. Lỗi tương tác: layout, font size, page break, nên gom vào một message.
- **Đề thi hỏi thế nào:** Q88 (practice bank). Nếu đề nói rõ các lỗi độc lập thì đáp án là tuần tự.

#### Minh họa TS 3.5 (minh họa, không có trong Exam Guide)
```text
# Interview pattern
"Tôi cần thêm cache cho endpoint /products. ĐỪNG viết code vội.
 Hãy hỏi tôi 5-8 câu về: tần suất thay đổi dữ liệu, mức stale chấp nhận được,
 chiến lược invalidation, failure modes khi cache down, quy mô traffic."

# I/O examples (2-3 ví dụ)
"Chuyển đổi theo đúng các ví dụ sau:
 Input: '0912 345 678'        -> Output: '+84912345678'
 Input: '(+84) 91-234-5678'   -> Output: '+84912345678'
 Input: 'N/A'                 -> Output: null"

# Test-driven iteration
"Đây là output pytest, 3 test fail:
 FAILED test_null_name - expected display_name='a', got None
 FAILED test_perf_100k - took 9.4s, limit 2s
 ... Hãy sửa để pass, không sửa test."
```

**Tóm tắt TS 3.5:** Văn xuôi bị hiểu không nhất quán thì đưa 2–3 ví dụ I/O cụ thể. Viết test trước (hành vi, edge case, hiệu năng) và lặp bằng output fail. Domain lạ thì dùng interview pattern. Lỗi tương tác thì gom một message chi tiết; lỗi độc lập thì sửa tuần tự.

---

### TASK STATEMENT 3.6: Integrate Claude Code into CI/CD pipelines

#### Knowledge

**K3.6.1**
> The `-p` (or `--print`) flag for running Claude Code in non-interactive mode in automated pipelines

- **Ý nghĩa:** `claude -p "<prompt>"` xử lý prompt, in kết quả ra stdout rồi **thoát**, không chờ người dùng nhập.
- **Vì sao:** CI không có người ngồi gõ phím. Chạy `claude "..."` ở chế độ interactive thì job **treo** vô hạn.
- **Ví dụ (Sample Q10):** pipeline chạy `claude "Analyze this pull request for security issues"`, job treo vì đợi input. Sửa thành `claude -p "..."`.
- **Đề thi hỏi thế nào:** đúng là `-p` / `--print`. Bẫy: `CLAUDE_HEADLESS=true` (**không tồn tại**), `--batch` (**không tồn tại**), `< /dev/null` (mẹo Unix, không phải cách đúng với cú pháp của Claude Code).

**K3.6.2**
> `--output-format json` and `--json-schema` CLI flags for enforcing structured output in CI contexts

- **Ý nghĩa:** `--output-format json` cho output dạng JSON thay vì text tự do. `--json-schema` ép kết quả theo một JSON Schema bạn định nghĩa (ví dụ mảng findings gồm `file`, `line`, `severity`, `message`).
- **Vì sao:** bước tiếp theo của CI là **máy** đọc kết quả (đăng inline comment lên PR, fail build theo severity). Parse text tự do bằng regex thì giòn và dễ vỡ.
- **Ví dụ (Scenario 5):** `claude -p "Review diff" --output-format json --json-schema review.schema.json`, script đọc JSON rồi gọi API đăng comment đúng dòng.
- **Đề thi hỏi thế nào:** "machine-parseable", "inline PR comments" thì chọn `--output-format json` + `--json-schema`. Bẫy: "yêu cầu trong prompt là hãy trả JSON rồi regex parse", "parse markdown output".
- **(ngoài Exam Guide)** `--output-format` còn có `text` và `stream-json`. Với `--output-format json`, kết quả nằm trong một JSON "envelope" kèm metadata. Theo tài liệu hiện hành, khi có `--json-schema` thì dữ liệu đã kiểm theo schema nằm trong một field riêng của envelope. Hãy kiểm lại tài liệu phiên bản bạn dùng.

**K3.6.3**
> CLAUDE.md as the mechanism for providing project context (testing standards, fixture conventions, review criteria) to CI-invoked Claude Code

- **Ý nghĩa:** Claude Code chạy trong CI (với `-p`) **vẫn đọc CLAUDE.md của repo**. Đó là chỗ đặt testing standards, fixture conventions, review criteria.
- **Vì sao:** context của project được version-control, dùng chung cho dev local và CI. Không phải nhồi vào mỗi prompt của pipeline (dễ lệch giữa các job, khó review).
- **Ví dụ:** CLAUDE.md có mục "Review criteria: chỉ flag bug thật, security, vi phạm API contract; KHÔNG flag style đã có linter lo". Job review CI tự áp dụng.
- **Đề thi hỏi thế nào:** đúng là CLAUDE.md. Bẫy: lặp lại tiêu chuẩn trong từng lệnh pipeline; lưu trong biến môi trường CI; file cấu hình riêng không tồn tại.

**K3.6.4**
> Session context isolation: why the same Claude session that generated code is less effective at reviewing its own changes compared to an independent review instance

- **Ý nghĩa:** phiên đã **sinh ra** code mang theo toàn bộ lý lẽ và giả định lúc viết, nên khi tự review dễ "đồng ý với chính mình" và bỏ sót lỗi. Một instance **độc lập** (context mới, không thấy quá trình sinh code) review khách quan hơn.
- **Vì sao:** cùng context thì cùng điểm mù. Đây là thiên kiến xác nhận ở cấp context.
- **Ví dụ (Scenario 5):** job 1 (`claude -p`) sinh code fix. Job 2 là một `claude -p` **khác**, chỉ nhận diff + CLAUDE.md, làm review.
- **Đề thi hỏi thế nào:** "Có nên để cùng session tự review?" Không, dùng independent review instance. Bẫy: "yêu cầu cùng session review kỹ hơn", "thêm bước self-critique trong cùng session". Liên kết Domain 4 TS 4.6 (multi-pass, independent reviewer).

#### Skills

**S3.6.1**
> Running Claude Code in CI with the `-p` flag to prevent interactive input hangs

- **Ý nghĩa:** kỹ năng áp dụng: mọi lệnh `claude` trong pipeline đều phải có `-p`.
- **Vì sao:** tránh job treo, tốn phút CI, chặn merge.
- **Ví dụ:** `claude -p "Generate unit tests for changed files"`.
- **Đề thi hỏi thế nào:** Sample Q10. Ghi nhớ hai cơ chế giả mạo `CLAUDE_HEADLESS` và `--batch`.

**S3.6.2**
> Using `--output-format json` with `--json-schema` to produce machine-parseable structured findings for automated posting as inline PR comments

- **Ý nghĩa:** thiết kế schema findings phù hợp với API comment của nền tảng (file, line, body, severity), rồi tự động đăng.
- **Vì sao:** inline comment cần **vị trí chính xác**; text tự do không đảm bảo có trường `line`.
- **Ví dụ:** schema bắt buộc `file` (string), `line` (integer), `severity` (enum `critical|major|minor`), `message`, `suggestion`.
- **Đề thi hỏi thế nào:** đáp án đúng phải có **cả hai** flag (định dạng JSON + ràng buộc schema). Phương án chỉ có "ask for JSON in the prompt" yếu hơn.

**S3.6.3**
> Including prior review findings in context when re-running reviews after new commits, instructing Claude to report only new or still-unaddressed issues to avoid duplicate comments

- **Ý nghĩa:** khi PR có commit mới và review chạy lại, đưa **findings lần trước** vào context, yêu cầu chỉ báo **issue mới** hoặc **issue cũ chưa được xử lý**.
- **Vì sao:** review lại từ đầu sẽ đăng trùng comment, làm dev khó chịu, mất tin tưởng vào bot, và comment quan trọng bị chìm (Scenario 5 nhấn mạnh feedback phải actionable).
- **Ví dụ:** lần 1 có 5 findings. Dev push fix 3 cái. Lần 2: đưa 5 findings cũ + diff mới, kết quả là "2 issue cũ chưa xử lý + 1 issue mới do commit mới".
- **Đề thi hỏi thế nào:** đúng là "include prior findings; report only new/unaddressed". Bẫy: review lại từ đầu rồi dedupe bằng so khớp chuỗi; xóa toàn bộ comment cũ rồi đăng lại; chỉ review diff mới mà bỏ qua issue cũ chưa sửa.

**S3.6.4**
> Providing existing test files in context so test generation avoids suggesting duplicate scenarios already covered by the test suite

- **Ý nghĩa:** khi nhờ sinh test, đưa **file test hiện có** vào context để Claude biết cái gì đã được phủ.
- **Vì sao:** không thấy test hiện có thì Claude sẽ sinh lại kịch bản đã có, tạo low-value test.
- **Ví dụ:** sinh test cho `cart.ts`. Đưa kèm `cart.test.ts` hiện có (đã phủ thêm/xóa item) thì Claude tập trung vào coupon, tồn kho âm, làm tròn tiền.
- **Đề thi hỏi thế nào:** "generated tests duplicate existing coverage" thì đưa existing test files vào context. Bẫy: "lọc sau bằng coverage tool" (xử lý hậu quả, không phải nguyên nhân).

**S3.6.5**
> Documenting testing standards, valuable test criteria, and available fixtures in CLAUDE.md to improve test generation quality and reduce low-value test output

- **Ý nghĩa:** ghi trong CLAUDE.md: thế nào là test có giá trị, fixture nào có sẵn và dùng cho việc gì, ví dụ test tốt và test vô nghĩa.
- **Vì sao:** giảm low-value test **từ gốc** (lúc sinh) thay vì lọc sau.
- **Ví dụ (practice bank Q144, Q160):** 55% test sinh ra low-value (assert "không throw", trùng coverage, bỏ qua fixture). Đáp án: "Document testing standards in CLAUDE.md including valuable test criteria, available fixtures with intended use cases, and examples distinguishing meaningful behavioral tests from trivial assertions."
- **Đề thi hỏi thế nào:** bẫy trong Q144:
  - (A) chỉ chạy ở thư mục có chất lượng cao, né vấn đề;
  - (B) thêm một Claude call chấm điểm để lọc, tốn thêm và vẫn là hậu xử lý;
  - (C) lọc theo coverage, hậu xử lý và loại cả test hành vi có giá trị.
  Từ khóa "in the first place" dẫn tới CLAUDE.md.

#### Minh họa TS 3.6 (minh họa, không có trong Exam Guide)
```bash
# Review PR, output có cấu trúc để đăng inline comments
claude -p "Review the diff in pr.diff. Prior findings are in prior_findings.json.
Report ONLY new issues or prior issues still unaddressed." \
  --output-format json \
  --json-schema review.schema.json > findings.json

# Sinh test, có test hiện có làm context (tránh trùng)
claude -p "Generate tests for src/cart.ts. Existing tests: src/cart.test.ts.
Do not duplicate covered scenarios; follow testing standards in CLAUDE.md."
```
```json
{
  "type": "object",
  "properties": {
    "findings": {
      "type": "array",
      "items": {
        "type": "object",
        "properties": {
          "file": {"type": "string"},
          "line": {"type": "integer"},
          "severity": {"type": "string", "enum": ["critical", "major", "minor"]},
          "status": {"type": "string", "enum": ["new", "still_unaddressed"]},
          "message": {"type": "string"},
          "suggestion": {"type": "string"}
        },
        "required": ["file", "line", "severity", "status", "message"]
      }
    }
  },
  "required": ["findings"]
}
```
```markdown
<!-- CLAUDE.md : phần dành cho CI -->
## Testing standards
- Test có giá trị = kiểm HÀNH VI (input -> output/side effect), không assert "không throw"
- Fixtures: `fixtures/user.ts` (user hợp lệ), `fixtures/cart.ts` (giỏ có 3 item); KHÔNG tự mock DB
## Review criteria
- Flag: bug logic, security, vi phạm API contract. KHÔNG flag style (linter lo)
```
**(ngoài Exam Guide, practice bank Q159):** nếu dùng `--system-prompt` trong `-p` mà Claude ngừng dùng tool đọc file, hãy đổi sang `--append-system-prompt` để **thêm** hướng dẫn review mà không ghi đè system prompt mặc định.

**Tóm tắt TS 3.6:** CI phải dùng `-p` / `--print` (không phải `CLAUDE_HEADLESS` hay `--batch`). Output máy đọc được dùng `--output-format json` + `--json-schema`. Context của project (testing standards, fixtures, review criteria) đặt trong CLAUDE.md. Review bằng instance độc lập. Khi re-review thì đưa findings cũ vào, chỉ báo issue mới hoặc chưa xử lý. Khi sinh test thì đưa test hiện có vào context.

---

## PHẦN 3. SAMPLE QUESTIONS CHÍNH THỨC CỦA DOMAIN 3 (đầy đủ)

### Sample Q4 (Scenario: Code Generation with Claude Code), TS 3.2
**Question (nguyên văn):** You want to create a custom /review slash command that runs your team's standard code review checklist. This command should be available to every developer when they clone or pull the repository. Where should you create this command file?

*Dịch:* Bạn muốn tạo slash command `/review` chạy checklist review chuẩn của team. Lệnh này phải có sẵn cho mọi developer khi họ clone hoặc pull repo. Tạo file command ở đâu?

- **A. In the .claude/commands/ directory in the project repository** ✅
- B. In ~/.claude/commands/ in each developer's home directory
- C. In the CLAUDE.md file at the project root
- D. In a .claude/config.json file with a commands array

**Đáp án: A.**
- **A đúng:** project-scoped custom slash commands nằm trong `.claude/commands/` của repo. Chúng được version-control và tự động có sẵn cho mọi developer khi clone/pull.
- **B sai:** `~/.claude/commands/` dành cho lệnh **cá nhân**, không được chia sẻ qua version control.
- **C sai:** CLAUDE.md dùng cho **project instructions và context**, không phải để định nghĩa command.
- **D sai:** mô tả một cơ chế cấu hình **không tồn tại** trong Claude Code.
- **Nguyên tắc kiểm tra:** "chia sẻ qua VCS" dẫn tới thư mục trong repo; cảnh giác với cơ chế bịa.

### Sample Q5 (Scenario: Code Generation with Claude Code), TS 3.4
**Question (nguyên văn):** You've been assigned to restructure the team's monolithic application into microservices. This will involve changes across dozens of files and requires decisions about service boundaries and module dependencies. Which approach should you take?

*Dịch:* Bạn được giao tái cấu trúc ứng dụng monolith của team thành microservices. Việc này đụng tới hàng chục file và cần quyết định về service boundaries và module dependencies. Nên làm theo cách nào?

- **A. Enter plan mode to explore the codebase, understand dependencies, and design an implementation approach before making changes.** ✅
- B. Start with direct execution and make changes incrementally, letting the implementation reveal the natural service boundaries.
- C. Use direct execution with comprehensive upfront instructions detailing exactly how each service should be structured.
- D. Begin in direct execution mode and only switch to plan mode if you encounter unexpected complexity during implementation.

**Đáp án: A.**
- **A đúng:** plan mode được thiết kế cho task phức tạp có thay đổi quy mô lớn, nhiều phương án hợp lệ và quyết định kiến trúc, đúng những gì việc tách monolith đòi hỏi. Nó cho phép khám phá codebase an toàn và thiết kế trước khi cam kết thay đổi.
- **B sai:** rủi ro phải làm lại tốn kém khi dependency bị phát hiện muộn.
- **C sai:** giả định bạn đã biết cấu trúc đúng mà chưa khám phá code.
- **D sai:** bỏ qua việc độ phức tạp **đã được nêu trong yêu cầu**, không phải thứ "có thể xuất hiện sau".
- **Nguyên tắc kiểm tra:** độ phức tạp đã biết trước thì plan mode ngay từ đầu.

### Sample Q6 (Scenario: Code Generation with Claude Code), TS 3.3
**Question (nguyên văn):** Your codebase has distinct areas with different coding conventions: React components use functional style with hooks, API handlers use async/await with specific error handling, and database models follow a repository pattern. Test files are spread throughout the codebase alongside the code they test (e.g., Button.test.tsx next to Button.tsx), and you want all tests to follow the same conventions regardless of location. What's the most maintainable way to ensure Claude automatically applies the correct conventions when generating code?

*Dịch:* Codebase có nhiều khu vực với quy ước khác nhau: React component dùng functional + hooks; API handler dùng async/await với cách xử lý lỗi riêng; database model theo repository pattern. File test nằm rải rác cạnh code chúng test (`Button.test.tsx` cạnh `Button.tsx`), và bạn muốn mọi test theo cùng quy ước bất kể vị trí. Cách nào **dễ bảo trì nhất** để Claude **tự động** áp đúng quy ước khi sinh code?

- **A. Create rule files in .claude/rules/ with YAML frontmatter specifying glob patterns to conditionally apply conventions based on file paths** ✅
- B. Consolidate all conventions in the root CLAUDE.md file under headers for each area, relying on Claude to infer which section applies
- C. Create skills in .claude/skills/ for each code type that include the relevant conventions in their SKILL.md files
- D. Place a separate CLAUDE.md file in each subdirectory containing that area's specific conventions

**Đáp án: A.**
- **A đúng:** `.claude/rules/` với glob pattern (ví dụ `**/*.test.tsx`) áp quy ước tự động theo đường dẫn file, bất kể thư mục. Điều này thiết yếu cho file test nằm rải rác.
- **B sai:** dựa vào **suy luận** thay vì khớp tường minh, nên không đáng tin.
- **C sai:** skill cần gọi thủ công hoặc phụ thuộc việc Claude chọn nạp, trái với yêu cầu áp dụng **"automatic"** và tất định theo đường dẫn.
- **D sai:** khó xử lý file rải rác nhiều thư mục vì CLAUDE.md **directory-bound**.
- **Nguyên tắc kiểm tra:** "automatically" + "regardless of location" dẫn tới path-scoped rules.

### Sample Q10 (Scenario: Claude Code for Continuous Integration), TS 3.6
**Question (nguyên văn):** Your pipeline script runs `claude "Analyze this pull request for security issues"` but the job hangs indefinitely. Logs indicate Claude Code is waiting for interactive input. What's the correct approach to run Claude Code in an automated pipeline?

*Dịch:* Script pipeline chạy `claude "Analyze this pull request for security issues"` nhưng job treo vô hạn. Log cho thấy Claude Code đang chờ input tương tác. Cách đúng để chạy Claude Code trong pipeline tự động là gì?

- **A. Add the -p flag: `claude -p "Analyze this pull request for security issues"`** ✅
- B. Set the environment variable `CLAUDE_HEADLESS=true` before running the command
- C. Redirect stdin from /dev/null: `claude "Analyze this pull request for security issues" < /dev/null`
- D. Add the --batch flag: `claude --batch "Analyze this pull request for security issues"`

**Đáp án: A.**
- **A đúng:** `-p` (hoặc `--print`) là cách **được tài liệu hóa** để chạy Claude Code non-interactive: xử lý prompt, in kết quả ra stdout, thoát mà không chờ input. Đúng thứ CI/CD cần.
- **B sai:** `CLAUDE_HEADLESS` là tính năng **không tồn tại**.
- **C sai:** mẹo Unix, không giải quyết đúng theo cú pháp lệnh của Claude Code.
- **D sai:** `--batch` là flag **không tồn tại**. Đừng nhầm với Message Batches API ở Domain 4.
- **Nguyên tắc kiểm tra:** biết flag thật; loại các flag hoặc biến môi trường "nghe hợp lý".

---

## PHẦN 4. PREPARATION EXERCISES LIÊN QUAN

### 4.1. Exercise 2: Configure Claude Code for a Team Development Workflow (Domains reinforced: 3, 2)
**Objective (nguyên văn):** Practice configuring CLAUDE.md hierarchies, custom slash commands, path-specific rules, and MCP server integration for a multi-developer project.

| Bước | Nội dung (theo Exam Guide) | Dạy điều gì | Cần kiểm chứng | TS |
|---|---|---|---|---|
| 1 | Create a project-level CLAUDE.md with universal coding standards and testing conventions. Verify that instructions placed at the project level are consistently applied across all team members. | Chuẩn chung phải ở project-level để mọi người nhận; phân biệt với user-level | Hai người (hoặc hai tài khoản/máy) cùng clone repo đều thấy Claude theo chuẩn; `/memory` liệt kê file `CLAUDE.md` của project. Thử đặt một chuẩn vào `~/.claude/CLAUDE.md` để thấy người kia không nhận được | 3.1 |
| 2 | Create `.claude/rules/` files with YAML frontmatter glob patterns for different code areas (e.g., `paths: ["src/api/**/*"]` for API conventions, `paths: ["**/*.test.*"]` for testing conventions). Test that rules load only when editing matching files. | Nạp có điều kiện theo path; glob theo khu vực và theo loại file | Sửa `src/api/users.ts` thì rule API có hiệu lực, rule testing thì không. Sửa `src/ui/Button.test.tsx` thì rule testing có hiệu lực. Sửa file không khớp thì không rule nào nạp | 3.3, 3.1 |
| 3 | Create a project-scoped skill in `.claude/skills/` with `context: fork` and `allowed-tools` restrictions. Verify the skill runs in isolation without polluting the main conversation context. | Cấu hình skill: cô lập context, giới hạn tool | Sau khi chạy skill, phiên chính chỉ có tóm tắt, không có hàng loạt output đọc file. Skill không dùng được tool ngoài danh sách | 3.2 |
| 4 | Configure an MCP server in `.mcp.json` with environment variable expansion for credentials. Add a personal experimental MCP server in `~/.claude.json` and verify both are available simultaneously. | Scope project vs user cho MCP; không commit secret (dùng env var expansion) | Cả hai server cùng xuất hiện trong phiên; `.mcp.json` trong repo không chứa secret thật | **Domain 2 TS 2.4** (cùng tư duy scope với TS 3.1/3.2) |
| 5 | Test plan mode versus direct execution on tasks of varying complexity: a single-file bug fix, a multi-file library migration, and a new feature with multiple valid implementation approaches. Observe when plan mode provides value. | Trực giác chọn chế độ | Bug một file: direct nhanh hơn, plan là thừa. Migration nhiều file: plan phát hiện dependency trước khi sửa. Feature nhiều phương án: plan giúp so sánh và chọn | 3.4 |

**"How to Prepare" (section 7), mục liên quan:** *"Configure Claude Code for a real project: set up CLAUDE.md with a configuration hierarchy, create path-specific rules in .claude/rules/, build custom skills with frontmatter options (context: fork, allowed-tools), and integrate at least one MCP server."*

### 4.2. Các bước của exercise khác có liên hệ (Exam Guide KHÔNG xếp chúng vào Domain 3; đây là liên hệ khái niệm)

| Exercise / bước | Nội dung (theo Exam Guide) | Liên hệ với Domain 3 | Domain chính thức |
|---|---|---|---|
| Ex 1, bước 4 | Implement a programmatic hook that intercepts tool calls to enforce a business rule... | Bài học "tất định thắng xác suất": khi CLAUDE.md hay rule (hướng dẫn) không đủ, dùng hook hoặc permissions (practice bank Q103, Q166) | 1, 2, 5 |
| Ex 3, bước 3 | Add few-shot examples demonstrating extraction from documents with varied formats... | Cùng nguyên lý với K3.5.1/S3.5.1: ví dụ cụ thể thắng mô tả bằng lời | 4, 5 |
| Ex 4, bước 1 | Coordinator's allowedTools includes "Task"; each subagent receives findings directly in its prompt rather than relying on automatic context inheritance | Cùng tinh thần với `allowed-tools` (giới hạn tool) và cô lập context (subagent không tự thừa hưởng context, tương tự `context: fork` / Explore subagent) | 1, 2, 5 |

### 4.3. Hands-on trong repo
`/run/media/duytt26/New Volume/Stuff/CCDF-A/labs/13_claude_code_config/` hiện có:
- `CLAUDE.md`: CLAUDE.md của team (commit vào git), minh họa project-level (TS 3.1).
- `CLAUDE.local.md`: ghi chú cá nhân, được `.gitignore`, minh họa hướng dẫn cá nhân không chia sẻ (ngoài Exam Guide; cùng tư duy với user-level). Dùng `/memory` để xem file nào được nạp (S3.1.4).
- `.claude/settings.json`: `permissions.deny` cho `Read(./.env)` + PreToolUse hook `block_dangerous.py` chặn lệnh Bash nguy hiểm, minh họa cơ chế tất định (ngoài Exam Guide cho Domain 3; hook là Domain 1).
- Lab **chưa có** `.claude/rules/`, `.claude/commands/`, `.claude/skills/`. Bạn có thể tự bổ sung để làm đủ bước 2–3 của Exercise 2.

---

## PHẦN 5. APPENDIX ITEMS THUỘC DOMAIN 3 (section 17)

### 5.1. Technologies and Concepts that might appear (các dòng liên quan)
| Mục Appendix | Nội dung | TS liên quan |
|---|---|---|
| **Claude Code** | CLAUDE.md hierarchy (user/project/directory), `.claude/rules/` with YAML path-scoping, `.claude/commands/`, `.claude/skills/` with SKILL.md frontmatter (context: fork, allowed-tools, argument-hint), plan mode, direct execution, `/memory`, `/compact`, `--resume`, fork_session, Explore subagent | 3.1, 3.2, 3.3, 3.4. `/compact` liên quan Domain 5; `--resume`, fork_session liên quan Domain 1 TS 1.7 |
| **Claude Code CLI** | `-p` / `--print`, `--output-format json`, `--json-schema` | 3.6 |
| **Built-in tools** | Read, Write, Edit, Bash, Grep, Glob | 3.2 (`allowed-tools`), 3.4 (Explore dùng Grep/Glob/Read) |
| **Session management** | resumption, fork_session, named sessions, **session context isolation** | 3.6 (independent reviewer), Domain 1 |
| **Few-shot prompting** | ambiguous scenarios, format demonstration, generalization | 3.5 (I/O examples), Domain 4 |
| **Context window management** | token budgets, progressive summarization, lost-in-the-middle, context extraction, scratchpad files | 3.2 (`context: fork`), 3.3 (giảm token), 3.4 (Explore), Domain 5 |
| **MCP** | `.mcp.json`, env var expansion | Exercise 2 bước 4, Domain 2 |

### 5.2. In-scope topics thuộc Domain 3
| Topic | Domain |
|---|---|
| CLAUDE.md configuration (hierarchy, @import, `.claude/rules/` globs) | 3 |
| Custom commands and skills (scope, context: fork, allowed-tools, argument-hint) | 3 |
| Plan mode vs direct execution | 3 |
| Iterative refinement (I/O examples, TDD iteration, interview pattern) | 3 |

### 5.3. Out-of-scope cần biết để loại đáp án
Theo Exam Guide, các chủ đề sau sẽ không xuất hiện: detailed language/framework implementation (ngoài phần cấu hình tool và schema); API authentication, billing; OAuth, key rotation; cloud-provider configs (AWS, GCP, Azure); rate limiting, quotas, pricing calculations; token counting / tokenization; prompt caching implementation details. Hệ quả: câu hỏi CI sẽ **không** đòi cú pháp GitHub Actions hay GitLab CI cụ thể, mà hỏi đúng flag hoặc cơ chế của Claude Code.

---

## PHẦN 6. BẢNG DECISION RULES & EXAM TRAPS ĐẦY ĐỦ

| Khi đề nói về... | Chọn | Phương án sai thường gặp | Nguồn |
|---|---|---|---|
| Thành viên mới không nhận được hướng dẫn | Hướng dẫn đang ở user-level `~/.claude/CLAUDE.md`; **chuyển lên project-level** | Cài lại, chỉnh prompt, nhấn mạnh IMPORTANT, bảo dev tự copy | TS 3.1 |
| Không rõ file memory nào được nạp / hành vi khác nhau giữa các session | **`/memory`** | Đoán; thêm ví dụ vào CLAUDE.md khi chưa xác minh | TS 3.1; practice Q120 |
| CLAUDE.md quá lớn, khó bảo trì | **Tách thành `.claude/rules/*.md`** theo chủ đề | Thêm header; viết dài hơn | TS 3.1 |
| Mỗi package cần một tập con chuẩn, dựa vào hiểu biết của maintainer | **`@import` có chọn lọc trong CLAUDE.md của từng package** | Gộp tất cả vào một file rồi import ở mọi nơi; "ignore X khi..." trong root | TS 3.1; practice Q90 |
| Quy ước cho file nằm rải rác nhiều thư mục (test) | **`.claude/rules/` + `paths:` glob** (`**/*.test.tsx`) | Subdirectory CLAUDE.md (directory-bound); root CLAUDE.md + header (suy luận); skill (thủ công) | TS 3.3; Sample Q6 |
| Quy ước cho một cây thư mục, cần giảm token | **Path rule `paths: ["terraform/**/*"]`** | Root CLAUDE.md luôn nạp; `@import` (vẫn luôn nạp); header | TS 3.3; practice Q138 |
| Command dùng chung cho team | **`.claude/commands/`** trong repo | `~/.claude/commands/`; CLAUDE.md; `.claude/config.json` (không tồn tại) | TS 3.2; Sample Q4 |
| Workflow nhiều bước, cả team gọi bằng `/tên`, cần đồng bộ | **`.claude/skills/<tên>/SKILL.md`** commit vào git | Root CLAUDE.md; `~/.claude/skills/` từng máy; `skillOverrides` trong settings.json (bịa) | TS 3.2; practice Q148 |
| Muốn chỉnh skill của team cho riêng mình | **Bản cá nhân trong `~/.claude/skills/` với TÊN KHÁC** | Sửa skill chung; bản cá nhân cùng tên | TS 3.2 |
| Skill có output dài dòng hoặc mang tính khám phá (brainstorm) | **`context: fork`** | Chạy inline; `/compact` sau; `allowed-tools` (sai cơ chế) | TS 3.2 |
| Skill không được làm hành động phá hủy | **`allowed-tools`** | Câu cảnh báo trong prompt/SKILL.md body | TS 3.2 |
| Skill cần tham số, dev hay quên | **`argument-hint`** | Để thất bại âm thầm; ghi chú trong CLAUDE.md | TS 3.2 |
| Chuẩn phổ quát luôn đúng vs workflow theo tác vụ | **CLAUDE.md = luôn nạp; skill/command = on-demand** | Checklist review trong CLAUDE.md; coding style trong skill | TS 3.2; practice Q167 |
| Kiến trúc, nhiều file (45+), nhiều phương án hợp lệ | **Plan mode**, rồi direct execution để thực thi | Direct "rồi xem"; chỉ chuyển plan khi gặp phức tạp; dán guide rồi direct | TS 3.4; Sample Q5; practice Q87 |
| Fix một file có stack trace rõ / thêm một validation | **Direct execution** | Plan mode (overhead); extended thinking; "chưa quen module nên plan" | TS 3.4; practice Q68, Q102 |
| Discovery dài dòng làm đầy context, task nhiều pha | **Explore subagent** (trả tóm tắt) | Đọc hết trong phiên chính; `/clear` | TS 3.4 |
| Văn xuôi bị hiểu không nhất quán | **2–3 ví dụ I/O cụ thể** | Thêm văn xuôi; in hoa nhấn mạnh | TS 3.5 |
| Làm ở domain lạ, chưa rõ yêu cầu | **Interview pattern**: để Claude hỏi trước | Implement ngay; tự viết spec dài | TS 3.5 |
| Lặp tới khi đúng | **Test trước (hành vi + edge + hiệu năng), đưa test failures** | "Vẫn lỗi đấy"; viết test sau | TS 3.5 |
| Edge case cụ thể (null trong migration) | **Test case cụ thể có input và expected output** | "Cẩn thận với null" | TS 3.5 |
| Nhiều lỗi cùng lúc | **Tương tác: gom một message chi tiết; độc lập: sửa tuần tự** | Làm ngược lại; làm lại từ đầu | TS 3.5; practice Q88 |
| CI job treo vì chờ input | **`-p` / `--print`** | `CLAUDE_HEADLESS` (không tồn tại), `--batch` (không tồn tại), `< /dev/null` | TS 3.6; Sample Q10 |
| Findings CI máy đọc được để đăng inline PR comment | **`--output-format json` + `--json-schema`** | Parse text tự do; chỉ dặn "trả JSON" trong prompt | TS 3.6 |
| Context của project cho CI (testing standards, fixtures, review criteria) | **CLAUDE.md** | Lặp lại trong mọi prompt pipeline; env var | TS 3.6 |
| Re-review sau commit mới | **Đưa findings cũ vào; chỉ báo issue mới hoặc chưa xử lý** | Review lại từ đầu (comment trùng) | TS 3.6 |
| Test sinh ra trùng test hiện có | **Đưa file test hiện có vào context** + ghi tiêu chí test có giá trị trong CLAUDE.md | "Sinh thêm test"; lọc sau bằng coverage | TS 3.6 |
| Giảm low-value test "ngay từ đầu" | **CLAUDE.md: testing standards, tiêu chí test có giá trị, fixtures, ví dụ tốt/xấu** | Bước chấm điểm thứ hai; lọc coverage; giới hạn thư mục | TS 3.6; practice Q144, Q160 |
| Session vừa sinh code có nên tự review? | **Không: dùng instance review độc lập** (session context isolation) | Self-review trong cùng session | TS 3.6 |
| (ngoài Exam Guide) Yêu cầu phải tuyệt đối (cấm sửa thư mục, luôn chạy formatter) | **permissions.deny / hook** (tất định); sở thích mềm giữ trong CLAUDE.md | Path rule hay CLAUDE.md "mạnh tay hơn" | practice Q103, Q166 (Domain 1) |

### Meta rules để chọn đáp án
1. **Cơ chế không tồn tại thì loại ngay.** Exam Guide nói thẳng D của Q4 (`.claude/config.json` + commands array) và B, D của Q10 (`CLAUDE_HEADLESS`, `--batch`) là không tồn tại. Practice bank thêm `skillOverrides`. Nhớ danh sách cơ chế **thật**: `CLAUDE.md`, `.claude/CLAUDE.md`, `~/.claude/CLAUDE.md`, `@import`, `.claude/rules/` + `paths`, `.claude/commands/`, `.claude/skills/<n>/SKILL.md` + `context: fork` / `allowed-tools` / `argument-hint`, `/memory`, `/compact`, plan mode, Explore subagent, `-p`/`--print`, `--output-format json`, `--json-schema`, `--resume`.
2. **Chia sẻ thì nằm trong repo; cá nhân thì nằm trong `~` (và đặt tên khác).**
3. **Tường minh thắng suy luận.** "Relying on Claude to infer" (Q6 B) luôn yếu hơn khớp glob tường minh.
4. **Tự động thắng thủ công** khi đề nói "automatically" (Q6 C: skill cần gọi thủ công).
5. **Luôn nạp, có điều kiện, hay on-demand?** Chuẩn phổ quát đặt trong CLAUDE.md; quy ước theo path đặt trong rules + `paths`; workflow theo tác vụ đặt trong skill/command.
6. **Độ phức tạp đã nêu trong đề thì plan ngay** (Q5 D). Thay đổi nhỏ, phạm vi rõ thì đừng over-engineer (Q102).
7. **Sửa từ gốc thay vì lọc hậu quả** (Q144: CLAUDE.md thay vì lọc sau).
8. **Output dài dòng hoặc thiên kiến thì cô lập**: `context: fork`, Explore subagent, independent reviewer.
9. **Văn xuôi mơ hồ thì cho thấy bằng ví dụ hoặc test.**
10. **Đọc từ khóa trong đề:** "clone or pull" chỉ tới project scope; "regardless of location" chỉ tới glob; "dozens of files / architectural" chỉ tới plan mode; "clear stack trace / single function" chỉ tới direct; "hangs waiting for input" chỉ tới `-p`; "inline PR comments" chỉ tới JSON + schema; "interact" chỉ tới một message; "unfamiliar domain" chỉ tới interview; "in the first place" chỉ tới CLAUDE.md.

---

## PHẦN 7. LIÊN KẾT CROSS-DOMAIN

| Chủ đề Domain 3 | Liên kết | Ghi chú |
|---|---|---|
| Independent review instance (K3.6.4), re-review | **Domain 4 TS 4.6** (multi-pass review, independent reviewer); Sample Q12 (per-file + integration pass) | Hỏi về kiến trúc review thì sang Domain 4 |
| Review criteria trong CLAUDE.md, giảm false positive | **Domain 4 TS 4.1** (explicit criteria) | Scenario 5 yêu cầu "minimize false positives" |
| 2–3 ví dụ I/O (TS 3.5) | **Domain 4 TS 4.2** (few-shot prompting) | Cùng nguyên lý "show, don't tell" |
| `--output-format json` / `--json-schema` | **Domain 4** (structured output, JSON Schema) | Domain 4 dùng tool_use + schema ở cấp API |
| Explore subagent, `context: fork`, `/compact`, scratchpad | **Domain 5 TS 5.4** (context trong khám phá codebase lớn) | Ngân sách context, lost-in-the-middle |
| `.mcp.json` vs `~/.claude.json`, env var expansion | **Domain 2 TS 2.4** | Exercise 2 bước 4; cùng tư duy project vs user scope |
| `--resume`, fork_session, named sessions | **Domain 1 TS 1.7** | Có trong dòng "Claude Code" của Appendix |
| `allowed-tools` (skill) vs `allowedTools` (Agent SDK, "Task") | **Domain 1** (subagent spawning, Exercise 4) | Cùng nguyên lý least privilege |
| Hook / permissions để ép buộc tất định | **Domain 1** (hooks, programmatic enforcement; Sample Q1) | Hướng dẫn trong CLAUDE.md/rules mang tính xác suất |
| Message Batches API (đừng nhầm với "`--batch`") | **Domain 4** (Sample Q11) | `--batch` không phải flag của Claude Code |

Câu hỏi hỗn hợp: phần cấu hình, flag và chế độ làm việc do Domain 3 trả lời. Phần kiến trúc review hoặc prompt nên hỏi agent **Domain 4**. Phần quản lý context nên hỏi agent **Domain 5**. Phần MCP config nên hỏi agent **Domain 2**. Phần hook, session, subagent nên hỏi agent **Domain 1**.

---

## PHẦN 8. CHECKLIST TỰ HỌC

### TS 3.1
- [ ] Kể được 3 tầng CLAUDE.md và đường dẫn chính xác (`~/.claude/CLAUDE.md`; `CLAUDE.md` hoặc `.claude/CLAUDE.md`; CLAUDE.md thư mục con).
- [ ] Giải thích được vì sao user-level không đến được đồng đội.
- [ ] Chẩn đoán được "người mới không nhận hướng dẫn".
- [ ] Viết được `@import` có chọn lọc theo package; phân biệt được khi nào dùng @import và khi nào dùng path rule.
- [ ] Tách được CLAUDE.md lớn thành `.claude/rules/testing.md`, `api-conventions.md`, `deployment.md`.
- [ ] Dùng `/memory` làm bước chẩn đoán đầu tiên.

### TS 3.2
- [ ] Phân biệt `.claude/commands/` (team) và `~/.claude/commands/` (cá nhân).
- [ ] Viết được SKILL.md có `context: fork`, `allowed-tools`, `argument-hint` và nói được mỗi key dùng để làm gì.
- [ ] Nêu được hai loại skill nên fork (verbose, exploratory).
- [ ] Biết tạo biến thể cá nhân trong `~/.claude/skills/` với tên khác.
- [ ] Phân loại được nội dung nào vào CLAUDE.md, nội dung nào vào skill.
- [ ] Nhận diện được cơ chế bịa: `.claude/config.json` commands array, `skillOverrides`.

### TS 3.3
- [ ] Viết đúng frontmatter `paths: ["terraform/**/*"]`, `paths: ["**/*.test.tsx"]`.
- [ ] Giải thích được lợi ích token và nhiễu của việc nạp có điều kiện.
- [ ] Giải thích được vì sao CLAUDE.md thư mục con không phù hợp cho file test rải rác (directory-bound).
- [ ] Phân biệt @import (luôn nạp), path rule (có điều kiện), skill (gọi thủ công).

### TS 3.4
- [ ] Nêu được 4 tín hiệu cần plan mode và 3 ví dụ (microservices, migration 45+ file, chọn cách tích hợp).
- [ ] Nêu được 2 ví dụ direct execution (bug một file có stack trace rõ, thêm date validation).
- [ ] Giải thích được vì sao "direct trước, gặp phức tạp mới plan" là sai khi độ phức tạp đã được nêu.
- [ ] Biết dùng Explore subagent cho discovery dài dòng.
- [ ] Mô tả được mẫu kết hợp plan rồi direct.

### TS 3.5
- [ ] Viết được 2–3 ví dụ I/O cho một phép biến đổi.
- [ ] Viết test trước, có cả edge case và yêu cầu hiệu năng; lặp bằng output fail.
- [ ] Viết được prompt interview pattern (cache invalidation, failure modes).
- [ ] Sửa edge case bằng test case cụ thể (null trong migration).
- [ ] Quyết định đúng giữa gom một message (lỗi tương tác) và tuần tự (lỗi độc lập).

### TS 3.6
- [ ] Nhớ `-p` / `--print`; loại `CLAUDE_HEADLESS`, `--batch`, `< /dev/null`.
- [ ] Viết được lệnh `claude -p ... --output-format json --json-schema schema.json` và một schema findings.
- [ ] Biết CLAUDE.md là nơi đặt context cho CI.
- [ ] Giải thích được session context isolation và vì sao cần independent reviewer.
- [ ] Thiết kế được re-review chỉ báo issue mới hoặc chưa xử lý.
- [ ] Biết đưa file test hiện có vào context và ghi testing standards trong CLAUDE.md.

### Luyện tập
1. **Sample Q4, Q5, Q6, Q10**: tự làm lại rồi giải thích **từng** phương án sai.
2. **Practice bank** (`/run/media/duytt26/New Volume/Stuff/CCDF-A/labs/claude_study/ccar-f/CCAR-F_Questions_and_Answers.txt`, đáp án nằm trong `[ ]`). Các câu sát Domain 3:
   - TS 3.1: Q90 (@import), Q120 (/memory)
   - TS 3.2: Q148 (skill project), Q167 (/review command vs CLAUDE.md)
   - TS 3.3: Q138 (terraform path rule)
   - TS 3.4: Q68 (direct với stack trace), Q87 (migration 45 file), Q102 (date validation)
   - TS 3.5: Q88 (lỗi tương tác), Q89 (@references cho task một lần), Q104 (caching)
   - TS 3.6: Q144, Q160 (testing standards trong CLAUDE.md), Q159 (`--append-system-prompt`, ngoài Exam Guide)
   - Liên domain: Q103, Q166 (hook/permissions)

   Muốn tìm thêm thì Grep các từ khóa `CLAUDE.md`, `.claude/rules`, `SKILL.md`, `context: fork`, `plan mode`, `-p`, `--output-format`.
3. **Hands-on:** làm đủ 5 bước của Exercise 2 (bảng ở Phần 4), bắt đầu từ `/run/media/duytt26/New Volume/Stuff/CCDF-A/labs/13_claude_code_config/`. Thêm `.claude/rules/testing.md` có `paths`, một `.claude/commands/review.md`, một skill có `context: fork` + `allowed-tools`, rồi dùng `/memory` để quan sát.
4. **Tự kiểm tra nhanh:** che cột "Chọn" trong bảng Phần 6, đọc cột trái rồi tự trả lời.

---

Nguồn tôi đã đọc:
- Exam Guide PDF (`/run/media/duytt26/New Volume/Stuff/CCDF-A/labs/claude_study/ccar-f/Claude_Certified_Architect_-_Foundations_Exam_Guide.pdf`), trang 23–35, để đối chiếu nguyên văn Exercise 1–4 và Sample Q4, Q5, Q6, Q10.
- Section 17 của `/run/media/duytt26/New Volume/Stuff/CCDF-A/.claude/skills/ccar-f-guide/references/exam-overview.md`.
- Practice bank `/run/media/duytt26/New Volume/Stuff/CCDF-A/labs/claude_study/ccar-f/CCAR-F_Questions_and_Answers.txt`.
- Lab `/run/media/duytt26/New Volume/Stuff/CCDF-A/labs/13_claude_code_config/` (CLAUDE.md, CLAUDE.local.md, .claude/settings.json).