from pypdf import PdfReader
from pathlib import Path

pdf_path = Path(__file__).parent / "daad_scholarships.pdf"

reader = PdfReader(pdf_path)

print("Total pages:", len(reader.pages))

all_text = []

for page in reader.pages:
    text = page.extract_text() or ""
    all_text.append(text)

full_text = "\n".join(all_text)

print("Extracted characters:", len(full_text))

output_path = Path(__file__).parent / "daad_extracted.txt"

output_path.write_text(full_text, encoding="utf-8")

print("Text extraction completed.")
print("Saved file:", output_path.name)

print("\nContent preview:\n")
print(full_text[:6000])