import pypdf

reader = pypdf.PdfReader('TempRAG_Project_Report.pdf')
print(f"Total Pages: {len(reader.pages)}")
for i, page in enumerate(reader.pages):
    lines = page.extract_text().splitlines()
    first = lines[0].strip() if lines else "[EMPTY]"
    last = lines[-1].strip() if len(lines) > 1 else ""
    print(f"Page {i+1:02d}: {first[:50]:<50} | Last: {last[-20:]}")
