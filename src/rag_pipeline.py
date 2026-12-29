from src.pdf_loader import load_pdf
from src.text_splitter import split_text
from src.vector_store import create_vector_store, search_documents
from langchain_google_genai import ChatGoogleGenerativeAI
from dotenv import load_dotenv
from src.reranker import rerank_documents

load_dotenv()

llm = ChatGoogleGenerativeAI(
    model="gemini-3.5-flash-lite"
)


def check_retrieval_relevance(query, context):

    relevance_prompt = f"""
    You are a strict evidence-relevance evaluator for a
    Retrieval-Augmented Generation (RAG) system.

    Your task is to determine whether the retrieved context
    contains sufficient evidence to answer the user's exact question.

    Follow these rules carefully:

    1. Evaluate the meaning and scope of the question, not just
       shared keywords.

    2. A related topic is NOT necessarily an answer.
       For example:
       - A passage about dark matter does not explain matter in general.
       - A passage mentioning machine learning does not necessarily
         explain supervised learning.
       - A passage mentioning neural networks does not necessarily
         explain how backpropagation works.

    3. Distinguish between a general concept and a specific
       application or subtype of that concept.

    4. The context must contain enough factual information to
       construct a meaningful answer to the question.

    5. Do not assume missing information or use your own
       background knowledge to fill gaps.

    6. If only a small part of the question is addressed,
       or the answer requires information absent from the context,
       classify it as NOT_RELEVANT.

    7. Classify as RELEVANT only when the retrieved context
       provides sufficient evidence to answer the actual question.

    User question:
    {query}

    Retrieved context:
    {context}

    Return exactly one label:
    RELEVANT
    NOT_RELEVANT
    """

    response = llm.invoke(relevance_prompt)

    result = response.text.strip().upper()

    if result == "RELEVANT":
        return True

    return False

def get_answer(query, vector_store):

    results = search_documents(vector_store, query)

    documents = [doc for doc, score in results]

    ranked_documents = rerank_documents(query, documents)

    for doc, score in ranked_documents:
        print(
            f"Chunk: {doc.metadata['chunk_id']} | "
            f"Score: {score}"
        )

    ranked_documents = ranked_documents[:3]

    documents = [doc for doc, score in ranked_documents]

    if not documents:
     return {
            "answer": "I couldn't find relevant information in the provided study material.",
            "sources": []
        }

    context = "\n\n".join(
        [doc.page_content for doc in documents]
    )

    print("\n--- Retrieved Context ---")
    print(context)

    prompt = f"""
    You are an AI study assistant.

    Answer the user's question using only the context provided below.

    If the answer is not available in the context, clearly say that you don't know based on the provided study material.

    Context:
    {context}

    Question:
    {query}
    """
    response = llm.invoke(prompt)

    return {
        "answer": response.text,
        "sources": [
            {
                "chunk_id": doc.metadata["chunk_id"],
                "page_number": doc.metadata["page_number"],
                "source": doc.metadata.get("source", "unknown"),
                "content": doc.page_content,
                "reranking_score": rerank_score
            }
            for doc, rerank_score in ranked_documents
        ]
    }


if __name__ == "__main__":

    pdf_path = "data/documents/machine_learning.pdf"

    pages = load_pdf(pdf_path)

    documents = split_text(pages)

    vector_store = create_vector_store(documents)

    query = "Who invented machine learning?"

    result = get_answer(query, vector_store)

    print("\nQuestion:", query)
    print("\nAnswer:", result["answer"])
    print("\n--- Sources ---")

    for i, source in enumerate(result["sources"]):

        print(f"\nSource {i+1}:")
        print("Chunk ID:", source["chunk_id"])
        print("Page:", source["page_number"])
        print("Source:", source["source"])
        print("Reranking Score:", source["reranking_score"])
        print("Content:", source["content"])
