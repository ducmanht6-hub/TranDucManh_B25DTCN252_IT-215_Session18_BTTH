from fastapi import FastAPI, Depends, status
from sqlalchemy.orm import Session

from database import engine, Base, SessionLocal, get_db
from schema import EnrollmentCreate
import service

Base.metadata.create_all(bind=engine)

app = FastAPI(title="Training Center API")


db = SessionLocal()
service.seed_data(db)
db.close()


@app.get("/")
def home():
    return {"message": "Training Center API"}


@app.get("/students/{student_id}")
def get_student(student_id: int, db: Session = Depends(get_db)):
    return service.get_student_detail(student_id, db)


@app.post("/enrollments", status_code=status.HTTP_201_CREATED)
def create_enrollment(
    enrollment: EnrollmentCreate,
    db: Session = Depends(get_db)
):
    return service.create_enrollment(enrollment, db)