
from sentence_transformers import SentenceTransformer
from load_documents import load_documents, split_documents


def create_embeddings():

    docs = load_documents()
    chunks = split_documents(docs)

    model = SentenceTransformer("all-MiniLM-L6-v2")

    texts = [chunk["content"] for chunk in chunks]

    embeddings = model.encode(
        texts,
        show_progress_bar=True
    )

    print("\nTotal chunks:", len(chunks))
    print("Embedding shape:", embeddings.shape)

    print("\nFirst embedding preview:")
    print(embeddings[0][:10])


if __name__ == "__main__":
    create_embeddings()
