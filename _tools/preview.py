"""Renders PDF pages to a contact sheet PNG so the layout can be checked visually."""
import sys

import pymupdf
from PIL import Image

pdf_path, out_path = sys.argv[1], sys.argv[2]
first, last = int(sys.argv[3]), int(sys.argv[4])
cols = int(sys.argv[5]) if len(sys.argv) > 5 else 4
zoom = float(sys.argv[6]) if len(sys.argv) > 6 else 0.6

doc = pymupdf.open(pdf_path)
images = []
for index in range(first - 1, min(last, doc.page_count)):
    pix = doc[index].get_pixmap(matrix=pymupdf.Matrix(zoom, zoom))
    images.append(Image.frombytes("RGB", (pix.width, pix.height), pix.samples))
cell_w = max(i.width for i in images)
cell_h = max(i.height for i in images)
rows = (len(images) + cols - 1) // cols
sheet = Image.new("RGB", (cell_w * cols + 10 * (cols - 1), cell_h * rows + 10 * (rows - 1)), "#888888")
for n, image in enumerate(images):
    sheet.paste(image, ((n % cols) * (cell_w + 10), (n // cols) * (cell_h + 10)))
sheet.save(out_path)
print(out_path, sheet.size)
