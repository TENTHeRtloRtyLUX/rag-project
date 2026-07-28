from pathlib import Path
import bs4
from pypdf import PdfReader

SUPPORTED_EXTENSIIONS = {".md", ".txt", ".html", ".pdf"}

def load_markdown(path):
    text = path.read_text(encoding="utf-8")
    # Best guess of title being first line, otherwise use filename
    title = path.stem
    for line in text.splitlines():
        if line.startswith("# "):
            title = line[2:]
            break

    return {"text": text, "source": str(path), "title": title, "format": "markdown", "page_number": None,}

def load_text(path):
    text = path.read_text(encoding="utf-8")
    # Best guess of title being first line, otherwise use filename
    first_line = text.splitlines()[0].strip() if text.strip() else path.stem
    return {"text": text, "source": str(path), "title": first_line, "format": "text", "page_number": None,}

def load_html(path):
    raw_html = path.read_text(encoding="utf-8")
    soup = bs4.BeautifulSoup(raw_html, "html.parser")

    title_tag = soup.find("title")
    title = title_tag.get_text() if title_tag else path.stem

    context_node = soup.find(class_="doc-content") or soup.body or soup
    text = context_node.get_text(separator="\n", strip=True)

    return {"text": text, "source": str(path), "title": title, "format": "html", "page_number": None,}

def load_pdf(path):
    reader = PdfReader(str(path))
    pages = []
    for i, page in enumerate(reader.pages):
        pages.append({
            "text": page.extract_text() or "",
            "source": str(path),
            "title": path.stem,
            "format": "pdf",
            "page_number": i + 1,
        })
    return pages

def load_document(filepath):
    path = Path(filepath)
    ext = path.suffix.lower()

    if ext == ".md":
        return [load_markdown(path)]
    elif ext == ".txt":
        return [load_text(path)]
    elif ext == ".html":
        return [load_html(path)]
    elif ext == ".pdf":
        return load_pdf(path)
    else:
        raise ValueError(f"Unsupported file extension: {ext}")

def load_directory(dirpath):
    all_docs = []
    for path in sorted(Path(dirpath).iterdir()):
        if path.suffix.lower() in SUPPORTED_EXTENSIIONS:
            all_docs.extend(load_document(str(path)))
    return all_docs

if __name__ == "__main__":
    docs = load_directory("../data/raw")
    for d in docs:
        print(f"Title: {d['title']}, Format: {d['format']}, Source: {d['source']}, Page: {d.get('page_number')}")
