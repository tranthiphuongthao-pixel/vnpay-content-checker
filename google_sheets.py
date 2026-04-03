import config

OUTPUT_TAB = config.OUTPUT_TAB
FIXED_HEADERS = ["STT", "Từ khóa", "NV-Deadline", "Link"]


def read_checklist(service, sheet2_id: str) -> list[dict]:
    range_ = f"'{config.SHEET2_CHECKLIST_TAB}'!A:B"
    result = service.spreadsheets().values().get(
        spreadsheetId=sheet2_id, range=range_
    ).execute()
    rows = result.get("values", [])
    items = []
    for row in rows[1:]:  # bỏ header
        if len(row) < 2 or not row[0].strip() or not row[1].strip():
            continue
        items.append({"category": row[0].strip(), "checklist_text": row[1].strip()})
    return items


def read_articles(service, sheet1_id: str) -> list[dict]:
    range_ = f"'{config.SHEET1_TAB}'!A:L"
    result = service.spreadsheets().values().get(
        spreadsheetId=sheet1_id, range=range_
    ).execute()
    rows = result.get("values", [])
    articles = []
    stt = 1
    for row in rows[1:]:  # bỏ header
        # Cột B=index 1, K=index 10, L=index 11
        keyword = row[1].strip() if len(row) > 1 else ""
        nv_deadline = row[10].strip() if len(row) > 10 else ""
        link = row[11].strip() if len(row) > 11 else ""
        if not link:
            continue
        articles.append({
            "stt": stt,
            "keyword": keyword,
            "nv_deadline": nv_deadline,
            "link": link,
        })
        stt += 1
    return articles


def get_or_create_output_sheet(service, sheet2_id: str):
    spreadsheet = service.spreadsheets().get(spreadsheetId=sheet2_id).execute()
    existing = [s["properties"]["title"] for s in spreadsheet["sheets"]]
    if OUTPUT_TAB not in existing:
        body = {"requests": [{"addSheet": {"properties": {"title": OUTPUT_TAB}}}]}
        service.spreadsheets().batchUpdate(spreadsheetId=sheet2_id, body=body).execute()
        print(f"[INFO] Đã tạo tab '{OUTPUT_TAB}'")
    else:
        print(f"[INFO] Tab '{OUTPUT_TAB}' đã tồn tại")


def get_existing_headers(service, sheet2_id: str) -> list[str]:
    range_ = f"'{OUTPUT_TAB}'!1:1"
    result = service.spreadsheets().values().get(
        spreadsheetId=sheet2_id, range=range_
    ).execute()
    rows = result.get("values", [])
    return rows[0] if rows else []


def get_existing_links(service, sheet2_id: str) -> set[str]:
    range_ = f"'{OUTPUT_TAB}'!A:D"
    result = service.spreadsheets().values().get(
        spreadsheetId=sheet2_id, range=range_
    ).execute()
    rows = result.get("values", [])
    links = set()
    for row in rows[1:]:
        if len(row) >= 4 and row[3].strip():
            links.add(row[3].strip())
    return links


def write_header(service, sheet2_id: str, checklist_items: list[dict]):
    checklist_cols = [item["checklist_text"] for item in checklist_items]
    header = FIXED_HEADERS + checklist_cols + ["Tổng lỗi"]
    body = {"values": [header]}
    service.spreadsheets().values().update(
        spreadsheetId=sheet2_id,
        range=f"'{OUTPUT_TAB}'!A1",
        valueInputOption="RAW",
        body=body,
    ).execute()
    print(f"[INFO] Đã ghi header ({len(header)} cột)")


def append_result_row(service, sheet2_id: str, row_data: list):
    body = {"values": [row_data]}
    service.spreadsheets().values().append(
        spreadsheetId=sheet2_id,
        range=f"'{OUTPUT_TAB}'!A1",
        valueInputOption="RAW",
        insertDataOption="INSERT_ROWS",
        body=body,
    ).execute()


def add_new_checklist_columns(service, sheet2_id: str, current_headers: list[str], new_items: list[dict]):
    new_cols = [item["checklist_text"] for item in new_items if item["checklist_text"] not in current_headers]
    if not new_cols:
        return current_headers

    # Xóa cột "Tổng lỗi" cuối, thêm cột mới, thêm lại "Tổng lỗi"
    headers_without_total = [h for h in current_headers if h != "Tổng lỗi"]
    new_headers = headers_without_total + new_cols + ["Tổng lỗi"]

    body = {"values": [new_headers]}
    service.spreadsheets().values().update(
        spreadsheetId=sheet2_id,
        range=f"'{OUTPUT_TAB}'!A1",
        valueInputOption="RAW",
        body=body,
    ).execute()
    print(f"[INFO] Thêm {len(new_cols)} cột checklist mới: {new_cols}")
    return new_headers
