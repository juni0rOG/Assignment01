"""Converts DOCX files to PDF with LibreOffice (headless) and reads heading page numbers back from
the PDF, so the static contents list can show correct page numbers (two-pass build)."""
from __future__ import annotations

import os
import re
import subprocess
import tempfile

from pypdf import PdfReader

SOFFICE = r"C:\Program Files\LibreOffice\program\soffice.com"
PROFILE_DIR = os.path.join(tempfile.gettempdir(), "cet1004_lo_profile")


def to_pdf(docx_path: str, out_dir: str | None = None) -> str:
    out_dir = out_dir or os.path.dirname(docx_path)
    os.makedirs(out_dir, exist_ok=True)
    profile_url = "file:///" + PROFILE_DIR.replace("\\", "/")
    # A private profile lets the conversion work even if LibreOffice is open elsewhere.
    result = subprocess.run(
        [SOFFICE, f"-env:UserInstallation={profile_url}", "--headless", "--norestore",
         "--convert-to", "pdf", "--outdir", out_dir, docx_path],
        capture_output=True, text=True, timeout=300)
    pdf_path = os.path.join(out_dir, os.path.splitext(os.path.basename(docx_path))[0] + ".pdf")
    if result.returncode != 0 or not os.path.exists(pdf_path):
        raise RuntimeError(f"PDF conversion failed: {result.stdout}\n{result.stderr}")
    return pdf_path


def _normalise(text: str) -> str:
    return re.sub(r"\s+", " ", text).strip().lower()


def heading_pages(pdf_path: str, headings: list[str], first_content_page: int = 3) -> dict[str, int]:
    """Returns {heading: page number} for headings found in the PDF, searching in document order."""
    reader = PdfReader(pdf_path)
    pages = [_normalise(page.extract_text() or "") for page in reader.pages]
    found: dict[str, int] = {}
    start = first_content_page - 1
    for heading in headings:
        target = _normalise(heading)
        for index in range(start, len(pages)):
            if target in pages[index]:
                found[heading] = index + 1
                start = index
                break
    return found


def page_count(pdf_path: str) -> int:
    return len(PdfReader(pdf_path).pages)
