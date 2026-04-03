# DECISIONS.md — Quyết định thiết kế

Ghi lại lý do đằng sau các quyết định kỹ thuật quan trọng trong project.

---

## [2026-04-02] Chọn Python thay vì Node.js

**Quyết định:** Dùng Python 3.11+

**Lý do:**
- Anthropic SDK Python trưởng thành hơn, nhiều ví dụ hơn
- Thư viện Google API (`google-api-python-client`) đầy đủ và ổn định
- Team quen với Python hơn cho automation scripts

---

## [2026-04-02] Dùng OAuth2 Refresh Token thay vì Service Account

**Quyết định:** Xác thực Google bằng OAuth2 Refresh Token (lưu trong `.env`)

**Lý do:**
- Google Docs thuộc sở hữu cá nhân, không phải Workspace domain → Service Account không truy cập được trừ khi được share riêng từng file
- Refresh Token cho phép truy cập tất cả Docs/Sheets mà tài khoản có quyền

**Đánh đổi:** Token có thể hết hạn nếu không dùng 6 tháng → cần quy trình refresh.

---

## [2026-04-02] Cấu trúc module theo loại checker

**Quyết định:** Mỗi loại kiểm tra là một module riêng trong `checkers/`

**Lý do:**
- Dễ bật/tắt từng loại check mà không ảnh hưởng phần còn lại
- Dễ viết test riêng cho từng checker
- Checklist có thể thay đổi theo thời gian → cô lập thay đổi

---

## [2026-04-02] Dùng Claude `claude-sonnet-4-6` cho content check

**Quyết định:** Model mặc định là `claude-sonnet-4-6`

**Lý do:**
- Cân bằng tốt giữa chất lượng và chi phí cho task phân tích nội dung
- Đủ mạnh để hiểu ngữ cảnh tiếng Việt và yêu cầu SEO

**Xem xét lại nếu:** Chi phí API quá cao → thử `claude-haiku-4-5` cho các check đơn giản.

---
