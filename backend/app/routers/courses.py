from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from sqlalchemy import func
from typing import List
from ..database import get_db
from ..models import Course, Instructor, Video, Enrollment, Student
from ..schemas import CourseCreate, CourseResponse
from ..dependencies import get_current_instructor, get_current_student

router = APIRouter(prefix="/courses", tags=["Courses"])


@router.post("/", response_model=CourseResponse)
def create_course(
    course_data: CourseCreate,
    instructor: Instructor = Depends(get_current_instructor),
    db: Session = Depends(get_db)
):
    new_course = Course(
        title=course_data.title,
        instructor_id=instructor.id
    )
    db.add(new_course)
    db.commit()
    db.refresh(new_course)
    
    return {
        "id": new_course.id,
        "title": new_course.title,
        "instructor_id": new_course.instructor_id,
        "instructor_name": instructor.name,
        "created_at": new_course.created_at,
        "video_count": 0,
        "approved_video_count": 0
    }


@router.get("/instructor", response_model=List[CourseResponse])
def get_instructor_courses(
    instructor: Instructor = Depends(get_current_instructor),
    db: Session = Depends(get_db)
):
    courses = db.query(Course).filter(Course.instructor_id == instructor.id).all()
    
    result = []
    for course in courses:
        video_count = db.query(func.count(Video.id)).filter(Video.course_id == course.id).scalar()
        approved_count = db.query(func.count(Video.id)).filter(
            Video.course_id == course.id,
            Video.approved == True
        ).scalar()
        
        result.append({
            "id": course.id,
            "title": course.title,
            "instructor_id": course.instructor_id,
            "instructor_name": instructor.name,
            "created_at": course.created_at,
            "video_count": video_count,
            "approved_video_count": approved_count
        })
    
    return result


@router.get("/approved", response_model=List[CourseResponse])
def get_approved_courses(
    student: Student = Depends(get_current_student),
    db: Session = Depends(get_db),
    search: str = None
):
    # Get courses with at least one approved video
    query = db.query(Course).join(Video).filter(Video.approved == True)
    
    if search:
        query = query.join(Instructor).filter(
            (Course.title.ilike(f"%{search}%")) | 
            (Instructor.name.ilike(f"%{search}%"))
        )
    
    courses = query.distinct().all()
    
    result = []
    for course in courses:
        instructor = db.query(Instructor).filter(Instructor.id == course.instructor_id).first()
        approved_count = db.query(func.count(Video.id)).filter(
            Video.course_id == course.id,
            Video.approved == True
        ).scalar()
        
        # Check if student is enrolled
        is_enrolled = db.query(Enrollment).filter(
            Enrollment.student_id == student.id,
            Enrollment.course_id == course.id
        ).first() is not None
        
        result.append({
            "id": course.id,
            "title": course.title,
            "instructor_id": course.instructor_id,
            "instructor_name": instructor.name if instructor else "Unknown",
            "created_at": course.created_at,
            "video_count": approved_count,
            "approved_video_count": approved_count
        })
    
    return result


@router.get("/{course_id}", response_model=CourseResponse)
def get_course(
    course_id: int,
    db: Session = Depends(get_db)
):
    course = db.query(Course).filter(Course.id == course_id).first()
    
    if not course:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Course not found"
        )
    
    instructor = db.query(Instructor).filter(Instructor.id == course.instructor_id).first()
    video_count = db.query(func.count(Video.id)).filter(Video.course_id == course.id).scalar()
    approved_count = db.query(func.count(Video.id)).filter(
        Video.course_id == course.id,
        Video.approved == True
    ).scalar()
    
    return {
        "id": course.id,
        "title": course.title,
        "instructor_id": course.instructor_id,
        "instructor_name": instructor.name if instructor else "Unknown",
        "created_at": course.created_at,
        "video_count": video_count,
        "approved_video_count": approved_count
    }