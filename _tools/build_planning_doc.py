"""Converts Planning/Project_Plan_and_Analysis.md into a formatted DOCX + PDF (headings, lists, tables)."""
from __future__ import annotations

import re

from convert import to_pdf
from docgen import ReportBuilder

SRC = r"d:\Assignment\shawsat\Programing\CET1004_Project\Planning\Project_Plan_and_Analysis.md"
OUT = r"d:\Assignment\shawsat\Programing\CET1004_Project\Planning\Project_Plan_and_Analysis.docx"


def inline(text: str) -> list[tuple[str, str]]:
    """Splits **bold**, *italic* and `code` spans into (style, text) parts."""
    parts = []
    for token in re.split(r"(\*\*[^*]+\*\*|`[^`]+`|\*[^*]+\*)", text):
        if not token:
            continue
        if token.startswith("**"):
            parts.append(("b", token[2:-2]))
        elif token.startswith("`"):
            parts.append(("code", token[1:-1]))
        elif token.startswith("*"):
            parts.append(("i", token[1:-1]))
        else:
            parts.append(("", token))
    return parts


def split_row(row: str) -> list[str]:
    """Splits a Markdown table row on '|' but not on '|' inside `code` spans."""
    cells, current, in_code = [], "", False
    for character in row.strip().strip("|"):
        if character == "`":
            in_code = not in_code
        if character == "|" and not in_code:
            cells.append(current)
            current = ""
        else:
            current += character
    cells.append(current)
    return cells


def plain(text: str) -> str:
    return re.sub(r"\*\*|`|(?<!\*)\*(?!\*)", "", text)


def main() -> None:
    lines = open(SRC, encoding="utf-8").read().splitlines()
    r = ReportBuilder("CET1004 - Project Plan and Analysis")
    index = 0
    while index < len(lines):
        line = lines[index].rstrip()
        if line.startswith("# "):
            r.cover(plain(line[2:]), "Phases 1-3: brief analysis, scenario selection and architecture",
                    ["Network Device Tracker", "December 2026"])
        elif line.startswith("## "):
            r.heading(plain(line[3:]), 1)
        elif line.startswith("### "):
            r.heading(plain(line[4:]), 2)
        elif line.startswith("|"):
            block = []
            while index < len(lines) and lines[index].startswith("|"):
                block.append(lines[index])
                index += 1
            rows = [[plain(c.strip()) for c in split_row(row)] for row in block
                    if not re.match(r"^\|[\s\-|:]+\|$", row)]
            columns = len(rows[0])
            widths = [16.6 / columns] * columns
            if columns == 3:
                widths = [3.0, 7.0, 6.6]
            elif columns == 4:
                widths = [5.6, 3.6, 3.7, 3.7]
            r.table(rows[0], rows[1:], widths, font_size=8.5)
            continue
        elif line.startswith("- "):
            p = r.doc.add_paragraph(style="List Bullet")
            for style, text in inline(line[2:]):
                run = p.add_run(text)
                run.bold = style == "b"
                run.italic = style == "i"
                if style == "code":
                    run.font.name = "Consolas"
        elif re.match(r"^\d+\. ", line):
            p = r.doc.add_paragraph(style="List Number")
            for style, text in inline(re.sub(r"^\d+\. ", "", line)):
                run = p.add_run(text)
                run.bold = style == "b"
                run.italic = style == "i"
        elif line.strip() in ("", "---"):
            pass
        else:
            r.rich(inline(line))
        index += 1
    r.finish(OUT, write_markdown=False)
    print(OUT)
    print(to_pdf(OUT))


if __name__ == "__main__":
    main()
