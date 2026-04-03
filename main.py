import argparse
import sys

import config
import google_auth
import google_sheets
import google_docs
import claude_runner


def format_cell(result_item: dict) -> str:
    if result_item.get("ok"):
        return "✅"
    error = result_item.get("error", "").strip()
    if not error:
        return "❌"
    lines = [f"❌ {line.strip()}" for line in error.splitlines() if line.strip()]
    return "\n".join(lines)


def run(sheet1_id: str, sheet2_id: str, limit: int = 0):
    print("[START] Khởi động vnpay-content-checker...")

    sheets_svc = google_auth.get_sheets_service()
    docs_svc = google_auth.get_docs_service()

    # 1. Đọc checklist
    checklist = google_sheets.read_checklist(sheets_svc, sheet2_id)
    print(f"[INFO] Đọc được {len(checklist)} checklist items")

    # 2. Đọc danh sách bài viết
    articles = google_sheets.read_articles(sheets_svc, sheet1_id)
    print(f"[INFO] Đọc được {len(articles)} bài viết có link")

    # 3. Setup tab output
    google_sheets.get_or_create_output_sheet(sheets_svc, sheet2_id)

    # 4. Đọc header hiện tại → phát hiện checklist mới
    current_headers = google_sheets.get_existing_headers(sheets_svc, sheet2_id)

    if not current_headers:
        # Tab mới hoàn toàn → ghi header
        google_sheets.write_header(sheets_svc, sheet2_id, checklist)
        current_headers = google_sheets.FIXED_HEADERS + [item["checklist_text"] for item in checklist] + ["Tổng lỗi"]
    else:
        # Phát hiện checklist item mới chưa có trong header
        current_headers = google_sheets.add_new_checklist_columns(sheets_svc, sheet2_id, current_headers, checklist)

    # 5. Lấy các link đã check (để skip)
    existing_links = google_sheets.get_existing_links(sheets_svc, sheet2_id)
    print(f"[INFO] {len(existing_links)} bài đã có kết quả → sẽ skip")

    # 6. Lấy thứ tự checklist columns từ header
    checklist_header_cols = [h for h in current_headers if h not in google_sheets.FIXED_HEADERS and h != "Tổng lỗi"]

    checked = 0
    skipped = 0
    errors = 0

    for article in articles:
        if limit and checked >= limit:
            print(f"[INFO] Đã đạt giới hạn {limit} bài, dừng lại.")
            break
        link = article["link"]

        if link in existing_links:
            print(f"  [SKIP] {article['keyword']} — đã check")
            skipped += 1
            continue

        print(f"  [CHECK] {article['keyword']} ({link})")

        try:
            doc_id = google_docs.extract_doc_id(link)
            doc_text = google_docs.fetch_doc_content(docs_svc, doc_id)
        except Exception as e:
            print(f"  [ERROR] Không đọc được Google Doc: {e}")
            errors += 1
            continue

        try:
            results = claude_runner.check_article(doc_text, checklist)
        except Exception as e:
            print(f"  [ERROR] Claude check thất bại: {e}")
            errors += 1
            continue

        # Map kết quả theo thứ tự header
        result_map = {r["checklist"]: r for r in results}
        checklist_cells = []
        total_errors = 0
        for col_name in checklist_header_cols:
            r = result_map.get(col_name)
            if r is None:
                # Tìm theo checklist item name gần nhất (fallback)
                r = next((x for x in results if x["checklist"] in col_name or col_name in x["checklist"]), None)
            if r:
                cell = format_cell(r)
                if not r.get("ok"):
                    total_errors += 1
            else:
                cell = "—"
            checklist_cells.append(cell)

        row = [
            article["stt"],
            article["keyword"],
            article["nv_deadline"],
            link,
        ] + checklist_cells + [total_errors]

        google_sheets.append_result_row(sheets_svc, sheet2_id, row)
        print(f"  [DONE] {article['keyword']} — {total_errors} lỗi")
        checked += 1

    print(f"\n[DONE] Hoàn tất: {checked} bài đã check, {skipped} bài skip, {errors} lỗi")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="VNPay Content Checker")
    parser.add_argument("--sheet1-id", default=config.SHEET1_ID, help="Sheet ID chứa danh sách bài viết")
    parser.add_argument("--sheet2-id", default=config.SHEET2_ID, help="Sheet ID chứa checklist và output")
    parser.add_argument("--limit", type=int, default=0, help="Chỉ check tối đa N bài (0 = không giới hạn)")
    args = parser.parse_args()

    if not args.sheet1_id or not args.sheet2_id:
        print("[ERROR] Thiếu SHEET1_ID hoặc SHEET2_ID. Thêm vào .env hoặc dùng --sheet1-id / --sheet2-id")
        sys.exit(1)

    run(args.sheet1_id, args.sheet2_id, args.limit)
