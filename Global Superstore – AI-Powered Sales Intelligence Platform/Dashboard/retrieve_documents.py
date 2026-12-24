
from pathlib import Path
import chromadb
from sentence_transformers import SentenceTransformer


def retrieve_documents(question, top_k=3):

    project_dir = Path(__file__).resolve().parent.parent
    chroma_path = project_dir / "chroma_db"

    client = chromadb.PersistentClient(
        path=str(chroma_path)
    )

    collection = client.get_collection(
        name="global_superstore_knowledge"
    )

    model = SentenceTransformer("all-MiniLM-L6-v2")

    question_embedding = model.encode(
        question
    ).tolist()

    results = collection.query(
        query_embeddings=[question_embedding],
        n_results=top_k
    )

    print("\nQuestion:", question)
    print("\nRetrieved Documents:\n")

    for i in range(len(results["documents"][0])):

        print("Result:", i + 1)
        print("Source:", results["metadatas"][0][i]["source"])
        print("Distance:", round(results["distances"][0][i], 4))
        print("Content:")
        print(results["documents"][0][i])
        print("-" * 60)


if __name__ == "__main__":

    questions = [
        "What is the total revenue of the business?",
        "How many customers are repeat customers?",
        "Which product subcategory is making losses?",
        "Which forecasting model performed best?",
        "What are the relationships between database tables?"
    ]

    for question in questions:

        retrieve_documents(question, top_k=3)