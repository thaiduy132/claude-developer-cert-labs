# Claude Certified Developer – Foundations (CCDV-F): tài liệu và lab

| File | Nội dung |
|---|---|
| [CCDV-F_Study_Guide.md](CCDV-F_Study_Guide.md) | Tài liệu ôn tập 8 domain |
| [Domain2_Practice.md](Domain2_Practice.md) | 40 câu luyện tập Domain 2 (Applications and Integration), có đáp án |
| [labs/LAB_GUIDE.md](labs/LAB_GUIDE.md) | 13 bài lab Python thực hành từng bước |
| [labs/claude_study/ccar-f/domain_notes/](labs/claude_study/ccar-f/domain_notes/README.md) | Kiến thức CCAR-F chi tiết cho 5 domain (giải thích từng bullet, sample question, exercise, bẫy đề) |
| [.claude/skills/ccar-f-guide/](.claude/skills/ccar-f-guide/SKILL.md) | Skill `/ccar-f-guide`: hỏi đáp CCAR-F Exam Guide, mỗi domain do một subagent `ccar-f-domain-N` trong [.claude/agents/](.claude/agents/) phụ trách |

## Chạy lab

```bash
cd labs
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env   # rồi dán API key vào .env
python 01_first_call.py
```
