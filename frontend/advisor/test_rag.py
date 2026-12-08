from rag import load_documents

docs = load_documents()

for doc in docs:
    print(doc["name"])