from fastapi import FastAPI,HTTPException
from pydantic import BaseModel
from pymongo import MongoClient #pip install pymongo
from bson import ObjectId

app=FastAPI()

class Students(BaseModel): #
    name:str 
    email:str
    course:str

class StudentsUpdate(BaseModel):
    name:str | None=None
    email:str  | None=None
    course:str  | None=None

#client stored all connection host
client=MongoClient("mongodb://localhost:27017/")
db=client["Student_db"]  # stores database
student_collection=db["students"] #stores collection connection

@app.get("/")
def Home():
    return{
        "result":"Welcome to Home"
    }

@app.get("/health")
def db_check(): 
    try:    #client stores all connections 
        client.admin.command("ping")
        return{
            "message":"MongoDB connected Successfully"
        }
    except Exception as e: #handle the exception 
        return{
            "message":"MongoDB connections Failed",
            "error":str(e)
        }

@app.post("/students",status_code=201) #new response create 201 
def create_students(student:Students): #in student object getss data from postman check variables same as postman pass and then executes 
    
    # model_dump-searlize object and convert into dictionary
    student_data=student.model_dump() # it also converts data into dictionary format

    #it converts object data into a dictionary to pass tha mongoDB
    # student_data={ 
    #     "name":student.name,
    #     "email":student.email,
    #     "course":student.course,   
    # }

    #in student_collection stores collection then execute query
    result = student_collection.insert_one(student_data) # OR # student_collection.insert_Many({"name":student.name,"email":student.email,"course":student.course})

    return{
        
        "message":"Data Inserted Successfully",
        "result":str(result.inserted_id)
    }



        



