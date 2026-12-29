
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_core.documents import Document

text_splitter = RecursiveCharacterTextSplitter(
    chunk_size=700,
    chunk_overlap=100,
    separators=["\n\n", "\n", ". ", " ", ""]
)

def split_text(pages):

    documents = []

    for page in pages:

        chunks = text_splitter.split_text(page["content"])

        for chunk in chunks:

            documents.append(
                Document(
                    page_content=chunk,
                    metadata={
                        "page_number": page["page_number"],
                        "chunk_id": f"chunk_{len(documents)}"
                    }
                )
            )

    return documents


if __name__ == "__main__":

    from src.pdf_loader import load_pdf

    pages = load_pdf("data/documents/machine_learning.pdf")

    documents = split_text(pages)

    print("Total chunks:", len(documents))

    for i, doc in enumerate(documents):

        print(f"\n--- Chunk {i+1} ---")
        print("Page:", doc.metadata["page_number"])
        print(doc.page_content)
