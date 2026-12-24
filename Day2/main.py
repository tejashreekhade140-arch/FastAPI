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

#This converts object_id into str and display list convert it into a string 
def format_student(student):

    student_collection.find()
    return{
        "id":str(student["_id"]),
        "name":student["name"],
        "email":student["email"],
        "course":student["course"]
    }

#Display All
@app.get("/students")
def read_student():
    students=student_collection.find()
    result=[]
    for student in students:
        result.append(format_student(student))
    return result

#FindOne
@app.get("/students/{student_id}")
def get_student(student_id: str):

    if not ObjectId.is_valid(student_id):
        raise HTTPException(
            status_code=400,
            detail="Invalid student ID"
        )

    student = student_collection.find_one({
        "_id": ObjectId(student_id)
    })

    if student is None:
        raise HTTPException(
            status_code=404,
            detail="Student not found"
        )

    return format_student(student)

@app.put("/students/{student_id}")
def update_student(student_id: str, student: Students):

    if not ObjectId.is_valid(student_id):
        raise HTTPException(
            status_code=400,
            detail="Invalid student ID"
        )

    student_data = student.model_dump()

    result = student_collection.update_one(
        {"_id": ObjectId(student_id)},
        {"$set": student_data}
    )

    if result.matched_count == 0:
        raise HTTPException(
            status_code=404,
            detail="Student not found"
        )

    return {
        "message": "Student details updated successfully"
    }

@app.patch("/students/{student_id}")
def patch_student(student_id: str, student: StudentsUpdate):

    if not ObjectId.is_valid(student_id):
        raise HTTPException(
            status_code=400,
            detail="Invalid student ID"
        )

    # Check whether the student exists
    existing_student = student_collection.find_one({
        "_id": ObjectId(student_id)
    })

    if existing_student is None:
        raise HTTPException(
            status_code=404,
            detail="Student not found"
        )

    # Update only the fields provided
    if student.name is not None:
        student_collection.update_one(
            {"_id": ObjectId(student_id)},
            {"$set": {"name": student.name}}
        )

    if student.email is not None:
        student_collection.update_one(
            {"_id": ObjectId(student_id)},
            {"$set": {"email": student.email}}
        )

    if student.course is not None:
        student_collection.update_one(
            {"_id": ObjectId(student_id)},
            {"$set": {"course": student.course}}
        )

    return {
        "message": "Student details updated successfully"
    }
        
@app.delete("/students/{student_id}")
def delete_student(student_id: str):

    if not ObjectId.is_valid(student_id):
        raise HTTPException(
            status_code=400,
            detail="Invalid student ID"
        )

    result = student_collection.delete_one({
        "_id": ObjectId(student_id)
    })

    if result.deleted_count == 0:
        raise HTTPException(
            status_code=404,
            detail="Student not found"
        )

    return {
        "message": "Student deleted successfully"
    }


