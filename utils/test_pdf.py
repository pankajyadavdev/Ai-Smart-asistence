from pypdf import PdfReader

path = input("Enter PDF file path: ").strip().strip('"')

reader = PdfReader(path)

print("Total PDF pages:", len(reader.pages))
print("Encrypted:", reader.is_encrypted)

for i, page in enumerate(reader.pages, start=1):

    text = page.extract_text() or ""

    print(f"\nPage: {i}")
    print("Characters extracted:", len(text.strip()))
    print("Extracted text:")
    print(text[:500])