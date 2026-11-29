from langchain_openai import OpenAIEmbeddings
import chromadb
import os 
from dotenv import load_dotenv
load_dotenv()
import json

chroma=chromadb.PersistentClient(path="./chroma_db_storage")

zorvex_collections = chroma.get_or_create_collection(
    name="zorvex-technology"
)
embedding_model=OpenAIEmbeddings(
    model=os.getenv("EMBEDDING_MODEL"),
    api_key=os.getenv("OPENROUTER_API_KEY"),
    base_url="https://openrouter.ai/api/v1",
    check_embedding_ctx_length=False,
)


def store_in_vector(data):
    for item in data:
        page_content=item["page_content"]
        meta_data=item["metadata"]
        id=item["metadata"]["element_id"]
        # first remove filename from the metadata
        meta_data.pop("filename", None)

        vector=embedding_model.embed_query(page_content)
        zorvex_collections.add(
            ids=[id],
            documents=[page_content],
            metadatas=[meta_data],
            embeddings=[vector],
        )
    return {
        "message":"stored in vector db finally "

    }


        

