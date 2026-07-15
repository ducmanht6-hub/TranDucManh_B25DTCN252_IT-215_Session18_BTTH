from fastapi import HTTPException
from sqlalchemy.orm import Session

from model import Department, Student, Course, Enrollment


def seed_data(db: Session):

    if db.query(Department).first():
        return

    d1 = Department(name="Information Technology")
    d2 = Department(name="Business")

    db.add_all([d1, d2])
    db.commit()

    s1 = Student(
        full_name="Nguyen Van A",
        status="ACTIVE",
        department_id=d1.id
    )

    s2 = Student(
        full_name="Tran Thi B",
        status="INACTIVE",
        department_id=d2.id
    )

    db.add_all([s1, s2])
    db.commit()

    c1 = Course(name="Python", status="OPEN")
    c2 = Course(name="Database", status="OPEN")
    c3 = Course(name="Java", status="CLOSED")

    db.add_all([c1, c2, c3])
    db.commit()

    e1 = Enrollment(
        student_id=s1.id,
        course_id=c1.id
    )

    db.add(e1)
    db.commit()


def get_student_detail(student_id: int, db: Session):

    student = db.query(Student).filter(Student.id == student_id).first()

    if not student:
        raise HTTPException(404, "Student not found")

    department = db.query(Department).filter(
        Department.id == student.department_id
    ).first()

    enrollments = db.query(Enrollment).filter(
        Enrollment.student_id == student.id
    ).all()

    courses = []

    for enroll in enrollments:
        course = db.query(Course).filter(
            Course.id == enroll.course_id
        ).first()

        if course:
            courses.append({
                "id": course.id,
                "name": course.name,
                "status": course.status
            })

    return {
        "id": student.id,
        "full_name": student.full_name,
        "status": student.status,
        "department": {
            "id": department.id,
            "name": department.name
        },
        "courses": courses
    }


def create_enrollment(data, db: Session):

    student = db.query(Student).filter(
        Student.id == data.student_id
    ).first()

    if not student:
        raise HTTPException(404, "Student not found")

    if student.status != "ACTIVE":
        raise HTTPException(400, "Student is not ACTIVE")

    course = db.query(Course).filter(
        Course.id == data.course_id
    ).first()

    if not course:
        raise HTTPException(404, "Course not found")

    if course.status != "OPEN":
        raise HTTPException(400, "Course is not OPEN")

    exist = db.query(Enrollment).filter(
        Enrollment.student_id == data.student_id,
        Enrollment.course_id == data.course_id
    ).first()

    if exist:
        raise HTTPException(400, "Enrollment already exists")

    enrollment = Enrollment(
        student_id=data.student_id,
        course_id=data.course_id
    )

    db.add(enrollment)
    db.commit()
    db.refresh(enrollment)

    return enrollment