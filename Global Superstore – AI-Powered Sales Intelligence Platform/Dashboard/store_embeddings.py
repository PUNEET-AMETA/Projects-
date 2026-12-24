
from pathlib import Path
import chromadb
from sentence_transformers import SentenceTransformer

from load_documents import load_documents, split_documents


def store_embeddings():

    project_dir = Path(__file__).resolve().parent.parent
    chroma_path = project_dir / "chroma_db"

    print("Loading Markdown documents...")

    docs = load_documents()
    chunks = split_documents(docs)

    if not chunks:
        raise ValueError("No document chunks found. Indexing cancelled.")

    print("Total documents:", len(docs))
    print("Total chunks:", len(chunks))

    print("\nLoading embedding model...")

    model = SentenceTransformer("all-MiniLM-L6-v2")

    client = chromadb.PersistentClient(
        path=str(chroma_path)
    )

    collection = client.get_or_create_collection(
        name="global_superstore_knowledge",
        metadata={"hnsw:space": "cosine"}
    )

    print("\nGenerating embeddings...")

    texts = [chunk["content"] for chunk in chunks]

    embeddings = model.encode(
        texts,
        show_progress_bar=True
    ).tolist()

    ids = [
        f"{chunk['source']}_{chunk['chunk_id']}"
        for chunk in chunks
    ]

    metadatas = [
        {
            "source": chunk["source"],
            "chunk_id": chunk["chunk_id"]
        }
        for chunk in chunks
    ]

    print("\nUpdating ChromaDB collection...")

    existing_records = collection.get()

    if existing_records["ids"]:
        collection.delete(ids=existing_records["ids"])

    collection.add(
        ids=ids,
        documents=texts,
        embeddings=embeddings,
        metadatas=metadatas
    )

    print("\nKnowledge base successfully rebuilt!")
    print("Collection:", collection.name)
    print("Documents:", len(docs))
    print("Stored chunks:", collection.count())


if __name__ == "__main__":
    store_embeddings()
