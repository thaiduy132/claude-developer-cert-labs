# Claude Certified Developer – Foundations (CCDV-F): tài liệu và lab

| File | Nội dung |
|---|---|
| [CCDV-F_Study_Guide.md](CCDV-F_Study_Guide.md) | Tài liệu ôn tập 8 domain |
| [Domain2_Practice.md](Domain2_Practice.md) | 40 câu luyện tập Domain 2 (Applications and Integration), có đáp án |
| [labs/LAB_GUIDE.md](labs/LAB_GUIDE.md) | 13 bài lab Python thực hành từng bước |

## Chạy lab

```bash
cd labs
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env   # rồi dán API key vào .env
python 01_first_call.py
```
