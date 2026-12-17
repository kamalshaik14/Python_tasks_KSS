# ============================================================
# 🎓 FastAPI STUDENT APP - MongoDB Atlas + MongoEngine
# pip install fastapi uvicorn mongoengine pymongo certifi
# ============================================================
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from mongoengine import connect, Document, IntField, StringField, FloatField

# ------------------------------------------------------------
# 🚀 FastAPI App
# ------------------------------------------------------------
app = FastAPI()

# ------------------------------------------------------------
# 🌐 MongoDB Atlas Connection
# ------------------------------------------------------------
MONGO_URL = "mongodb+srv://kamalshaik1114_db_user:LoXcZwe3wepB7LXm@cluster0.yxxz1le.mongodb.net/student_db?retryWrites=true&w=majority"
'''
mongodb+srv://username:password@clustername.xxxxx.mongodb.net/student_db?retryWrites=true&w=majority
│              │        │        │                              │
│              │        │        │                              └── Database name
│              │        │        └──────────────────────────────── Cluster URL
│              │        └───────────────────────────────────────── Password
│              └────────────────────────────────────────────────── Username
└───────────────────────────────────────────────────────────────── MongoDB protocol
'''
import certifi
connect(host=MONGO_URL, tlsCAFile=certifi.where())

# ------------------------------------------------------------
# 🧱 MongoDB Model (Like SQLAlchemy Model)
# ------------------------------------------------------------
class StudentDB(Document):
    id = IntField(primary_key=True)
    name = StringField(required=True)
    department = StringField(default="")
    year = IntField(default=1)
    marks = FloatField(default=0.0)

    meta = {
        "collection": "students"
    }

# ------------------------------------------------------------
# 🧾 Pydantic Schema
# ------------------------------------------------------------
class Student(BaseModel):
    id: int
    name: str
    department: str = ""
    year: int = 1
    marks: float = 0.0

# ------------------------------------------------------------
# 🏠 Home Route
# ------------------------------------------------------------
@app.get("/")
def home():
    return {"message": "Student Management System 🎓"}

# ------------------------------------------------------------
# ✅ 1. ADD STUDENT
# ------------------------------------------------------------
@app.post("/students")
def add_student(student: Student):

    # Check duplicate ID
    existing = StudentDB.objects(id=student.id).first()

    if existing:
        raise HTTPException(
            status_code=400,
            detail="ID already exists"
        )

    new_student = StudentDB(
        id=student.id,
        name=student.name,
        department=student.department,
        year=student.year,
        marks=student.marks
    )

    new_student.save()

    return {
        "message": "Student added",
        "data": student
    }

# ------------------------------------------------------------
# ✅ 2. READ ALL STUDENTS
# ------------------------------------------------------------
@app.get("/students")
def get_all_students():

    students = StudentDB.objects()

    data = []

    for s in students:
        data.append({
            "id": s.id,
            "name": s.name,
            "department": s.department,
            "year": s.year,
            "marks": s.marks
        })

    return {
        "count": len(data),
        "data": data
    }

# ------------------------------------------------------------
# ✅ 3. READ SINGLE STUDENT
# ------------------------------------------------------------
@app.get("/students/{student_id}")
def get_student(student_id: int):

    s = StudentDB.objects(id=student_id).first()

    if not s:
        raise HTTPException(
            status_code=404,
            detail="Student not found"
        )

    return {
        "id": s.id,
        "name": s.name,
        "department": s.department,
        "year": s.year,
        "marks": s.marks
    }

# ------------------------------------------------------------
# ✅ 4. UPDATE STUDENT
# ------------------------------------------------------------
@app.put("/students/{student_id}")
def update_student(student_id: int, updated: Student):

    s = StudentDB.objects(id=student_id).first()

    if not s:
        raise HTTPException(
            status_code=404,
            detail="Student not found"
        )

    s.name = updated.name
    s.department = updated.department
    s.year = updated.year
    s.marks = updated.marks

    s.save()

    return {
        "message": "Student updated successfully"
    }

# ------------------------------------------------------------
# ✅ 5. DELETE STUDENT
# ------------------------------------------------------------
@app.delete("/students/{student_id}")
def delete_student(student_id: int):

    s = StudentDB.objects(id=student_id).first()

    if not s:
        raise HTTPException(
            status_code=404,
            detail="Student not found"
        )

    s.delete()

    return {
        "message": "Student deleted successfully"
    }