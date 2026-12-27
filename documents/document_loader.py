"""Extrait le texte réel des fichiers joints, en mémoire (rien n'est écrit sur le disque)."""
import io
import zipfile
from pathlib import PurePosixPath

PLAIN = {".txt", ".md", ".csv", ".json", ".py", ".js", ".ts", ".c", ".h", ".cpp", ".java",
         ".php", ".html", ".css", ".sql", ".xml", ".yml", ".log"}
OFFICE = {".pdf", ".docx", ".xlsx", ".pptx"}
MAX_UNPACKED = 5_000_000


def _ext(name):
    return PurePosixPath(name).suffix.lower()


def read_one(name: str, data: bytes) -> str:
    ext, stream = _ext(name), io.BytesIO(data)
    if ext in PLAIN:
        if b"\0" in data:
            raise ValueError("fichier binaire")
        return data.decode("utf-8", errors="replace")
    if ext == ".pdf":
        from pypdf import PdfReader
        return "\n".join(p.extract_text() or "" for p in PdfReader(stream).pages[:150])
    if ext in {".docx", ".xlsx", ".pptx"}:
        with zipfile.ZipFile(stream) as z:
            if sum(i.file_size for i in z.infolist()) > 30_000_000:
                raise ValueError("document trop volumineux")
        stream.seek(0)
    if ext == ".docx":
        from docx import Document
        doc = Document(stream)
        rows = [" | ".join(c.text for c in r.cells) for t in doc.tables for r in t.rows]
        return "\n".join([p.text for p in doc.paragraphs] + rows)
    if ext == ".xlsx":
        from openpyxl import load_workbook
        wb = load_workbook(stream, read_only=True, data_only=True)
        out = []
        for ws in wb:
            out.append(f"# {ws.title}")
            for row in ws.iter_rows(max_row=500, values_only=True):
                out.append(" | ".join("" if v is None else str(v) for v in row))
        return "\n".join(out)
    if ext == ".pptx":
        from pptx import Presentation
        return "\n".join(s.text for slide in Presentation(stream).slides
                         for s in slide.shapes if s.has_text_frame)
    raise ValueError("format non pris en charge")


def load(name: str, data: bytes) -> list[tuple[str, str]]:
    """Retourne [(nom, texte)] ; un ZIP donne une entrée par fichier lisible."""
    if _ext(name) != ".zip":
        return [(name, read_one(name, data))]
    out, size = [], 0
    with zipfile.ZipFile(io.BytesIO(data)) as z:
        for info in z.infolist()[:100]:
            if info.is_dir() or _ext(info.filename) not in PLAIN | OFFICE:
                continue
            size += info.file_size
            if size > MAX_UNPACKED:
                raise ValueError("archive trop volumineuse")
            out.append((info.filename, read_one(info.filename, z.read(info))))
    if not out:
        raise ValueError("aucun fichier lisible dans l'archive")
    return out
