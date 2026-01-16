from fastapi import APIRouter, Depends, UploadFile, File, Form, HTTPException, Request
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session
import os
import shutil
from fastapi import Query
from ..auth import decode_access_token
from ..database import get_db
from ..models import Course, Video, Enrollment, Student
from ..dependencies import get_current_instructor, get_current_user

router = APIRouter(prefix="/videos", tags=["Videos"])

UPLOAD_DIR = "uploads"
os.makedirs(UPLOAD_DIR, exist_ok=True)

CHUNK_SIZE = 1024 * 1024  # 1MB


# ===================== UPLOAD VIDEO =====================
@router.post("/upload")
def upload_video(
    course_id: int = Form(...),
    title: str = Form(...),
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    instructor=Depends(get_current_instructor)
):
    course = db.query(Course).filter(
        Course.id == course_id,
        Course.instructor_id == instructor.id
    ).first()

    if not course:
        raise HTTPException(status_code=404, detail="Course not found")

    filename = f"{course_id}_{file.filename}"
    file_path = os.path.join(UPLOAD_DIR, filename)

    with open(file_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)

    video = Video(
        title=title,
        filename=filename,
        course_id=course.id,
        approved=False
    )

    db.add(video)
    db.commit()
    db.refresh(video)

    return {"message": "Video uploaded successfully"}


# ===================== LIST COURSE VIDEOS =====================
@router.get("/course/{course_id}")
def get_course_videos(
    course_id: int,
    db: Session = Depends(get_db),
    user=Depends(get_current_user)
):
    student = db.query(Student).filter(Student.user_id == user.id).first()
    if not student:
        raise HTTPException(status_code=403, detail="Not a student")

    enrollment = db.query(Enrollment).filter(
        Enrollment.course_id == course_id,
        Enrollment.student_id == student.id
    ).first()

    if not enrollment:
        raise HTTPException(status_code=403, detail="Not enrolled")

    videos = db.query(Video).filter(
        Video.course_id == course_id,
        Video.approved == True
    ).all()

    return videos


# ===================== STREAM VIDEO =====================
@router.get("/stream/{video_id}")
def stream_video(
    video_id: int,
    request: Request,
    token: str = Query(...),
    db: Session = Depends(get_db),
):
    payload = decode_access_token(token)
    if not payload:
        raise HTTPException(status_code=401, detail="Invalid token")

    video = db.query(Video).filter(
        Video.id == video_id,
        Video.approved == True
    ).first()

    if not video:
        raise HTTPException(status_code=404, detail="Video not found")

    video_path = os.path.join(UPLOAD_DIR, video.filename)
    if not os.path.exists(video_path):
        raise HTTPException(status_code=404, detail="Video file missing")

    file_size = os.path.getsize(video_path)
    range_header = request.headers.get("range")

    def iterfile(start=0, end=None):
        with open(video_path, "rb") as f:
            f.seek(start)
            remaining = (end - start + 1) if end else file_size - start
            while remaining > 0:
                chunk = f.read(min(CHUNK_SIZE, remaining))
                if not chunk:
                    break
                remaining -= len(chunk)
                yield chunk

    if range_header:
        start, end = range_header.replace("bytes=", "").split("-")
        start = int(start)
        end = int(end) if end else file_size - 1

        headers = {
            "Content-Range": f"bytes {start}-{end}/{file_size}",
            "Accept-Ranges": "bytes",
            "Content-Length": str(end - start + 1),
            "Content-Type": "video/mp4",
        }

        return StreamingResponse(
            iterfile(start, end),
            status_code=206,
            headers=headers,
            media_type="video/mp4",
        )

    return StreamingResponse(
        iterfile(),
        media_type="video/mp4",
        headers={"Content-Length": str(file_size)},
    )