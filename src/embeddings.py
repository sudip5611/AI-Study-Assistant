import os

os.environ["HF_HUB_OFFLINE"] = "1"

from langchain_huggingface import HuggingFaceEmbeddings

embeddings = HuggingFaceEmbeddings(
    model_name="sentence-transformers/all-MiniLM-L6-v2"
)

if __name__ == "__main__":
    texts = [
    "Machine learning enables computers to learn from data.",
    "Supervised learning uses labelled training data.",
    "Reinforcement learning uses rewards and penalties."
    ]

    vectors = embeddings.embed_documents(texts)

    print("Number of vectors:", len(vectors))
    print("Dimensions of each vector:", len(vectors[0]))