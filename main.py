import boto3
from datetime import datetime
from dotenv import load_dotenv
from utils.partition import process_partition
from fastapi import FastAPI,Depends
from pydantic import BaseModel
from db.classes import TaskRequest,UploadFile,ProcessFile,Query,UserCreate
from fastapi.middleware.cors import CORSMiddleware
from utils.summarize import summarize_data
from utils.store_in_vector import store_in_vector 
import uvicorn
import os
from db.models import User,ScheduledTask
from sqlalchemy.orm import Session
from db.database import Base,get_db
from agent import getToolAiresponse
from botocore.config import Config
from db.database import engine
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


Base.metadata.create_all(bind=engine)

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


    
    query=req.query


    result =getToolAiresponse(query)


    return {

        "response":result,
        "image":None
    }




@app.post("/create_user")
def create_user(data:UserCreate,db:Session=Depends(get_db)):

    user=User(
        name=data.name,
        email=data.email
    )
    db.add(user)
    db.commit()

    db.refresh(user)


    return {
        "id":user.id,
        "name":user.name,
        "email":user.email

    }






@app.post("/schedule")
def create_task(data:TaskRequest,db:Session=Depends(get_db)):


    task=ScheduledTask(
        task_name=data.task_name,
        run_at=data.run_at,
        status="pending",
        email=data.email,
        task_description=data.task_description

    )


    db.add(task)
    db.commit()
    db.refresh(task)

    db.close()

    return {
        "message": "Task scheduled successfully",
        "task_id": task.id
    }





if __name__=="__main__":
     uvicorn.run("main:app", host="0.0.0.0", port=3000, reload=True,reload_dirs=["."],
        reload_includes=["main.py"],)

    
