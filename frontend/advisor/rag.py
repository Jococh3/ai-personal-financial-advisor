from pathlib import Path

def load_documents():

    knowledge_dir = Path(__file__).parent / "knowledge"

    documents = []

    for file in knowledge_dir.glob("*.md"):

        with open(file, "r", encoding="utf-8") as f:

            documents.append({
                "name": file.name,
                "content": f.read()
            })

    return documents

import chromadb

client = chromadb.PersistentClient(path="chroma_db")

collection = client.get_or_create_collection(
    name="financial_knowledge"
)

def search_knowledge(question):

    results = collection.query(
        query_texts=[question],
        n_results=1
    )

    return results