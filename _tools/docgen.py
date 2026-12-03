"""Shared helpers for building the CET1004 Word documents with python-docx.

Every document is built from code so it can be regenerated after any change to the application,
which keeps the documents consistent with the code and the test evidence.
"""
from __future__ import annotations

import os
from typing import Iterable, Sequence

from docx import Document
from docx.enum.section import WD_ORIENT, WD_SECTION
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK, WD_TAB_ALIGNMENT, WD_TAB_LEADER
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Inches, Pt, RGBColor

ACCENT = RGBColor(0x1F, 0x3A, 0x5F)
HEADER_FILL = "D9E2F3"
CODE_FILL = "F2F2F2"


def _set_cell_shading(cell, fill: str) -> None:
    tc_pr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), fill)
    tc_pr.append(shd)


def _set_paragraph_shading(paragraph, fill: str) -> None:
    p_pr = paragraph._p.get_or_add_pPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), fill)
    p_pr.append(shd)


def _repeat_header_row(row) -> None:
    tr_pr = row._tr.get_or_add_trPr()
    header = OxmlElement("w:tblHeader")
    header.set(qn("w:val"), "true")
    tr_pr.append(header)


def _prevent_row_split(row) -> None:
    tr_pr = row._tr.get_or_add_trPr()
    cant = OxmlElement("w:cantSplit")
    cant.set(qn("w:val"), "true")
    tr_pr.append(cant)


def _add_field(paragraph, instruction: str) -> None:
    """Adds a simple Word field (e.g. PAGE) to a paragraph."""
    run = paragraph.add_run()
    begin = OxmlElement("w:fldChar")
    begin.set(qn("w:fldCharType"), "begin")
    instr = OxmlElement("w:instrText")
    instr.set(qn("xml:space"), "preserve")
    instr.text = instruction
    separate = OxmlElement("w:fldChar")
    separate.set(qn("w:fldCharType"), "separate")
    text = OxmlElement("w:t")
    text.text = "1"
    end = OxmlElement("w:fldChar")
    end.set(qn("w:fldCharType"), "end")
    run._r.append(begin)
    run._r.append(instr)
    run._r.append(separate)
    run._r.append(text)
    run._r.append(end)


def _md_text(text: str) -> str:
    """Escapes text for Markdown so that '<ID>' style placeholders are shown, not hidden as HTML."""
    return str(text).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def _md_cell(value: str, code: bool) -> str:
    lines = str(value).split("\n")
    out = []
    for line in lines:
        if code:
            indent = len(line) - len(line.lstrip(" "))
            body = _md_text(line.lstrip(" ")).replace("|", "&#124;")
            out.append(("&nbsp;" * indent) + (f"<code>{body}</code>" if body else ""))
        else:
            bold = line.startswith("**") and line.endswith("**") and len(line) > 4
            text = _md_text(line[2:-2] if bold else line).replace("|", "\\|")
            out.append(f"**{text}**" if bold else text)
    return "<br>".join(out)


def _md_anchor(text: str) -> str:
    """GitHub-style heading anchor."""
    import re
    anchor = re.sub(r"[^\w\- ]", "", text.lower()).strip().replace(" ", "-")
    return anchor


class ReportBuilder:
    """Wraps a python-docx Document with numbered headings, figures, tables and code blocks."""

    def __init__(self, header_text: str):
        self.doc = Document()
        self.header_text = header_text
        self.figure_number = 0
        self.table_number = 0
        self.headings: list[tuple[int, str]] = []
        self._contents_anchor = None
        # A Markdown copy of the document is recorded alongside the Word document.
        self.md: list[str] = []
        self._setup_styles()
        self._setup_page(self.doc.sections[0])

    # ------------------------------------------------------------------ set-up
    def _setup_styles(self) -> None:
        styles = self.doc.styles
        normal = styles["Normal"]
        normal.font.name = "Calibri"
        normal.font.size = Pt(11)
        normal.element.rPr.rFonts.set(qn("w:eastAsia"), "Calibri")
        normal.paragraph_format.space_after = Pt(6)
        normal.paragraph_format.line_spacing = 1.1
        for level, size in ((1, 16), (2, 13), (3, 11.5)):
            style = styles[f"Heading {level}"]
            style.font.name = "Calibri"
            style.font.size = Pt(size)
            style.font.bold = True
            style.font.color.rgb = ACCENT
            style.element.rPr.rFonts.set(qn("w:eastAsia"), "Calibri")
            style.paragraph_format.space_before = Pt(14 if level == 1 else 10)
            style.paragraph_format.space_after = Pt(6)
            style.paragraph_format.keep_with_next = True
        caption = styles["Caption"]
        caption.font.size = Pt(9)
        caption.font.italic = True
        caption.font.bold = False
        caption.font.color.rgb = RGBColor(0x40, 0x40, 0x40)

    def _setup_page(self, section) -> None:
        section.page_width = Cm(21.0)
        section.page_height = Cm(29.7)
        section.left_margin = section.right_margin = Cm(2.2)
        section.top_margin = Cm(2.0)
        section.bottom_margin = Cm(2.0)
        header_p = section.header.paragraphs[0]
        header_p.text = self.header_text
        header_p.alignment = WD_ALIGN_PARAGRAPH.RIGHT
        for run in header_p.runs:
            run.font.size = Pt(8.5)
            run.font.color.rgb = RGBColor(0x60, 0x60, 0x60)
        footer_p = section.footer.paragraphs[0]
        footer_p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        footer_p.add_run("Page ").font.size = Pt(9)
        _add_field(footer_p, "PAGE")

    # ------------------------------------------------------------------ text
    def cover(self, title: str, subtitle: str, lines: Sequence[str]) -> None:
        for _ in range(5):
            self.doc.add_paragraph()
        p = self.doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        r = p.add_run(title)
        r.bold = True
        r.font.size = Pt(24)
        r.font.color.rgb = ACCENT
        p = self.doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        r = p.add_run(subtitle)
        r.font.size = Pt(14)
        self.doc.add_paragraph()
        for line in lines:
            p = self.doc.add_paragraph()
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            p.add_run(line).font.size = Pt(12)
        self.page_break()
        self.md.append(f"# {_md_text(title)}\n")
        for sub in subtitle.split("\n"):
            self.md.append(f"**{_md_text(sub)}**  ")
        self.md.append("")
        for line in lines:
            if line:
                self.md.append(f"{_md_text(line)}  ")
        self.md.append("")

    def contents_placeholder(self) -> None:
        """Adds a 'Contents' heading; the list is filled in by finish() once all headings are known."""
        p = self.doc.add_paragraph()
        r = p.add_run("Contents")
        r.bold = True
        r.font.size = Pt(16)
        r.font.color.rgb = ACCENT
        self._contents_anchor = self.doc.add_paragraph()
        self.page_break()
        self.md.append("<!--CONTENTS-->")

    def heading(self, text: str, level: int = 1) -> None:
        self.doc.add_heading(text, level=level)
        self.headings.append((level, text))
        self.md.append(f"\n{'#' * (level + 1)} {_md_text(text)}\n")

    def para(self, text: str = "", bold_prefix: str | None = None, italic: bool = False,
             align: str | None = None, size: float | None = None) -> None:
        p = self.doc.add_paragraph()
        if bold_prefix:
            p.add_run(bold_prefix).bold = True
        run = p.add_run(text)
        run.italic = italic
        if size:
            run.font.size = Pt(size)
        if align == "center":
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        body = _md_text(text)
        if italic and body:
            body = f"*{body}*"
        if bold_prefix:
            body = f"**{_md_text(bold_prefix)}**{body}"
        self.md.append(body + "\n")
        return p

    def rich(self, parts: Iterable[tuple[str, str]]) -> None:
        """Adds a paragraph from (style, text) parts where style is '', 'b', 'i' or 'code'."""
        p = self.doc.add_paragraph()
        for style, text in parts:
            run = p.add_run(text)
            if "b" in style:
                run.bold = True
            if "i" in style:
                run.italic = True
            if style == "code":
                run.font.name = "Consolas"
                run.font.size = Pt(9.5)
        md_parts = []
        for style, text in parts:
            if style == "code":
                md_parts.append(f"`{text}`")
            elif "b" in style and "i" in style:
                md_parts.append(f"***{_md_text(text)}***")
            elif "b" in style:
                md_parts.append(f"**{_md_text(text)}**")
            elif "i" in style:
                md_parts.append(f"*{_md_text(text)}*")
            else:
                md_parts.append(_md_text(text))
        self.md.append("".join(md_parts) + "\n")

    def bullets(self, items: Iterable[str], style: str = "List Bullet") -> None:
        items = list(items)
        for number, item in enumerate(items, start=1):
            marker = f"{number}." if style == "List Number" else "-"
            self.md.append(f"{marker} {_md_text(item)}")
        self.md.append("")
        for item in items:
            p = self.doc.add_paragraph(style=style)
            if item.startswith("**") and "**" in item[2:]:
                end = item.index("**", 2)
                p.add_run(item[2:end]).bold = True
                p.add_run(item[end + 2:])
            else:
                p.add_run(item)

    def numbered(self, items: Iterable[str]) -> None:
        self.bullets(items, style="List Number")

    def code(self, text: str, size: float = 8.5) -> None:
        """Adds a shaded monospaced code block (tabs converted to 4 spaces)."""
        lines = text.replace("\t", "    ").rstrip("\n").split("\n")
        self.md.append("```text\n" + "\n".join(lines) + "\n```\n")
        p = self.doc.add_paragraph()
        _set_paragraph_shading(p, CODE_FILL)
        p.paragraph_format.space_after = Pt(8)
        p.paragraph_format.line_spacing = 1.0
        for index, line in enumerate(lines):
            run = p.add_run(line)
            run.font.name = "Consolas"
            run.element.rPr.rFonts.set(qn("w:eastAsia"), "Consolas")
            run.font.size = Pt(size)
            if index < len(lines) - 1:
                run.add_break(WD_BREAK.LINE)

    def page_break(self) -> None:
        self.doc.add_paragraph().add_run().add_break(WD_BREAK.PAGE)

    # ------------------------------------------------------------------ figures and tables
    def figure(self, image_path: str, caption: str, width_in: float = 6.3, max_height_in: float = 8.6,
               new_page: bool = False) -> None:
        if not os.path.exists(image_path):
            raise FileNotFoundError(image_path)
        width = width_in
        try:
            from PIL import Image  # optional, used to respect a maximum height

            with Image.open(image_path) as image:
                w, h = image.size
            if h / w * width > max_height_in:
                width = max_height_in * w / h
        except ImportError:
            pass
        self.doc.add_picture(image_path, width=Inches(width))
        self.doc.paragraphs[-1].alignment = WD_ALIGN_PARAGRAPH.CENTER
        # Keep the picture on the same page as its caption (and optionally start a new page).
        self.doc.paragraphs[-1].paragraph_format.keep_with_next = True
        self.doc.paragraphs[-1].paragraph_format.page_break_before = new_page
        self.figure_number += 1
        cap = self.doc.add_paragraph(f"Figure {self.figure_number}: {caption}", style="Caption")
        cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
        self.md.append(f"![{_md_text(caption)}](<IMAGE:{image_path}>)\n")
        self.md.append(f"*Figure {self.figure_number}: {_md_text(caption)}*\n")

    def table(self, headers: Sequence[str], rows: Sequence[Sequence[str]], widths_cm: Sequence[float],
              caption: str | None = None, font_size: float = 9, code_columns: Sequence[int] = (),
              spacer: bool = True) -> None:
        if caption:
            self.table_number += 1
            cap = self.doc.add_paragraph(f"Table {self.table_number}: {caption}", style="Caption")
            cap.paragraph_format.keep_with_next = True
            self.md.append(f"*Table {self.table_number}: {_md_text(caption)}*\n")
        self.md.append("| " + " | ".join(_md_cell(h, False) for h in headers) + " |")
        self.md.append("|" + "|".join("---" for _ in headers) + "|")
        for row_values in rows:
            self.md.append("| " + " | ".join(_md_cell(v, i in code_columns) for i, v in enumerate(row_values)) + " |")
        self.md.append("")
        table = self.doc.add_table(rows=1, cols=len(headers))
        table.style = "Table Grid"
        table.alignment = WD_TABLE_ALIGNMENT.CENTER
        table.autofit = False
        header_row = table.rows[0]
        _repeat_header_row(header_row)
        for i, text in enumerate(headers):
            cell = header_row.cells[i]
            cell.width = Cm(widths_cm[i])
            cell.text = ""
            run = cell.paragraphs[0].add_run(text)
            run.bold = True
            run.font.size = Pt(font_size)
            _set_cell_shading(cell, HEADER_FILL)
        for row_values in rows:
            row = table.add_row()
            _prevent_row_split(row)
            for i, value in enumerate(row_values):
                cell = row.cells[i]
                cell.width = Cm(widths_cm[i])
                cell.text = ""
                lines = str(value).split("\n")
                paragraph = cell.paragraphs[0]
                for j, line in enumerate(lines):
                    bold = line.startswith("**") and line.endswith("**") and len(line) > 4
                    text = line[2:-2] if bold else line
                    run = paragraph.add_run(text)
                    run.font.size = Pt(font_size)
                    run.bold = bold
                    if i in code_columns:
                        run.font.name = "Consolas"
                        run.font.size = Pt(font_size - 0.5)
                    if text in ("PASS", "Pass"):
                        run.font.color.rgb = RGBColor(0x1E, 0x7B, 0x34)
                        run.bold = True
                    elif text in ("FAIL", "Fail"):
                        run.font.color.rgb = RGBColor(0xB0, 0x1E, 0x1E)
                        run.bold = True
                    if j < len(lines) - 1:
                        run.add_break(WD_BREAK.LINE)
        # Set the grid column widths as well so LibreOffice and Word agree on the layout.
        grid = table._tbl.tblGrid
        for i, col in enumerate(grid.findall(qn("w:gridCol"))):
            col.set(qn("w:w"), str(int(widths_cm[i] / 2.54 * 1440)))
        if spacer:
            self.doc.add_paragraph().paragraph_format.space_after = Pt(2)

    # ------------------------------------------------------------------ sections
    def landscape_section(self) -> None:
        section = self.doc.add_section(WD_SECTION.NEW_PAGE)
        section.orientation = WD_ORIENT.LANDSCAPE
        section.page_width = Cm(29.7)
        section.page_height = Cm(21.0)
        section.left_margin = section.right_margin = Cm(1.8)
        section.top_margin = section.bottom_margin = Cm(1.8)

    def portrait_section(self) -> None:
        section = self.doc.add_section(WD_SECTION.NEW_PAGE)
        section.orientation = WD_ORIENT.PORTRAIT
        section.page_width = Cm(21.0)
        section.page_height = Cm(29.7)
        section.left_margin = section.right_margin = Cm(2.2)
        section.top_margin = section.bottom_margin = Cm(2.0)

    # ------------------------------------------------------------------ finish
    def finish(self, path: str, page_numbers: dict[str, int] | None = None, write_markdown: bool = True) -> None:
        """Fills in the contents list and saves the document."""
        if self._contents_anchor is not None:
            for level, text in self.headings:
                if level > 2:
                    continue
                p = self._contents_anchor.insert_paragraph_before()
                p.paragraph_format.left_indent = Cm(0.8 * (level - 1))
                p.paragraph_format.space_after = Pt(2)
                p.paragraph_format.tab_stops.add_tab_stop(Cm(16.4), WD_TAB_ALIGNMENT.RIGHT, WD_TAB_LEADER.DOTS)
                run = p.add_run(text)
                run.bold = level == 1
                run.font.size = Pt(11 if level == 1 else 10)
                if page_numbers and text in page_numbers:
                    p.add_run(f"\t{page_numbers[text]}").font.size = Pt(10)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        self.doc.save(path)
        if write_markdown:
            self.save_markdown(os.path.splitext(path)[0] + ".md")

    def save_markdown(self, md_path: str) -> None:
        """Writes the Markdown copy: contents list with links, and images linked relative to the .md file."""
        import re
        folder = os.path.dirname(md_path)
        contents = ["## Contents\n"]
        for level, text in self.headings:
            if level <= 2:
                contents.append(f"{'  ' * (level - 1)}- [{_md_text(text)}](#{_md_anchor(text)})")
        lines = []
        for entry in self.md:
            if entry == "<!--CONTENTS-->":
                lines.extend(contents + [""])
                continue
            lines.append(re.sub(r"<IMAGE:([^>]+)>",
                                lambda m: os.path.relpath(m.group(1), folder).replace("\\", "/"), entry))
        text = "\n".join(lines)
        text = re.sub(r"\n{3,}", "\n\n", text).strip() + "\n"
        with open(md_path, "w", encoding="utf-8", newline="\n") as handle:
            handle.write(text)
