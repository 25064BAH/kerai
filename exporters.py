from __future__ import annotations

import re
from html import escape
from pathlib import Path

from docx import Document
from docx.shared import Pt
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill
from pptx import Presentation
from pptx.util import Inches, Pt as PptPt
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.units import cm
from reportlab.platypus import Paragraph, Preformatted, SimpleDocTemplate, Spacer


def _safe_stem(title: str) -> str:
    cleaned = re.sub(r"[^a-zA-Z0-9_-]+", "_", (title or "cours").strip())
    return cleaned.strip("_")[:50] or "cours"


def _split_blocks(content: str) -> list[tuple[str, str]]:
    """Découpe le texte en blocs ('code' ou 'text') pour garder la mise en forme."""
    blocks: list[tuple[str, str]] = []
    parts = re.split(r"(```[\s\S]*?```)", content or "")
    for part in parts:
        if not part.strip():
            continue
        if part.startswith("```") and part.endswith("```"):
            lines = part.splitlines()
            code_body = "\n".join(lines[1:-1]) if len(lines) > 2 else part.strip("`")
            blocks.append(("code", code_body.strip("\n")))
        else:
            for para in re.split(r"\n\s*\n", part.strip()):
                if para.strip():
                    blocks.append(("text", para.strip()))
    return blocks or [("text", "")]


def export_docx(title: str, content: str, out_dir: Path, base_name: str) -> Path:
    path = out_dir / f"{_safe_stem(base_name)}.docx"
    doc = Document()
    doc.add_heading(title or "Cours AI Code Tutor", level=1)

    for kind, body in _split_blocks(content):
        if kind == "code":
            p = doc.add_paragraph()
            run = p.add_run(body)
            run.font.name = "Consolas"
            run.font.size = Pt(9.5)
        else:
            p = doc.add_paragraph(body)
            p.paragraph_format.space_after = Pt(6)

    doc.save(path)
    return path


def export_xlsx(title: str, content: str, out_dir: Path, base_name: str) -> Path:
    path = out_dir / f"{_safe_stem(base_name)}.xlsx"
    wb = Workbook()

    # Onglet 1 : Contenu structuré
    ws_cours = wb.active
    ws_cours.title = "Cours"
    ws_cours.append(["Type", "Contenu"])

    header_fill = PatternFill("solid", fgColor="1E293B")
    header_font = Font(color="FFFFFF", bold=True)
    for cell in ws_cours[1]:
        cell.fill = header_fill
        cell.font = header_font

    blocks = _split_blocks(content)
    for idx, (kind, body) in enumerate(blocks, start=2):
        ws_cours.append(["Code" if kind == "code" else "Explication", body])
        ws_cours.cell(row=idx, column=2).alignment = ws_cours.cell(row=idx, column=2).alignment.copy(
            wrap_text=True, vertical="top"
        )

    ws_cours.column_dimensions["A"].width = 18
    ws_cours.column_dimensions["B"].width = 95

    # Onglet 2 : Fiche de suivi
    ws_plan = wb.create_sheet("Suivi")
    ws_plan.append(["Titre", title or "Cours AI Code Tutor"])
    ws_plan.append(["Blocs générés", len(blocks)])
    ws_plan.append(["Statut", "À réviser"])
    ws_plan.column_dimensions["A"].width = 22
    ws_plan.column_dimensions["B"].width = 50

    wb.save(path)
    return path


def export_pptx(title: str, content: str, out_dir: Path, base_name: str) -> Path:
    path = out_dir / f"{_safe_stem(base_name)}.pptx"
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)

    # Slide de titre
    title_slide = prs.slides.add_slide(prs.slide_layouts[0])
    title_slide.shapes.title.text = title or "Cours AI Code Tutor"
    title_slide.placeholders[1].text = "Support généré automatiquement"

    blocks = _split_blocks(content)
    # Regroupe par paquets de 3 blocs max par diapositive
    for slide_idx in range(0, len(blocks), 3):
        chunk = blocks[slide_idx : slide_idx + 3]
        slide = prs.slides.add_slide(prs.slide_layouts[1])
        slide.shapes.title.text = f"{title or 'Cours'} — Partie {slide_idx // 3 + 1}"
        tf = slide.placeholders[1].text_frame
        tf.clear()

        for i, (kind, body) in enumerate(chunk):
            p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
            prefix = "[CODE] " if kind == "code" else ""
            p.text = f"{prefix}{body[:700]}"
            p.font.size = PptPt(14 if kind == "code" else 18)

    prs.save(path)
    return path


def export_pdf(title: str, content: str, out_dir: Path, base_name: str) -> Path:
    path = out_dir / f"{_safe_stem(base_name)}.pdf"
    styles = getSampleStyleSheet()
    story = [
        Paragraph(escape(title or "Cours AI Code Tutor"), styles["Title"]),
        Spacer(1, 0.4 * cm),
    ]

    for kind, body in _split_blocks(content):
        if kind == "code":
            story.append(Preformatted(body, styles["Code"]))
        else:
            escaped = (
                body.replace("&", "&amp;")
                .replace("<", "&lt;")
                .replace(">", "&gt;")
                .replace("\n", "<br/>")
            )
            story.append(Paragraph(escaped, styles["BodyText"]))
        story.append(Spacer(1, 0.3 * cm))

    doc = SimpleDocTemplate(str(path), pagesize=A4, leftMargin=2 * cm, rightMargin=2 * cm)
    doc.build(story)
    return path


def generate_export(fmt: str, title: str, content: str, out_dir: Path, base_name: str) -> Path:
    out_dir.mkdir(parents=True, exist_ok=True)
    fmt = (fmt or "").lower().strip()

    if fmt == "docx":
        return export_docx(title, content, out_dir, base_name)
    if fmt == "xlsx":
        return export_xlsx(title, content, out_dir, base_name)
    if fmt == "pptx":
        return export_pptx(title, content, out_dir, base_name)
    if fmt == "pdf":
        return export_pdf(title, content, out_dir, base_name)
    raise ValueError(f"Format non supporté : {fmt}")