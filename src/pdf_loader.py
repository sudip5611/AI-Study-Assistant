
from pypdf import PdfReader

def load_pdf(pdf_path):

    reader = PdfReader(pdf_path)

    pages = []

    for page_number, page in enumerate(reader.pages, start=1):

        text = page.extract_text()

        if text:
            pages.append({
                "page_number": page_number,
                "content": text
            })

    return pages


if __name__ == "__main__":

    pdf_path = "data/documents/machine_learning.pdf"

    pages = load_pdf(pdf_path)

    for page in pages:
        print(f"\n--- Page {page['page_number']} ---")
        print(page["content"])
