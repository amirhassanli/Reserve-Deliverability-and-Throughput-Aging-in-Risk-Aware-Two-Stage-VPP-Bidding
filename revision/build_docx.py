#!/usr/bin/env python3
"""Build the revised manuscript DOCX and PDF with an IEEE-like layout.

The markdown draft is converted with Pandoc using paper/ieee_reference.docx,
then post-processed: 0.9-inch margins, 8-pt references with a hanging
indent, and figures scaled to the text width.  Page count is measured by Word.
"""
from __future__ import annotations

import re
import shutil
import subprocess
import sys
from copy import deepcopy
from pathlib import Path

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_ALIGN_VERTICAL, WD_TABLE_ALIGNMENT
from docx.shared import Inches, Pt

ROOT = Path(__file__).resolve().parents[1]
PAPER = ROOT / "paper"
BUILD = ROOT / "revision" / "build"
BUILD.mkdir(parents=True, exist_ok=True)


def prepare_markdown() -> Path:
    body = (PAPER / "REVISED_MANUSCRIPT.md").read_text(encoding="utf-8")
    refs = (PAPER / "references_block.md").read_text(encoding="utf-8")
    body = body.replace("\\(", "$").replace("\\)", "$")
    body = re.sub(r"\\tag\{([^}]*)\}", r"\\qquad (\1)", body)
    body = re.sub(r"(?m)^---\s*$", "", body)
    # Keep figure captions in their own paragraph, not on the image line.
    body = re.sub(
        r"(?m)^(!\[[^\]]*\]\([^)]*\))[ \t]*\r?\n(\*\*Fig\.)",
        r"\1\n\n\2",
        body,
    )
    # Put the table caption on a new line below the TABLE label.
    body = re.sub(r"(?m)^\*\*(TABLE [IVX]+)\*\*[ \t]*$", r"**\1**  ", body)
    full = body.rstrip() + "\n\n---\n\n" + refs
    out = BUILD / "manuscript_full.md"
    out.write_text(full, encoding="utf-8")
    return out


def pandoc(md: Path) -> Path:
    docx = BUILD / "manuscript_raw.docx"
    subprocess.run(
        ["pandoc", str(md), "-o", str(docx),
         "--reference-doc", str(PAPER / "ieee_reference.docx"),
         "--resource-path", str(PAPER)],
        check=True,
    )
    return docx


def postprocess(src: Path) -> Path:
    doc = Document(src)
    for sec in doc.sections:
        sec.left_margin = Inches(0.9)
        sec.right_margin = Inches(0.9)
        sec.top_margin = Inches(0.9)
        sec.bottom_margin = Inches(0.9)

    # Scale figures to 4.2 inches, leaving room for the caption on the page.
    for shape in doc.inline_shapes:
        if shape.width > Inches(4.2):
            ratio = 4.2 / (shape.width / 914400)
            shape.width = Inches(4.2)
            shape.height = int(shape.height * ratio)

    # Center each image and keep it with its caption.
    for p in doc.paragraphs:
        if p._p.xpath(".//w:drawing"):
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            p.paragraph_format.first_line_indent = Inches(0)
            p.paragraph_format.keep_with_next = True
            p.paragraph_format.space_before = Pt(6)
            p.paragraph_format.space_after = Pt(2)

    # Tighten heading spacing.
    for name, before, after in (("Heading 2", 8, 3), ("Heading 3", 6, 1)):
        try:
            pf = doc.styles[name].paragraph_format
        except KeyError:
            continue
        pf.space_before = Pt(before)
        pf.space_after = Pt(after)

    # Compact captions, and keep table captions with their table.
    for p in doc.paragraphs:
        if not p.text.strip() or not p.runs:
            continue
        first = p.runs[0].text.strip()
        if p.runs[0].bold and first.startswith("Fig."):
            for r in p.runs:
                r.font.size = Pt(8.5)
            p.alignment = WD_ALIGN_PARAGRAPH.LEFT
            p.paragraph_format.first_line_indent = Inches(0)
            p.paragraph_format.space_before = Pt(2)
            p.paragraph_format.space_after = Pt(6)
        elif p.runs[0].bold and first.startswith("TABLE"):
            for r in p.runs:
                r.font.size = Pt(8)
            p.alignment = WD_ALIGN_PARAGRAPH.LEFT
            p.paragraph_format.first_line_indent = Inches(0)
            p.paragraph_format.space_before = Pt(6)
            p.paragraph_format.space_after = Pt(2)
            p.paragraph_format.keep_with_next = True

    # References: 8 pt, single spaced, hanging indent.
    ref_start = None
    for i, p in enumerate(doc.paragraphs):
        if p.text.strip().upper() == "REFERENCES":
            ref_start = i
            break
    if ref_start is not None:
        for p in doc.paragraphs[ref_start + 1:]:
            if not p.text.strip():
                continue
            pf = p.paragraph_format
            pf.space_before = Pt(0)
            pf.space_after = Pt(0)
            pf.line_spacing = 0.85
            pf.left_indent = Inches(0.20)
            pf.first_line_indent = Inches(-0.20)
            p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
            for r in p.runs:
                r.font.size = Pt(8)

    # Two-column reference list, with the heading kept full width.
    if ref_start is not None:
        from docx.enum.section import WD_SECTION
        from docx.oxml.ns import qn
        from docx.oxml import OxmlElement

        body_sectPr = doc.sections[-1]._sectPr
        brk = OxmlElement("w:p")
        pPr = OxmlElement("w:pPr")
        prev_sect = deepcopy(body_sectPr)
        old_cols = prev_sect.find(qn("w:cols"))
        if old_cols is not None:
            prev_sect.remove(old_cols)
        cols = OxmlElement("w:cols")
        cols.set(qn("w:num"), "1")
        prev_sect.append(cols)
        spacing = OxmlElement("w:spacing")
        spacing.set(qn("w:before"), "0")
        spacing.set(qn("w:after"), "0")
        spacing.set(qn("w:line"), "20")
        spacing.set(qn("w:lineRule"), "exact")
        pPr.append(spacing)
        rPr = OxmlElement("w:rPr")
        sz = OxmlElement("w:sz")
        sz.set(qn("w:val"), "2")
        rPr.append(sz)
        pPr.append(rPr)
        pPr.append(prev_sect)
        brk.append(pPr)
        doc.paragraphs[ref_start]._p.addnext(brk)

        doc.sections[-1].start_type = WD_SECTION.CONTINUOUS
        cols = body_sectPr.find(qn("w:cols"))
        if cols is None:
            cols = OxmlElement("w:cols")
            grid = body_sectPr.find(qn("w:docGrid"))
            if grid is not None:
                grid.addprevious(cols)
            else:
                body_sectPr.append(cols)
        cols.set(qn("w:num"), "2")
        cols.set(qn("w:space"), "300")

    # Tables: fixed widths, compact text, narrow cell margins.
    widths = [
        [1.25, 1.55, 1.75, 1.75],                                # I literature gap
        [2.05, 4.35],                                            # II nomenclature
        [0.42, 2.33, 2.50, 1.15],                                # III ladder
        [0.40, 0.70, 0.70, 0.78, 0.72, 0.95, 0.95, 0.62, 0.40, 0.48],  # IV ladder results
        [1.45, 1.00, 1.00, 1.00, 1.00, 1.10],                    # V decomposition
        [0.55, 0.55, 2.85, 2.85],                                # VI factorial
        [1.15, 0.72, 1.10, 0.70, 1.28, 0.60, 0.55, 0.40],        # VII price regimes
        [1.55, 1.00, 1.00, 1.00, 1.00, 0.95],                    # VIII activation
        [1.55, 1.05, 1.20, 1.20, 1.40],                          # IX feeder ablation
        [1.35, 5.05],                                            # X manifest
    ]

    from docx.oxml.ns import qn
    from docx.oxml import OxmlElement

    def set_cell_margins(tblPr, twips: int = 58) -> None:
        old = tblPr.find(qn("w:tblCellMar"))
        if old is not None:
            tblPr.remove(old)
        mar = OxmlElement("w:tblCellMar")
        for side in ("left", "right"):
            el = OxmlElement(f"w:{side}")
            el.set(qn("w:w"), str(twips))
            el.set(qn("w:type"), "dxa")
            mar.append(el)
        tblPr.append(mar)

    for ti, table in enumerate(doc.tables):
        table.autofit = False
        table.alignment = WD_TABLE_ALIGNMENT.CENTER
        tblPr = table._tbl.tblPr

        layout = OxmlElement("w:tblLayout")
        layout.set(qn("w:type"), "fixed")
        old_layout = tblPr.find(qn("w:tblLayout"))
        if old_layout is not None:
            tblPr.remove(old_layout)
        tblPr.append(layout)
        set_cell_margins(tblPr)

        w = widths[ti] if ti < len(widths) else None
        if w is not None:
            total = int(round(sum(w) * 1440))
            tblW = tblPr.find(qn("w:tblW"))
            if tblW is None:
                tblW = OxmlElement("w:tblW")
                tblPr.append(tblW)
            tblW.set(qn("w:w"), str(total))
            tblW.set(qn("w:type"), "dxa")
            for gc, col_w in zip(table._tbl.tblGrid.findall(qn("w:gridCol")), w):
                gc.set(qn("w:w"), str(int(round(col_w * 1440))))
            for row in table.rows:
                for cell, col_w in zip(row.cells, w):
                    cell.width = Inches(col_w)

        # Thin top/bottom rules and a header rule; no vertical lines.
        borders = OxmlElement("w:tblBorders")
        for edge in ("top", "bottom"):
            el = OxmlElement(f"w:{edge}")
            el.set(qn("w:val"), "single")
            el.set(qn("w:sz"), "6")
            el.set(qn("w:space"), "0")
            el.set(qn("w:color"), "000000")
            borders.append(el)
        old_borders = tblPr.find(qn("w:tblBorders"))
        if old_borders is not None:
            tblPr.remove(old_borders)
        layout = tblPr.find(qn("w:tblLayout"))
        if layout is not None:
            layout.addprevious(borders)
        else:
            tblPr.append(borders)

        for ri, row in enumerate(table.rows):
            trPr = row._tr.get_or_add_trPr()
            cant = OxmlElement("w:cantSplit")
            trPr.append(cant)
            if ri == 0:
                header = OxmlElement("w:tblHeader")
                trPr.append(header)
                for cell in row.cells:
                    tcPr = cell._tc.get_or_add_tcPr()
                    tcB = OxmlElement("w:tcBorders")
                    bottom = OxmlElement("w:bottom")
                    bottom.set(qn("w:val"), "single")
                    bottom.set(qn("w:sz"), "4")
                    bottom.set(qn("w:space"), "0")
                    bottom.set(qn("w:color"), "000000")
                    tcB.append(bottom)
                    tcPr.append(tcB)
            for cell in row.cells:
                cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
                for p in cell.paragraphs:
                    p.paragraph_format.space_before = Pt(0)
                    p.paragraph_format.space_after = Pt(0)
                    p.paragraph_format.line_spacing = 1.0
                    for r in p.runs:
                        r.font.size = Pt(7)

        # Keep short tables on one page.
        if len(table.rows) <= 8:
            for row in table.rows[:-1]:
                for cell in row.cells:
                    for p in cell.paragraphs:
                        p.paragraph_format.keep_with_next = True

    # Add a little air after each table; headings keep their own spacing.
    for p in doc.paragraphs:
        if p.style.name.startswith("Heading"):
            continue
        prev = p._p.getprevious()
        if prev is not None and prev.tag == qn("w:tbl"):
            pf = p.paragraph_format
            if pf.space_before is None or pf.space_before < Pt(4):
                pf.space_before = Pt(4)

    out = BUILD / "VPP_Revised_Manuscript.docx"
    doc.save(out)
    return out


def to_pdf(docx: Path) -> tuple[Path, int, int]:
    pdf = docx.with_suffix(".pdf")
    import win32com.client as win32
    word = win32.Dispatch("Word.Application")
    word.Visible = False
    try:
        d = word.Documents.Open(str(docx.resolve()))
        d.SaveAs(str(pdf.resolve()), FileFormat=17)
        pages = int(d.ComputeStatistics(2))
        words = int(d.ComputeStatistics(0))
        d.Close(False)
    finally:
        word.Quit()
    return pdf, pages, words


def main() -> None:
    md = prepare_markdown()
    raw = pandoc(md)
    docx = postprocess(raw)
    pdf, pages, words = to_pdf(docx)
    print(f"docx {docx}")
    print(f"pdf  {pdf}")
    print(f"pages {pages}  words {words}")


if __name__ == "__main__":
    main()
