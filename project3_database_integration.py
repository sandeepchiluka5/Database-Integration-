from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from sqlalchemy import create_engine, Column, Integer, String
from sqlalchemy.orm import declarative_base, sessionmaker

DATABASE_URL = "sqlite:///students.db"

engine = create_engine(
    DATABASE_URL,
    connect_args={"check_same_thread": False}
)

SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine
)

Base = declarative_base()

class StudentDB(Base):
    __tablename__ = "students"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    email = Column(String, unique=True, nullable=False)
    course = Column(String, nullable=False)

Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Project 3 Database Integration",
    description="CRUD Application with SQLite",
    version="1.0"
)

class Student(BaseModel):
    name: str
    email: str
    course: str

@app.get("/")
def home():
    return {"project": "Database Integration", "status": "running"}

@app.post("/students")
def create_student(student: Student):
    db = SessionLocal()

    existing = db.query(StudentDB).filter(
        StudentDB.email == student.email
    ).first()

    if existing:
        db.close()
        raise HTTPException(status_code=400, detail="Email already exists")

    new_student = StudentDB(
        name=student.name,
        email=student.email,
        course=student.course
    )

    db.add(new_student)
    db.commit()
    db.refresh(new_student)

    result = {
        "id": new_student.id,
        "name": new_student.name,
        "email": new_student.email,
        "course": new_student.course
    }

    db.close()
    return result

@app.get("/students")
def get_students():
    db = SessionLocal()
    students = db.query(StudentDB).all()

    result = []
    for s in students:
        result.append({
            "id": s.id,
            "name": s.name,
            "email": s.email,
            "course": s.course
        })

    db.close()
    return result

@app.get("/students/{student_id}")
def get_student(student_id: int):
    db = SessionLocal()

    student = db.query(StudentDB).filter(
        StudentDB.id == student_id
    ).first()

    if not student:
        db.close()
        raise HTTPException(status_code=404, detail="Student not found")

    result = {
        "id": student.id,
        "name": student.name,
        "email": student.email,
        "course": student.course
    }

    db.close()
    return result

@app.put("/students/{student_id}")
def update_student(student_id: int, student: Student):
    db = SessionLocal()

    existing = db.query(StudentDB).filter(
        StudentDB.id == student_id
    ).first()

    if not existing:
        db.close()
        raise HTTPException(status_code=404, detail="Student not found")

    existing.name = student.name
    existing.email = student.email
    existing.course = student.course

    db.commit()
    db.refresh(existing)

    db.close()

    return {
        "message": "Student updated",
        "student": {
            "id": existing.id,
            "name": existing.name,
            "email": existing.email,
            "course": existing.course
        }
    }

@app.delete("/students/{student_id}")
def delete_student(student_id: int):
    db = SessionLocal()

    student = db.query(StudentDB).filter(
        StudentDB.id == student_id
    ).first()

    if not student:
        db.close()
        raise HTTPException(status_code=404, detail="Student not found")

    db.delete(student)
    db.commit()
    db.close()

    return {"message": "Student deleted successfully"}

@app.get("/health")
def health():
    return {
        "database": "connected",
        "status": "healthy"
    }
