from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from sqlalchemy import func
from typing import List
import os

from ..database import get_db
from ..models import (
    Course,
    Video,
    Instructor,
    Student,
    User,
    Enrollment,
    VideoProgress
)
from ..schemas import VideoApprovalRequest, AdminCourseResponse, AdminVideoResponse
from ..dependencies import get_current_admin

router = APIRouter(prefix="/admin", tags=["Admin"])

UPLOAD_DIR = "uploads"


# ======================================================
# GET ALL COURSES
# ======================================================
@router.get("/courses", response_model=List[AdminCourseResponse])
def get_all_courses(
    admin: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    courses = db.query(Course).all()
    result = []

    for course in courses:
        instructor = db.query(Instructor).filter(
            Instructor.id == course.instructor_id
        ).first()

        total_videos = db.query(func.count(Video.id)).filter(
            Video.course_id == course.id
        ).scalar()

        pending_videos = db.query(func.count(Video.id)).filter(
            Video.course_id == course.id,
            Video.approved == False
        ).scalar()

        approved_videos = db.query(func.count(Video.id)).filter(
            Video.course_id == course.id,
            Video.approved == True
        ).scalar()

        result.append({
            "id": course.id,
            "title": course.title,
            "instructor_name": instructor.name if instructor else "Unknown",
            "total_videos": total_videos,
            "pending_videos": pending_videos,
            "approved_videos": approved_videos
        })

    return result


# ======================================================
# GET ALL VIDEOS
# ======================================================
@router.get("/videos", response_model=List[AdminVideoResponse])
def get_all_videos(
    admin: User = Depends(get_current_admin),
    db: Session = Depends(get_db),
    pending_only: bool = False
):
    query = db.query(Video)
    if pending_only:
        query = query.filter(Video.approved == False)

    videos = query.all()
    result = []

    for video in videos:
        course = db.query(Course).filter(
            Course.id == video.course_id
        ).first()

        instructor = (
            db.query(Instructor)
            .filter(Instructor.id == course.instructor_id)
            .first()
            if course else None
        )

        result.append({
            "id": video.id,
            "course_id": video.course_id,
            "course_title": course.title if course else "Unknown",
            "instructor_name": instructor.name if instructor else "Unknown",
            "title": video.title,
            "filename": video.filename,
            "approved": video.approved,
            "uploaded_at": video.uploaded_at
        })

    return result


# ======================================================
# APPROVE / REJECT VIDEO
# ======================================================
@router.post("/approve-video")
def approve_or_reject_video(
    approval_data: VideoApprovalRequest,
    admin: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    video = db.query(Video).filter(
        Video.id == approval_data.video_id
    ).first()

    if not video:
        raise HTTPException(status_code=404, detail="Video not found")

    video.approved = approval_data.approved
    db.commit()

    return {
        "message": f"Video {'approved' if approval_data.approved else 'rejected'} successfully",
        "video_id": video.id,
        "approved": video.approved
    }


# ======================================================
# DELETE VIDEO (DB + FILE + PROGRESS)
# ======================================================
@router.delete("/videos/{video_id}")
def delete_video(
    video_id: int,
    admin: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    video = db.query(Video).filter(Video.id == video_id).first()
    if not video:
        raise HTTPException(status_code=404, detail="Video not found")

    # Delete progress
    db.query(VideoProgress).filter(
        VideoProgress.video_id == video_id
    ).delete()

    # Delete file
    file_path = os.path.join(UPLOAD_DIR, video.filename)
    if os.path.exists(file_path):
        os.remove(file_path)

    db.delete(video)
    db.commit()

    return {"message": "Video deleted successfully"}


# ======================================================
# DELETE COURSE (VIDEOS + FILES + ENROLLMENTS)
# ======================================================
@router.delete("/courses/{course_id}")
def delete_course(
    course_id: int,
    admin: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    course = db.query(Course).filter(
        Course.id == course_id
    ).first()

    if not course:
        raise HTTPException(status_code=404, detail="Course not found")

    videos = db.query(Video).filter(
        Video.course_id == course_id
    ).all()

    for video in videos:
        db.query(VideoProgress).filter(
            VideoProgress.video_id == video.id
        ).delete()

        file_path = os.path.join(UPLOAD_DIR, video.filename)
        if os.path.exists(file_path):
            os.remove(file_path)

        db.delete(video)

    db.query(Enrollment).filter(
        Enrollment.course_id == course_id
    ).delete()

    db.delete(course)
    db.commit()

    return {"message": "Course deleted successfully"}


# ======================================================
# DELETE STUDENT (USER + ENROLLMENTS + PROGRESS)
# ======================================================
@router.delete("/students/{student_id}")
def delete_student(
    student_id: int,
    admin: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    student = db.query(Student).filter(
        Student.id == student_id
    ).first()

    if not student:
        raise HTTPException(status_code=404, detail="Student not found")

    db.query(VideoProgress).filter(
        VideoProgress.student_id == student.id
    ).delete()

    db.query(Enrollment).filter(
        Enrollment.student_id == student.id
    ).delete()

    user = db.query(User).filter(
        User.id == student.user_id
    ).first()

    db.delete(student)
    if user:
        db.delete(user)

    db.commit()

    return {"message": "Student deleted successfully"}


# ======================================================
# DELETE INSTRUCTOR (COURSES + VIDEOS + USER)
# ======================================================
@router.delete("/instructors/{instructor_id}")
def delete_instructor(
    instructor_id: int,
    admin: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    instructor = db.query(Instructor).filter(
        Instructor.id == instructor_id
    ).first()

    if not instructor:
        raise HTTPException(status_code=404, detail="Instructor not found")

    courses = db.query(Course).filter(
        Course.instructor_id == instructor.id
    ).all()

    for course in courses:
        videos = db.query(Video).filter(
            Video.course_id == course.id
        ).all()

        for video in videos:
            db.query(VideoProgress).filter(
                VideoProgress.video_id == video.id
            ).delete()

            file_path = os.path.join(UPLOAD_DIR, video.filename)
            if os.path.exists(file_path):
                os.remove(file_path)

            db.delete(video)

        db.query(Enrollment).filter(
            Enrollment.course_id == course.id
        ).delete()

        db.delete(course)

    user = db.query(User).filter(
        User.id == instructor.user_id
    ).first()

    db.delete(instructor)
    if user:
        db.delete(user)

    db.commit()

    return {"message": "Instructor deleted successfully"}

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from sqlalchemy import func
from typing import List
import os

from ..database import get_db
from ..models import (
    Course,
    Video,
    Instructor,
    Student,
    User,
    Enrollment,
    VideoProgress
)
from ..schemas import VideoApprovalRequest, AdminCourseResponse, AdminVideoResponse
from ..dependencies import get_current_admin

router = APIRouter(prefix="/admin", tags=["Admin"])

UPLOAD_DIR = "uploads"


# ======================================================
# GET ALL COURSES
# ======================================================
@router.get("/courses", response_model=List[AdminCourseResponse])
def get_all_courses(
    admin: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    courses = db.query(Course).all()
    result = []

    for course in courses:
        instructor = db.query(Instructor).filter(
            Instructor.id == course.instructor_id
        ).first()

        total_videos = db.query(func.count(Video.id)).filter(
            Video.course_id == course.id
        ).scalar()

        pending_videos = db.query(func.count(Video.id)).filter(
            Video.course_id == course.id,
            Video.approved == False
        ).scalar()

        approved_videos = db.query(func.count(Video.id)).filter(
            Video.course_id == course.id,
            Video.approved == True
        ).scalar()

        result.append({
            "id": course.id,
            "title": course.title,
            "instructor_name": instructor.name if instructor else "Unknown",
            "total_videos": total_videos,
            "pending_videos": pending_videos,
            "approved_videos": approved_videos
        })

    return result


# ======================================================
# GET ALL VIDEOS
# ======================================================
@router.get("/videos", response_model=List[AdminVideoResponse])
def get_all_videos(
    admin: User = Depends(get_current_admin),
    db: Session = Depends(get_db),
    pending_only: bool = False
):
    query = db.query(Video)
    if pending_only:
        query = query.filter(Video.approved == False)

    videos = query.all()
    result = []

    for video in videos:
        course = db.query(Course).filter(
            Course.id == video.course_id
        ).first()

        instructor = (
            db.query(Instructor)
            .filter(Instructor.id == course.instructor_id)
            .first()
            if course else None
        )

        result.append({
            "id": video.id,
            "course_id": video.course_id,
            "course_title": course.title if course else "Unknown",
            "instructor_name": instructor.name if instructor else "Unknown",
            "title": video.title,
            "filename": video.filename,
            "approved": video.approved,
            "uploaded_at": video.uploaded_at
        })

    return result


# ======================================================
# APPROVE / REJECT VIDEO
# ======================================================
@router.post("/approve-video")
def approve_or_reject_video(
    approval_data: VideoApprovalRequest,
    admin: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    video = db.query(Video).filter(
        Video.id == approval_data.video_id
    ).first()

    if not video:
        raise HTTPException(status_code=404, detail="Video not found")

    video.approved = approval_data.approved
    db.commit()

    return {
        "message": f"Video {'approved' if approval_data.approved else 'rejected'} successfully",
        "video_id": video.id,
        "approved": video.approved
    }


# ======================================================
# DELETE VIDEO (DB + FILE + PROGRESS)
# ======================================================
@router.delete("/videos/{video_id}")
def delete_video(
    video_id: int,
    admin: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    video = db.query(Video).filter(Video.id == video_id).first()
    if not video:
        raise HTTPException(status_code=404, detail="Video not found")

    # Delete progress
    db.query(VideoProgress).filter(
        VideoProgress.video_id == video_id
    ).delete()

    # Delete file
    file_path = os.path.join(UPLOAD_DIR, video.filename)
    if os.path.exists(file_path):
        os.remove(file_path)

    db.delete(video)
    db.commit()

    return {"message": "Video deleted successfully"}


# ======================================================
# DELETE COURSE (VIDEOS + FILES + ENROLLMENTS)
# ======================================================
@router.delete("/courses/{course_id}")
def delete_course(
    course_id: int,
    admin: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    course = db.query(Course).filter(
        Course.id == course_id
    ).first()

    if not course:
        raise HTTPException(status_code=404, detail="Course not found")

    videos = db.query(Video).filter(
        Video.course_id == course_id
    ).all()

    for video in videos:
        db.query(VideoProgress).filter(
            VideoProgress.video_id == video.id
        ).delete()

        file_path = os.path.join(UPLOAD_DIR, video.filename)
        if os.path.exists(file_path):
            os.remove(file_path)

        db.delete(video)

    db.query(Enrollment).filter(
        Enrollment.course_id == course_id
    ).delete()

    db.delete(course)
    db.commit()

    return {"message": "Course deleted successfully"}


# ======================================================
# DELETE STUDENT (USER + ENROLLMENTS + PROGRESS)
# ======================================================
@router.delete("/students/{student_id}")
def delete_student(
    student_id: int,
    admin: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    student = db.query(Student).filter(
        Student.id == student_id
    ).first()

    if not student:
        raise HTTPException(status_code=404, detail="Student not found")

    db.query(VideoProgress).filter(
        VideoProgress.student_id == student.id
    ).delete()

    db.query(Enrollment).filter(
        Enrollment.student_id == student.id
    ).delete()

    user = db.query(User).filter(
        User.id == student.user_id
    ).first()

    db.delete(student)
    if user:
        db.delete(user)

    db.commit()

    return {"message": "Student deleted successfully"}


# ======================================================
# DELETE INSTRUCTOR (COURSES + VIDEOS + USER)
# ======================================================
@router.delete("/instructors/{instructor_id}")
def delete_instructor(
    instructor_id: int,
    admin: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    instructor = db.query(Instructor).filter(
        Instructor.id == instructor_id
    ).first()

    if not instructor:
        raise HTTPException(status_code=404, detail="Instructor not found")

    courses = db.query(Course).filter(
        Course.instructor_id == instructor.id
    ).all()

    for course in courses:
        videos = db.query(Video).filter(
            Video.course_id == course.id
        ).all()

        for video in videos:
            db.query(VideoProgress).filter(
                VideoProgress.video_id == video.id
            ).delete()

            file_path = os.path.join(UPLOAD_DIR, video.filename)
            if os.path.exists(file_path):
                os.remove(file_path)

            db.delete(video)

        db.query(Enrollment).filter(
            Enrollment.course_id == course.id
        ).delete()

        db.delete(course)

    user = db.query(User).filter(
        User.id == instructor.user_id
    ).first()

    db.delete(instructor)
    if user:
        db.delete(user)

    db.commit()

    return {"message": "Instructor deleted successfully"}

# ======================================================
# DELETE USER BY EMAIL (STUDENT / INSTRUCTOR)
# ======================================================
@router.delete("/users/by-email")
def delete_user_by_email(
    email: str,
    admin: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    user = db.query(User).filter(User.email == email).first()

    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    # If student
    if user.role == "student":
        student = db.query(Student).filter(Student.user_id == user.id).first()
        if student:
            db.query(VideoProgress).filter(
                VideoProgress.student_id == student.id
            ).delete()
            db.query(Enrollment).filter(
                Enrollment.student_id == student.id
            ).delete()
            db.delete(student)

    # If instructor
    elif user.role == "instructor":
        instructor = db.query(Instructor).filter(
            Instructor.user_id == user.id
        ).first()

        if instructor:
            courses = db.query(Course).filter(
                Course.instructor_id == instructor.id
            ).all()

            for course in courses:
                videos = db.query(Video).filter(
                    Video.course_id == course.id
                ).all()

                for video in videos:
                    db.query(VideoProgress).filter(
                        VideoProgress.video_id == video.id
                    ).delete()

                    file_path = os.path.join("uploads", video.filename)
                    if os.path.exists(file_path):
                        os.remove(file_path)

                    db.delete(video)

                db.query(Enrollment).filter(
                    Enrollment.course_id == course.id
                ).delete()

                db.delete(course)

            db.delete(instructor)

    # Finally delete user
    db.delete(user)
    db.commit()

    return {"message": f"User with email {email} deleted successfully"}
