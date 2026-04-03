import re


def extract_doc_id(url: str) -> str:
    match = re.search(r"/document/d/([a-zA-Z0-9_-]+)", url)
    if not match:
        raise ValueError(f"Không tìm thấy Doc ID trong URL: {url}")
    return match.group(1)


def fetch_doc_content(service, doc_id: str) -> str:
    doc = service.documents().get(documentId=doc_id).execute()
    paragraphs = []
    for element in doc.get("body", {}).get("content", []):
        paragraph = element.get("paragraph")
        if not paragraph:
            continue
        text = ""
        for run in paragraph.get("elements", []):
            text_run = run.get("textRun")
            if text_run:
                text += text_run.get("content", "")
        line = text.rstrip("\n")
        if line:
            paragraphs.append(line)
    return "\n".join(paragraphs)
