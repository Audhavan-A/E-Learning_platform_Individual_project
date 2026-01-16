from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from sqlalchemy import func
from typing import List

from ..database import get_db
from ..models import VideoProgress, Student, Video, Enrollment, Course
from ..schemas import ProgressUpdate, ProgressResponse, CourseProgressResponse
from ..dependencies import get_current_student

router = APIRouter(prefix="/progress", tags=["Progress"])


@router.post("/update", response_model=ProgressResponse)
def update_progress(
    progress_data: ProgressUpdate,
    student: Student = Depends(get_current_student),
    db: Session = Depends(get_db)
):
    video = db.query(Video).filter(Video.id == progress_data.video_id).first()
    if not video:
        raise HTTPException(status_code=404, detail="Video not found")

    enrollment = db.query(Enrollment).filter(
        Enrollment.student_id == student.id,
        Enrollment.course_id == video.course_id
    ).first()
    if not enrollment:
        raise HTTPException(status_code=403, detail="Not enrolled in this course")

    progress = db.query(VideoProgress).filter(
        VideoProgress.student_id == student.id,
        VideoProgress.video_id == progress_data.video_id
    ).first()

    if progress:
        # 🔒 IMPORTANT FIX
        progress.last_position = progress_data.last_position

        # Once watched = True, NEVER reset it
        if not progress.watched:
            progress.watched = progress_data.watched
    else:
        progress = VideoProgress(
            student_id=student.id,
            video_id=progress_data.video_id,
            watched=progress_data.watched,
            last_position=progress_data.last_position
        )
        db.add(progress)

    db.commit()
    db.refresh(progress)

    return {
        "video_id": progress.video_id,
        "watched": progress.watched,
        "last_position": progress.last_position
    }


@router.get("/video/{video_id}", response_model=ProgressResponse)
def get_video_progress(
    video_id: int,
    student: Student = Depends(get_current_student),
    db: Session = Depends(get_db)
):
    progress = db.query(VideoProgress).filter(
        VideoProgress.student_id == student.id,
        VideoProgress.video_id == video_id
    ).first()

    if not progress:
        return {
            "video_id": video_id,
            "watched": False,
            "last_position": 0.0
        }

    return {
        "video_id": progress.video_id,
        "watched": progress.watched,
        "last_position": progress.last_position
    }


@router.get("/course/{course_id}", response_model=CourseProgressResponse)
def get_course_progress(
    course_id: int,
    student: Student = Depends(get_current_student),
    db: Session = Depends(get_db)
):
    enrollment = db.query(Enrollment).filter(
        Enrollment.student_id == student.id,
        Enrollment.course_id == course_id
    ).first()
    if not enrollment:
        raise HTTPException(status_code=403, detail="Not enrolled in this course")

    course = db.query(Course).filter(Course.id == course_id).first()

    total_videos = db.query(func.count(Video.id)).filter(
        Video.course_id == course_id,
        Video.approved == True
    ).scalar()

    watched_videos = db.query(func.count(VideoProgress.id)).filter(
        VideoProgress.student_id == student.id,
        VideoProgress.watched == True,
        VideoProgress.video_id.in_(
            db.query(Video.id).filter(
                Video.course_id == course_id,
                Video.approved == True
            )
        )
    ).scalar()

    completion_percentage = (
        (watched_videos / total_videos) * 100 if total_videos > 0 else 0
    )

    return {
        "course_id": course_id,
        "course_title": course.title,
        "total_videos": total_videos,
        "watched_videos": watched_videos,
        "completion_percentage": round(completion_percentage, 2)
    }


@router.get("/all", response_model=List[CourseProgressResponse])
def get_all_progress(
    student: Student = Depends(get_current_student),
    db: Session = Depends(get_db)
):
    enrollments = db.query(Enrollment).filter(
        Enrollment.student_id == student.id
    ).all()

    result = []
    for enrollment in enrollments:
        course = db.query(Course).filter(
            Course.id == enrollment.course_id
        ).first()

        total_videos = db.query(func.count(Video.id)).filter(
            Video.course_id == enrollment.course_id,
            Video.approved == True
        ).scalar()

        watched_videos = db.query(func.count(VideoProgress.id)).filter(
            VideoProgress.student_id == student.id,
            VideoProgress.watched == True,
            VideoProgress.video_id.in_(
                db.query(Video.id).filter(
                    Video.course_id == enrollment.course_id,
                    Video.approved == True
                )
            )
        ).scalar()

        completion_percentage = (
            (watched_videos / total_videos) * 100 if total_videos > 0 else 0
        )

        result.append({
            "course_id": enrollment.course_id,
            "course_title": course.title,
            "total_videos": total_videos,
            "watched_videos": watched_videos,
            "completion_percentage": round(completion_percentage, 2)
        })

    return result
