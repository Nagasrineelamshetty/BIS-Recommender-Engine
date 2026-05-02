import fitz

def extract_full_text(pdf_path):
    doc = fitz.open(pdf_path)
    full_text = ""

    for page in doc:
        blocks = page.get_text("blocks")

        # 🔥 Sort by (top → bottom, then left → right)
        blocks.sort(key=lambda b: (b[1], b[0]))

        for b in blocks:
            full_text += b[4] + "\n"

    return full_text