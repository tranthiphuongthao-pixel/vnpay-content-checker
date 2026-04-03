# vnpay-content-checker

AI agent tự động kiểm tra chất lượng bài viết Google Docs theo checklist từ Google Sheets.

## Tính năng

- Đọc danh sách bài viết (Google Docs URL) từ Google Sheets
- Kiểm tra nội dung theo checklist: SEO, thương hiệu, định dạng, internal link
- Dùng Claude AI để đánh giá chất lượng nội dung
- Ghi kết quả kiểm tra trở lại Google Sheets

## Cài đặt

```bash
# 1. Clone repo
git clone <repo-url>
cd vnpay-content-checker

# 2. Tạo virtual environment
python -m venv venv
source venv/bin/activate  # Mac/Linux
# venv\Scripts\activate   # Windows

# 3. Cài dependencies
pip install -r requirements.txt

# 4. Cấu hình .env
cp .env.example .env
# Điền các giá trị vào .env
```

## Cấu hình

Tạo file `.env` với các biến sau (xem `.env.example`):

```
ANTHROPIC_API_KEY=...
GOOGLE_CLIENT_ID=...
GOOGLE_CLIENT_SECRET=...
GOOGLE_REFRESH_TOKEN=...
DATA_FOR_SEO_API_KEY=...
DOMAIN=seongon.com
BRAND=seongon
LOCATION=2704
LANGUAGE=vi
```

## Sử dụng

```bash
python main.py --sheet-id <GOOGLE_SHEET_ID>
```

## Cấu trúc project

```
vnpay-content-checker/
├── main.py              # Entry point
├── checkers/            # Các module kiểm tra
│   ├── seo.py           # Kiểm tra SEO (title, meta, keyword)
│   ├── brand.py         # Kiểm tra thương hiệu (tên, logo, tone)
│   ├── content.py       # Kiểm tra nội dung (Claude AI)
│   └── format.py        # Kiểm tra định dạng (heading, image)
├── integrations/        # Kết nối API bên ngoài
│   ├── google_docs.py
│   ├── google_sheets.py
│   └── dataforseo.py
├── requirements.txt
├── .env                 # Credentials (không commit)
├── CLAUDE.md
└── DECISIONS.md
```
