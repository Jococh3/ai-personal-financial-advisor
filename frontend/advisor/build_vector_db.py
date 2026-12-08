from pathlib import Path
import chromadb

client = chromadb.PersistentClient(path="chroma_db")

collection = client.get_or_create_collection(
    name="financial_knowledge"
)

knowledge_dir = Path("advisor/knowledge")

for file in knowledge_dir.glob("*.md"):

    text = file.read_text(encoding="utf-8")

    collection.add(
        documents=[text],
        ids=[file.stem]
    )

print("Knowledge loaded successfully!")