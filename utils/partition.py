from langchain_unstructured import UnstructuredLoader
import io 
import os 
import json
import time
def process_partition(pdf_bytes):

    try:
        pdf_stream=io.BytesIO(pdf_bytes)
        pdf_stream.name=f"{time.time()}.pdf"
        loader=UnstructuredLoader(
            file=pdf_stream,
            partition_via_api=True,
            api_key=os.getenv("UNSTRUCTURED_API_KEY"),
            strategy="hi_res",
            extract_image_block_types=["Image","Table"],
            infer_table_structure=True,

        )

        docs=loader.load()

        data=[]
        for doc in docs:
            data.append({
                "page_content":doc.page_content,
                "metadata":dict(doc.metadata)
            }
            )

        with open("partition.json","w",encoding="utf-8")as f:
            json.dump(data,f,ensure_ascii=False,indent=2)
        return {
            "message":"Successfully partitioned PDF",
            "data":data
        }
    except Exception as e:

        return {
            "message":f"error in partitioning {e}"
        }
