# CLAUDE.md — Context cho Claude Code

## Mục đích project
AI agent tự động kiểm tra chất lượng bài viết trong Google Docs dựa trên checklist từ Google Sheets, dùng cho nội dung của **Seongon** (domain: seongon.com).

## Luồng hoạt động chính
1. Đọc danh sách URL Google Docs từ Google Sheets (tab "Input")
2. Lấy nội dung từng bài viết qua Google Docs API
3. Chạy checklist kiểm tra (SEO, thương hiệu, nội dung, định dạng)
4. Ghi kết quả vào Google Sheets (tab "Output") và/hoặc comment thẳng vào Google Doc

## Stack kỹ thuật
- **Ngôn ngữ:** Python 3.11+
- **AI:** Claude API (Anthropic) — model `claude-sonnet-4-6`
- **Google APIs:** Google Docs API, Google Sheets API (OAuth2)
- **SEO data:** DataForSEO API
- **Env vars:** xem `.env` (không commit file này)

## Biến môi trường cần thiết
| Biến | Mô tả |
|------|-------|
| `ANTHROPIC_API_KEY` | API key Claude |
| `GOOGLE_CLIENT_ID` | OAuth2 client ID |
| `GOOGLE_CLIENT_SECRET` | OAuth2 client secret |
| `GOOGLE_REFRESH_TOKEN` | Token duy trì phiên Google |
| `DATA_FOR_SEO_API_KEY` | API key DataForSEO |
| `DOMAIN` | Domain kiểm tra (seongon.com) |
| `BRAND` | Tên thương hiệu (seongon) |
| `LOCATION` | Mã vị trí DataForSEO (2704 = Việt Nam) |
| `LANGUAGE` | Ngôn ngữ (vi) |

## Quy ước code
- Mỗi bước trong checklist là một function riêng biệt, dễ bật/tắt
- Ghi log rõ ràng cho từng bài viết được kiểm tra
- Xử lý lỗi: nếu một bài lỗi thì bỏ qua và tiếp tục bài tiếp theo, không dừng toàn bộ

## File quan trọng
- `DECISIONS.md` — lý do chọn kỹ thuật, các quyết định thiết kế
- `.env` — credentials (không commit, xem `.gitignore`)
