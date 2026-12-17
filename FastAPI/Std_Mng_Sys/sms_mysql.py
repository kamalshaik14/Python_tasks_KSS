# ============================================================
# 🎓 FastAPI Student Management System (CRUD) - MySQL Version
# pip install fastapi uvicorn sqlalchemy pymysql
# Run: uvicorn student_mysql:app --reload
# ============================================================

from typing import Optional, List

from fastapi import FastAPI, HTTPException, Depends
from pydantic import BaseModel, ConfigDict
from sqlalchemy import create_engine, Column, Integer, String
from sqlalchemy.orm import declarative_base, sessionmaker, Session

# ------------------------------------------------------------
# 🚀 App
# ------------------------------------------------------------
app = FastAPI()

# ------------------------------------------------------------
# 🗄️ MySQL Configuration
# ------------------------------------------------------------
DATABASE_URL = "mysql+pymysql://root:root@localhost:3306/student_db"

'''
Before running, create the database once in MySQL:
    CREATE DATABASE student_db;
'''

engine = create_engine(DATABASE_URL)

SessionLocal = sessionmaker(bind=engine)

Base = declarative_base()

# ------------------------------------------------------------
# 🧱 Table Model
# ------------------------------------------------------------
class StudentDB(Base):
    __tablename__ = "students"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    name = Column(String(100), nullable=False)
    age = Column(Integer, nullable=False)
    email = Column(String(150), unique=True, nullable=False)
    course = Column(String(100), nullable=False)
    year = Column(Integer, default=1)

# Create table
Base.metadata.create_all(bind=engine)

# ------------------------------------------------------------
# 🧾 Schemas (Pydantic)
# ------------------------------------------------------------
class StudentCreate(BaseModel):
    name: str
    age: int
    email: str
    course: str
    year: int = 1

class StudentUpdate(BaseModel):
    name: Optional[str] = None
    age: Optional[int] = None
    email: Optional[str] = None
    course: Optional[str] = None
    year: Optional[int] = None

class StudentOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    age: int
    email: str
    course: str
    year: int

# ------------------------------------------------------------
# 🔌 DB Dependency
# ------------------------------------------------------------
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# ------------------------------------------------------------
# 🏠 Home
# ------------------------------------------------------------
@app.get("/")
def home():
    return {"message": "FastAPI + MySQL Student Management 🎓"}

# ------------------------------------------------------------
# ✅ CREATE
# ------------------------------------------------------------
@app.post("/students", response_model=dict)
def create_student(student: StudentCreate, db: Session = Depends(get_db)):
    existing = db.query(StudentDB).filter(StudentDB.email == student.email).first()
    if existing:
        raise HTTPException(status_code=400, detail="Email already exists")

    new_student = StudentDB(**student.model_dump())

    db.add(new_student)
    db.commit()
    db.refresh(new_student)

    return {"message": "Created", "data": StudentOut.model_validate(new_student)}

# ------------------------------------------------------------
# ✅ READ ALL (optional filter by course / year)
# ------------------------------------------------------------
@app.get("/students", response_model=dict)
def get_all(course: Optional[str] = None, year: Optional[int] = None,
            db: Session = Depends(get_db)):
    query = db.query(StudentDB)

    if course:
        query = query.filter(StudentDB.course == course)
    if year:
        query = query.filter(StudentDB.year == year)

    students = query.all()
    return {
        "count": len(students),
        "data": [StudentOut.model_validate(s) for s in students],
    }

# ------------------------------------------------------------
# ✅ READ ONE
# ------------------------------------------------------------
@app.get("/students/{student_id}", response_model=StudentOut)
def get_one(student_id: int, db: Session = Depends(get_db)):
    student = db.query(StudentDB).filter(StudentDB.id == student_id).first()

    if not student:
        raise HTTPException(status_code=404, detail="Student not found")

    return student

# ------------------------------------------------------------
# ✅ UPDATE (only the fields you send are changed)
# ------------------------------------------------------------
@app.put("/students/{student_id}", response_model=dict)
def update(student_id: int, updated: StudentUpdate, db: Session = Depends(get_db)):
    student = db.query(StudentDB).filter(StudentDB.id == student_id).first()

    if not student:
        raise HTTPException(status_code=404, detail="Student not found")

    if updated.email and updated.email != student.email:
        dup = db.query(StudentDB).filter(StudentDB.email == updated.email).first()
        if dup:
            raise HTTPException(status_code=400, detail="Email already exists")

    for field, value in updated.model_dump(exclude_unset=True).items():
        setattr(student, field, value)

    db.commit()
    db.refresh(student)

    return {"message": "Updated", "data": StudentOut.model_validate(student)}

# ------------------------------------------------------------
# ✅ DELETE
# ------------------------------------------------------------
@app.delete("/students/{student_id}")
def delete(student_id: int, db: Session = Depends(get_db)):
    student = db.query(StudentDB).filter(StudentDB.id == student_id).first()

    if not student:
        raise HTTPException(status_code=404, detail="Student not found")

    db.delete(student)
    db.commit()

    return {"message": "Deleted"}