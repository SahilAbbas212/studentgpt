from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile

from fastapi import APIRouter, HTTPException, UploadFile

from app.services.parser_service import parse_docx, parse_pdf, parse_pptx

router = APIRouter()
LIMIT = 10 * 1024 * 1024
PARSERS = {
    ".pdf": parse_pdf,
    ".docx": parse_docx,
    ".pptx": parse_pptx,
    ".txt": lambda path: path.read_text(encoding="utf-8-sig"),
}


@router.post("/")
def upload_file(file: UploadFile):
    suffix = Path(file.filename or "").suffix.lower()
    if suffix not in PARSERS:
        raise HTTPException(415, "Choose a PDF, DOCX, PPTX or UTF-8 text file.")
    data = file.file.read(LIMIT + 1)
    if len(data) > LIMIT:
        raise HTTPException(413, "Files must be 10 MB or smaller.")
    try:
        with TemporaryDirectory() as folder:
            path = Path(folder) / ("document" + suffix)
            path.write_bytes(data)
            if suffix in (".docx", ".pptx"):
                with ZipFile(path) as archive:
                    if (
                        len(archive.infolist()) > 2000
                        or sum(i.file_size for i in archive.infolist()) > 5 * LIMIT
                    ):
                        raise HTTPException(413, "Document expands beyond safe limits.")
            if suffix == ".pdf" and not data.startswith(b"%PDF-"):
                raise ValueError
            text = PARSERS[suffix](path).strip()
    except HTTPException:
        raise
    except Exception:
        raise HTTPException(
            400, "Cannot read document. Check the format and remove encryption."
        ) from None
    if not text or "\x00" in text:
        raise HTTPException(400, "No readable text. Scans require OCR first.")
    return {
        "filename": Path(file.filename).name,
        "text": text[:5000],
        "truncated": len(text) > 5000,
    }
