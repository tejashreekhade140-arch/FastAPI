from fastapi import FastAPI, HTTPException
import mysql.connector
from pydantic import BaseModel

class Student(BaseModel): 
    name :str
    email:str
    course:str

#It connect data to mysql db 
def get_db_connection():
    connection=mysql.connector.connect(
        host="localhost",
        user="root",
        password="root",
        database="student_db"
    )
    return connection

app=FastAPI()

@app.get("/")
def Home():
    return{
        "result":"Welcome to Home"
    }

#Check Connection 
@app.get("/health")
def Healthcheck():
    try:
        connection=get_db_connection() #stored in a connection variable
        if connection.is_connected(): #Boolean method is_connected
            connection.close()  #close the connection 

            return{
                "Status":"success",
                "message":"MYSQL connected successfully",
            }
    except mysql.connector.Error as error: #excepet (E as error) -Globle exception 
        return{ 
            "Status":"error",
            "message":str(error),
        }

@app.post("/students",status_code=201)#201 request and resorse created succ 
def create_student(student:Student):
    connection=get_db_connection()
    cursor=connection.cursor() #cursor is pointer points last location

    query="""
    Insert into students(name,email,course)
    values(%s,%s,%s)
    """
    values=( #it gets data from postman and store it tuple values
        student.name,
        student.email,
        student.course
    )
    cursor.execute(query,values) #pass the query and values to execute 

    connection.commit() #stores values in database -acid property

    student_id=cursor.lastrowid #saves last row id in cursor and then student_id

    cursor.close()

    return{
        "status":"Successfully created",
        "message":student_id #return id 
    }
#read the data from database
@app.get("/students")
def read_student():#student_id is match above route

    connection=get_db_connection()
    cursor=connection.cursor(dictionary=True)#cursor create dictionary type 

    query="select * from students"

    cursor.execute(query)
    students=cursor.fetchall() #fetch data from database and store is into a cursor and then students variable

    cursor.close() 
    connection.close()

    return{
        "students":students #return data 
    }

#get perticular record for update 
@app.get("/students/{student_id}")
def read_student(student_id:int):#student_id is match above route

    connection=get_db_connection()
    cursor=connection.cursor(dictionary=True)#cursor create dictionary type 
    
    query="select * from students where id =%s"

    cursor.execute(query,(student_id,))#student_id pass in dict
    students=cursor.fetchone() #fetch only one data from database and store is into a cursor and then students variable

    cursor.close() 
    connection.close()
    if students is None:
        raise HTTPException(
            status_code=404, 
            detail="Student not found"
        )

    return{
        "students":students #return data 
    }
@app.put("/students/{student_id}")
def update_students(student_id:int,student:Student):
    connection=get_db_connection()
    cursor=connection.cursor()

    query="""
        UPDATE students
        SET name=%s, email=%s, course=%s
        WHERE id=%s
    """

    values=(
        student.name,
        student.email,
        student.course,
        student_id
    )

    cursor.execute(query,values)

    updated_row=cursor.rowcount

    connection.commit()

    cursor.close()
    connection.close()

    if updated_row == 0:
        raise HTTPException(
            status_code=404, 
            detail="Student not found"
        )

    return{
        "status":"Updated successfully"  
    }
