from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
import os
from .database import engine, Base
from .routers import auth_router, courses, videos, enrollments, admin, progress
from .models import User
from .auth import get_password_hash
from .database import SessionLocal
from contextlib import asynccontextmanager


# Create tables
Base.metadata.create_all(bind=engine)

app = FastAPI(title="Learning Hub API", version="1.0.0")

# CORS configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Create uploads directory
os.makedirs("uploads/videos", exist_ok=True)

# Mount static files for video streaming
app.mount("/uploads", StaticFiles(directory="uploads"), name="uploads")

# Include routers
app.include_router(auth_router.router)
app.include_router(courses.router)
app.include_router(videos.router)
app.include_router(enrollments.router)
app.include_router(admin.router)
app.include_router(progress.router)


@app.on_event("startup")
def startup_event():
    """Initialize admin user on startup"""
    db = SessionLocal()
    try:
        admin_user = db.query(User).filter(User.email == "admin@learninghub.com").first()
        if not admin_user:
            hashed_password = get_password_hash("123456")
            admin_user = User(
                email="admin@learninghub.com",
                hashed_password=hashed_password,
                role="admin"
            )
            db.add(admin_user)
            db.commit()
            print("Admin user created successfully")
    finally:
        db.close()


@app.get("/")
def read_root():
    return {
        "message": "Learning Hub API",
        "version": "1.0.0",
        "docs": "/docs"
    }


@app.get("/health")
def health_check():
    return {"status": "healthy"}

