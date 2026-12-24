
from pathlib import Path
from langchain_text_splitters import RecursiveCharacterTextSplitter


def load_documents():

    project_dir = Path(__file__).resolve().parent.parent
    knowledge_base = project_dir / "data" / "knowledge_base"

    documents = []

    for file_path in knowledge_base.glob("*.md"):

        with open(file_path, "r", encoding="utf-8") as file:
            content = file.read()

        documents.append({
            "source": file_path.name,
            "content": content
        })

    return documents


def split_documents(documents):

    splitter = RecursiveCharacterTextSplitter(
        chunk_size=800,
        chunk_overlap=150,
        separators=["\n## ", "\n### ", "\n\n", "\n", " ", ""]
    )

    chunks = []

    for doc in documents:

        document_chunks = splitter.split_text(doc["content"])

        for index, chunk in enumerate(document_chunks):

            chunks.append({
                "source": doc["source"],
                "chunk_id": index,
                "content": chunk
            })

    return chunks


if __name__ == "__main__":

    docs = load_documents()
    chunks = split_documents(docs)

    print("Total documents:", len(docs))
    print("Total chunks:", len(chunks))

    for chunk in chunks[:5]:

        print("\nSource:", chunk["source"])
        print("Chunk ID:", chunk["chunk_id"])
        print("Content:", chunk["content"][:200])
        print("-" * 50)
