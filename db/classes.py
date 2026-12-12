
from pydantic import BaseModel
from datetime import datetime
class TaskRequest(BaseModel):
    task_name: str
    run_at: datetime
    email:str
    task_description:str

class UploadFile(BaseModel):
    filename:str
    filetype:str

class ProcessFile(BaseModel):
    key:str


class Query(BaseModel):
    query:str


class UserCreate(BaseModel):
    name: str
    email: str
