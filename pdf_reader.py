import fitz  # PyMuPDF

def extract_text_from_pdf(pdf_path):
    doc = fitz.open(pdf_path)
    text = ""
    for page in doc:
        text += page.get_text()
    return text

if __name__ == "__main__":
    path = input("Enter the full path to the PDF file: ")
    extracted_text = extract_text_from_pdf(path)
    print("\n--- Extracted Text Preview ---\n")
    print(extracted_text[:1000])  # Print first 1000 characters for preview
