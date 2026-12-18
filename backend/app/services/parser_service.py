import pymupdf
from docx import Document
from pptx import Presentation


def parse_pdf(path):
    text = ""

    with pymupdf.open(path) as doc:
        if doc.needs_pass or doc.page_count > 500:
            raise ValueError
        for page in doc:
            text += page.get_text()
            if len(text.strip()) > 5000:
                break
    return text


def parse_docx(path):
    doc = Document(path)

    return "\n".join([p.text for p in doc.paragraphs])


def parse_pptx(path):
    prs = Presentation(path)

    text = ""

    for slide in prs.slides:
        for shape in slide.shapes:
            if hasattr(shape, "text"):
                text += shape.text + "\n"

    return text
