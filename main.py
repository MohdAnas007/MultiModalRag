import boto3
from dotenv import load_dotenv
from utils.partition import process_partition
from fastapi import FastAPI
from pydantic import BaseModel
from fastapi.middleware.cors import CORSMiddleware
from utils.summarize import summarize_data
from utils.store_in_vector import store_in_vector 
import uvicorn
import os
import base64
from generateAiResponse import getAiResponse
from botocore.config import Config
from query import handleQuery
load_dotenv()
s3=boto3.client(
    "s3",
    region_name=os.getenv("AWS_REGION"),
    aws_access_key_id=os.getenv("AWS_ACCESS_KEY_ID"),
    aws_secret_access_key=os.getenv("AWS_SECRET_ACCESS_KEY"),
    config=Config(
        signature_version="s3v4",
        s3={"addressing_style": "virtual"}
    )
)

mybucket=os.getenv("S3_BUCKET_NAME")


app=FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "https://ragfrontend-1.onrender.com"
    ],
     allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class UploadFile(BaseModel):
    filename:str
    filetype:str

class ProcessFile(BaseModel):
    key:str


class Query(BaseModel):
    query:str
@app.get("/")
def root():
    return {
        "message":"Backend is running "

    }


@app.post("/upload")
def upload(req:UploadFile):


    try:
        filename=req.filename
        filetype=req.filetype


        key=f"pdf/${filename}"


        url=s3.generate_presigned_url(
            ClientMethod="put_object",
            Params={
                "Bucket":mybucket,
                "Key":key,
               "ContentType": "application/pdf"

            },
            ExpiresIn=2000
        )


        return {
            "message": "Presigned URL generated successfully",
            "url": url,
            "key": key
        }

    except Exception as e:
        print(e)

        return {
            "message":"Failed to generate presigned url"
        }



@app.post("/process")
async def process(request:ProcessFile):

    try:  
        response = s3.get_object(
            Bucket=os.getenv("S3_BUCKET_NAME"),
            Key=request.key,
        )
        pdf_bytes = response["Body"].read()


        response = process_partition(pdf_bytes)
        partitioned_data=response["data"]


        result=await summarize_data(partitioned_data)

        response=store_in_vector(result["data"])

        return {
            "message":"processing pdf"
        }
      

       
    except Exception as e:
        print(f"error occured {e}")
        return {
            "message":"error in processing",
            "error":f"{e}"
        }


@app.post("/query")
async def query(req:Query):

    os.makedirs("./images", exist_ok=True)

    query=req.query
    result=handleQuery(query)
    
    context=result["Context"]
    image=result["Images"]
    if len(image)>0:
        print("image found in the chunks ")



    for idx, img in enumerate(image):
        image_bytes=base64.b64decode(img)
        with open(f"./images/image_{idx}.png","wb")as f:
            f.write(image_bytes)



    Airesponse=getAiResponse(context,query,image)


    if image:
        return {
            "response":Airesponse,
            "image":image
        }

    
    return {

        "response":Airesponse,
        "image":None
    }

if __name__=="__main__":
     uvicorn.run("main:app", host="0.0.0.0", port=3000, reload=True,reload_dirs=["."],
        reload_includes=["main.py"],)

    
