import chromadb
collections = chromadb.list_collections()

for col in collections:
    print(col.name)