
from pathlib import Path
import os

import chromadb
from dotenv import load_dotenv
from groq import Groq
from sentence_transformers import SentenceTransformer


PROJECT_DIR = Path(__file__).resolve().parent.parent

load_dotenv(PROJECT_DIR / ".env")

GROQ_API_KEY = os.getenv("GROQ_API_KEY")

if not GROQ_API_KEY:
    raise ValueError("GROQ_API_KEY not found in .env file")


# Initialize Groq
client = Groq(api_key=GROQ_API_KEY)


# Initialize embedding model
embedding_model = SentenceTransformer(
    "all-MiniLM-L6-v2"
)


# Connect to ChromaDB
chroma_client = chromadb.PersistentClient(
    path=str(PROJECT_DIR / "chroma_db")
)

collection = chroma_client.get_collection(
    name="global_superstore_knowledge"
)


def retrieve_context(question, top_k=3):

    question_embedding = embedding_model.encode(
        question
    ).tolist()

    results = collection.query(
        query_embeddings=[question_embedding],
        n_results=top_k
    )

    context = []

    for i in range(len(results["documents"][0])):

        source = results["metadatas"][0][i]["source"]
        content = results["documents"][0][i]

        context.append(
            f"Source: {source}\nContent:\n{content}"
        )

    return context


def generate_answer(question):

    retrieved_context = retrieve_context(question)

    context_text = "\n\n".join(retrieved_context)

    prompt = f"""
You are a business analytics assistant for Global Superstore.

Answer the user's question using only the provided context.

Rules:
1. Do not invent facts or numerical values.
2. If the answer is unavailable, clearly say so.
3. Explain numerical results clearly.
4. Use simple professional language.
5. Distinguish historical results from current predictions.

Retrieved Context:
{context_text}

User Question:
{question}
"""

    response = client.chat.completions.create(
        model="openai/gpt-oss-20b",
        messages=[
            {
                "role": "system",
                "content": "You are a reliable business analytics RAG assistant."
            },
            {
                "role": "user",
                "content": prompt
            }
        ],
        temperature=0.2
    )

    answer = response.choices[0].message.content

    print("\nQUESTION:")
    print(question)

    print("\nANSWER:")
    print(answer)

    sources = []

    for source in retrieved_context:
        sources.append(source.split("\n")[0])

    return answer, sources


if __name__ == "__main__":

    questions = [
        "What is the total revenue of the business?",
        "How many customers are repeat customers?",
        "Which product subcategory is making losses?",
        "What are the relationships between database tables?",
        "Which forecasting model performed best?"
    ]

    for question in questions:
        generate_answer(question)