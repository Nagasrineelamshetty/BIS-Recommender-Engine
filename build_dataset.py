import json
from src.data_loader import extract_full_text
from src.chunking import split_into_standards

PDF_PATH = "data/dataset.pdf"

def main():
    print("📄 Extracting text from PDF...")
    text = extract_full_text(PDF_PATH)

    print("✂️ Splitting into standards...")
    standards = split_into_standards(text)

    print(f"✅ Total standards extracted: {len(standards)}")

    # Save
    with open("data/processed.json", "w", encoding="utf-8") as f:
        json.dump(standards, f, indent=2)

    print("💾 Saved to data/processed.json")

from src.data_loader import extract_full_text

text = extract_full_text("data/dataset.pdf")
if __name__ == "__main__":
    main()