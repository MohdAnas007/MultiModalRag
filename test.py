
import os 
from langchain_openai import OpenAIEmbeddings
from utils.store_in_vector import zorvex_collections
import base64
embedding_model=OpenAIEmbeddings(
    model=os.getenv("EMBEDDING_MODEL"),
    api_key=os.getenv("OPENROUTER_API_KEY"),
    base_url="https://openrouter.ai/api/v1",
    check_embedding_ctx_length=False,
)



query="What are rooftop photovoltaic arrays?"
vector=embedding_model.embed_query(query)

result=zorvex_collections.query(
    query_embeddings=[vector],
    n_results=3,
)

context=[]
meta=[]
image=[]
docs=result["documents"][0]
metadatas=result["metadatas"][0]
for doc in docs:
    context.append(doc)
    
for metadata in metadatas:
    if "image_base64" in metadata:
        image.append(metadata["image_base64"])
    else:
        meta.append(metadata)
        
if len(image)>0:
    image_base64=image[0]
    image_bytes=base64.b64decode(image_base64)
    print(context)
    with open("image.jpg","wb")as f:
        f.write(image_bytes)

