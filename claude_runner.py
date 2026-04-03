import subprocess
import json
import re


def _build_prompt(doc_text: str, checklist_items: list[dict]) -> str:
    checklist_lines = "\n".join(
        f"{i+1}. [{item['category']}]: {item['checklist_text']}"
        for i, item in enumerate(checklist_items)
    )
    return f"""Kiểm tra bài viết sau theo từng checklist item bên dưới.

Yêu cầu:
- Trả về KẾT QUẢ dưới dạng JSON array duy nhất, KHÔNG có bất kỳ text nào khác.
- Mỗi item trong array tương ứng với 1 checklist item (theo đúng thứ tự).
- Nếu có nhiều lỗi cho 1 checklist item, liệt kê tất cả trong trường "error", mỗi lỗi trên 1 dòng riêng.
- Tổng số item trong JSON array phải bằng đúng {len(checklist_items)}.

Format JSON:
[
  {{"checklist": "tên checklist item", "ok": true, "error": ""}},
  {{"checklist": "tên checklist item", "ok": false, "error": "mô tả lỗi cụ thể (vị trí, nội dung sai)"}}
]

CHECKLIST ({len(checklist_items)} items):
{checklist_lines}

NỘI DUNG BÀI VIẾT:
{doc_text}"""


def _extract_json(text: str) -> list[dict]:
    # Thử parse trực tiếp trước
    text = text.strip()
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        pass

    # Tìm JSON array trong text
    match = re.search(r"\[[\s\S]*\]", text)
    if match:
        return json.loads(match.group(0))

    raise ValueError(f"Không tìm thấy JSON array hợp lệ trong output:\n{text[:500]}")


def check_article(doc_text: str, checklist_items: list[dict]) -> list[dict]:
    prompt = _build_prompt(doc_text, checklist_items)

    for attempt in range(2):
        try:
            result = subprocess.run(
                ["claude", "-p", prompt],
                capture_output=True,
                text=True,
                timeout=180,
                stdin=subprocess.DEVNULL,
            )
            if result.returncode != 0:
                raise RuntimeError(
                    f"claude CLI lỗi (exit {result.returncode})\n"
                    f"STDERR: {result.stderr[:500]}\n"
                    f"STDOUT: {result.stdout[:500]}"
                )

            parsed = _extract_json(result.stdout)

            if len(parsed) != len(checklist_items):
                raise ValueError(
                    f"JSON trả về {len(parsed)} item, cần {len(checklist_items)} item"
                )
            return parsed

        except (ValueError, RuntimeError) as e:
            if attempt == 0:
                print(f"  [WARN] Lần 1 thất bại: {e}. Thử lại...")
            else:
                raise
