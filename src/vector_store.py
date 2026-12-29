
from langchain_chroma import Chroma
from src.embeddings import embeddings
from src.pdf_loader import load_pdf
from src.text_splitter import split_text
import hashlib



def create_vector_store(documents):

    vector_store = Chroma(
        collection_name="study_materials",
        embedding_function=embeddings,
        persist_directory="chroma_db"
    )

    # Remove existing records before rebuilding the collection
    vector_store.delete_collection()

    # Recreate an empty collection
    vector_store = Chroma(
        collection_name="study_materials",
        embedding_function=embeddings,
        persist_directory="chroma_db"
    )

    ids = []

    for i, doc in enumerate(documents):

        document_id = doc.metadata.get(
            "document_id",
            doc.metadata.get("source", "default")
        )

        unique_string = (
            f"{document_id}_{i}_{doc.page_content}"
        )

        chunk_id = hashlib.sha256(
            unique_string.encode("utf-8")
        ).hexdigest()

        ids.append(chunk_id)

    if documents:
        vector_store.add_documents(
            documents=documents,
            ids=ids
        )

    return vector_store

def search_documents(vector_store, query):

    results = vector_store.similarity_search_with_score(
        query,
        k=8
    )

    return results


if __name__ == "__main__":

    pdf_path = "data/documents/machine_learning.pdf"

    pages = load_pdf(pdf_path)

    documents = split_text(pages)

    # Identify the source document
    for doc in documents:
        doc.metadata["source"] = pdf_path

    # Remove old chunk IDs from the previous implementation
    existing_store = Chroma(
        collection_name="study_materials",
        embedding_function=embeddings,
        persist_directory="chroma_db"
    )

    existing_store.delete(
        ids=[f"chunk_{i}" for i in range(len(documents))]
    )

    vector_store = create_vector_store(documents)

    print("Total stored records:", vector_store._collection.count())

    print("Vector store created successfully!")

    query = "What is inference in machine learning?"

    results = search_documents(vector_store, query)

    for i, (doc, score) in enumerate(results):

        print(f"\n--- Result {i+1} ---")
        print("Score:", score)
        print(doc.page_content)
        print("Chunk ID:", doc.metadata["chunk_id"])
        print("Page:", doc.metadata["page_number"])