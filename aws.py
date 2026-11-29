import boto3
import os
from dotenv import load_dotenv

load_dotenv()

s3 = boto3.client(
    "s3",
    aws_access_key_id=os.getenv("AWS_ACCESS_KEY_ID"),
    aws_secret_access_key=os.getenv("AWS_SECRET_ACCESS_KEY"),
    region_name=os.getenv("AWS_REGION")
)

# PUT OBJECT
s3.put_object(
    Bucket="first-bucket-anas",
    Key="test.txt",
    Body=b"Hello AWS S3"
)

# GET OBJECT
response = s3.get_object(
    Bucket="first-bucket-anas",
    Key="test.txt"
)

print(response["Body"].read().decode())