"""Minimal Markdown -> DOCX converter for the milestone reports.

Supports: # headings, paragraphs, - / 1. lists, | tables |, ![alt](img.png),
```code blocks```, **bold**, `code`, > quotes, page breaks (a line with \\pagebreak).

Usage: python md2docx.py input.md output.docx
Images are resolved relative to the markdown file.
"""
import re
import sys
from pathlib import Path

from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_BREAK
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

src = Path(sys.argv[1])
dst = Path(sys.argv[2])
base = src.parent

doc = Document()
sec = doc.sections[0]
sec.left_margin = sec.right_margin = Cm(2)
sec.top_margin = sec.bottom_margin = Cm(1.8)
normal = doc.styles["Normal"]
normal.font.name = "Calibri"
normal.font.size = Pt(10.5)

INLINE = re.compile(r"(\*\*[^*]+\*\*|`[^`]+`)")


def add_runs(par, text):
    for part in INLINE.split(text):
        if not part:
            continue
        if part.startswith("**") and part.endswith("**"):
            par.add_run(part[2:-2]).bold = True
        elif part.startswith("`") and part.endswith("`"):
            r = par.add_run(part[1:-1])
            r.font.name = "Consolas"
            r.font.size = Pt(9)
            r.font.color.rgb = RGBColor(0x8B, 0x1A, 0x1A)
        else:
            par.add_run(part)


def shade(cell, hex_color):
    tcPr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), hex_color)
    tcPr.append(shd)


def flush_table(rows):
    rows = [r for r in rows if not re.match(r"^\|\s*:?-{2,}", r)]
    cells = [[c.strip() for c in r.strip().strip("|").split("|")] for r in rows]
    ncol = max(len(r) for r in cells)
    t = doc.add_table(rows=len(cells), cols=ncol)
    t.style = "Table Grid"
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    for i, row in enumerate(cells):
        for j in range(ncol):
            cell = t.cell(i, j)
            cell.text = ""
            p = cell.paragraphs[0]
            add_runs(p, row[j] if j < len(row) else "")
            for r in p.runs:
                r.font.size = Pt(8.5)
                if i == 0:
                    r.bold = True
                    r.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)
            if i == 0:
                shade(cell, "1F3A5F")
    doc.add_paragraph()


lines = src.read_text(encoding="utf-8").splitlines()
i = 0
table_buf = []
while i < len(lines):
    line = lines[i]
    if line.startswith("|"):
        table_buf.append(line)
        i += 1
        continue
    if table_buf:
        flush_table(table_buf)
        table_buf = []
    s = line.rstrip()
    if s.startswith("```"):
        i += 1
        code = []
        while i < len(lines) and not lines[i].startswith("```"):
            code.append(lines[i])
            i += 1
        p = doc.add_paragraph()
        r = p.add_run("\n".join(code))
        r.font.name = "Consolas"
        r.font.size = Pt(8.5)
        p.paragraph_format.left_indent = Cm(0.5)
        i += 1
        continue
    if s == "\\pagebreak":
        doc.add_paragraph().add_run().add_break(WD_BREAK.PAGE)
    elif m := re.match(r"^(#{1,4})\s+(.*)", s):
        level = len(m.group(1))
        if level == 1:
            h = doc.add_heading(m.group(2), 0)
        else:
            h = doc.add_heading(m.group(2), level - 1)
    elif m := re.match(r"^!\[(.*?)\]\((.*?)\)", s):
        img = (base / m.group(2)).resolve()
        if img.exists():
            doc.add_picture(str(img), width=Cm(16.5))
            if m.group(1):
                cap = doc.add_paragraph(m.group(1))
                cap.runs[0].italic = True
                cap.runs[0].font.size = Pt(8.5)
        else:
            doc.add_paragraph(f"[missing image: {m.group(2)}]")
    elif m := re.match(r"^(\s*)[-*]\s+(.*)", s):
        p = doc.add_paragraph(style="List Bullet" if not m.group(1) else "List Bullet 2")
        add_runs(p, m.group(2))
    elif m := re.match(r"^(\s*)\d+\.\s+(.*)", s):
        p = doc.add_paragraph(style="List Number")
        add_runs(p, m.group(2))
    elif s.startswith(">"):
        p = doc.add_paragraph()
        p.paragraph_format.left_indent = Cm(0.7)
        add_runs(p, s.lstrip("> "))
        for r in p.runs:
            r.italic = True
    elif s.strip() in ("---", ""):
        pass
    else:
        add_runs(doc.add_paragraph(), s)
    i += 1
if table_buf:
    flush_table(table_buf)

dst.parent.mkdir(parents=True, exist_ok=True)
doc.save(dst)
print("wrote", dst)
