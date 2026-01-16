from pydantic import BaseModel, EmailStr
from datetime import datetime
from typing import Optional, List


class UserBase(BaseModel):
    email: EmailStr


class UserCreate(UserBase):
    password: str
    name: str


class UserLogin(UserBase):
    password: str


class Token(BaseModel):
    access_token: str
    token_type: str
    role: str
    user_id: int
    name: str


class CourseCreate(BaseModel):
    title: str


class CourseResponse(BaseModel):
    id: int
    title: str
    instructor_id: int
    instructor_name: str
    created_at: datetime
    video_count: int
    approved_video_count: int

    class Config:
        from_attributes = True


class VideoCreate(BaseModel):
    title: str
    course_id: int


class VideoResponse(BaseModel):
    id: int
    course_id: int
    title: str
    filename: str
    approved: bool
    uploaded_at: datetime

    class Config:
        from_attributes = True


class VideoApprovalRequest(BaseModel):
    video_id: int
    approved: bool


class EnrollmentCreate(BaseModel):
    course_id: int


class EnrollmentResponse(BaseModel):
    id: int
    student_id: int
    course_id: int
    enrolled_at: datetime

    class Config:
        from_attributes = True


class ProgressUpdate(BaseModel):
    video_id: int
    watched: bool
    last_position: float


class ProgressResponse(BaseModel):
    video_id: int
    watched: bool
    last_position: float

    class Config:
        from_attributes = True


class CourseProgressResponse(BaseModel):
    course_id: int
    course_title: str
    total_videos: int
    watched_videos: int
    completion_percentage: float


class AdminCourseResponse(BaseModel):
    id: int
    title: str
    instructor_name: str
    total_videos: int
    pending_videos: int
    approved_videos: int

    class Config:
        from_attributes = True


class AdminVideoResponse(BaseModel):
    id: int
    course_id: int
    course_title: str
    instructor_name: str
    title: str
    filename: str
    approved: bool
    uploaded_at: datetime

    class Config:
        from_attributes = True