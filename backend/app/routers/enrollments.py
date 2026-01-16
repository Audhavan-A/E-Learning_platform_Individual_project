
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
from ..database import get_db
from ..models import Enrollment, Course, Student, Video
from ..schemas import EnrollmentCreate, EnrollmentResponse
from ..dependencies import get_current_student

router = APIRouter(prefix="/enrollments", tags=["Enrollments"])


@router.post("/", response_model=EnrollmentResponse)
def enroll_in_course(
    enrollment_data: EnrollmentCreate,
    student: Student = Depends(get_current_student),
    db: Session = Depends(get_db)
):
    # Check if course exists and has approved videos
    course = db.query(Course).filter(Course.id == enrollment_data.course_id).first()
    
    if not course:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Course not found"
        )
    
    # Check if already enrolled
    existing_enrollment = db.query(Enrollment).filter(
        Enrollment.student_id == student.id,
        Enrollment.course_id == enrollment_data.course_id
    ).first()
    
    if existing_enrollment:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Already enrolled in this course"
        )
    
    # Create enrollment
    new_enrollment = Enrollment(
        student_id=student.id,
        course_id=enrollment_data.course_id
    )
    db.add(new_enrollment)
    db.commit()
    db.refresh(new_enrollment)
    
    return new_enrollment


@router.get("/my-courses", response_model=List[EnrollmentResponse])
def get_my_enrollments(
    student: Student = Depends(get_current_student),
    db: Session = Depends(get_db)
):
    enrollments = db.query(Enrollment).filter(Enrollment.student_id == student.id).all()
    return enrollments


@router.get("/check/{course_id}")
def check_enrollment(
    course_id: int,
    student: Student = Depends(get_current_student),
    db: Session = Depends(get_db)
):
    enrollment = db.query(Enrollment).filter(
        Enrollment.student_id == student.id,
        Enrollment.course_id == course_id
    ).first()
    
    return {"enrolled": enrollment is not None}

