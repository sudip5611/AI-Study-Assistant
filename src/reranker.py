from sentence_transformers import CrossEncoder

reranker = CrossEncoder(
    "cross-encoder/ms-marco-MiniLM-L-6-v2"
)

def rerank_documents(query, documents):

    pairs = [
        (query, doc.page_content)
        for doc in documents
    ]

    scores = reranker.predict(pairs)

    ranked_documents = sorted(
        zip(documents, scores),
        key=lambda x: x[1],
        reverse=True
    )

    return ranked_documents

if __name__ == "__main__":

    from langchain_core.documents import Document

    documents = [
        Document(
            page_content="Inference: Using a trained model to produce a prediction on new data."
        ),
        Document(
            page_content="A machine-learning model is trained using examples and then applies what it has learned to new data."
        ),
        Document(
            page_content="Supervised learning uses labelled training data."
        )
    ]

    query = "What is inference in machine learning?"

    results = rerank_documents(query, documents)

    for doc, score in results:
        print(f"\nScore: {score:.4f}")
        print("Document:", doc.page_content)