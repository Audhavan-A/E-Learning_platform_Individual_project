from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from ..database import get_db
from ..models import User, Student, Instructor
from ..schemas import UserCreate, UserLogin, Token
from ..auth import verify_password, get_password_hash, create_access_token

router = APIRouter(prefix="/auth", tags=["Authentication"])


@router.post("/student/signup", response_model=Token)
def student_signup(user_data: UserCreate, db: Session = Depends(get_db)):
    # Check if user exists
    existing_user = db.query(User).filter(User.email == user_data.email).first()
    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email already registered"
        )
    
    # Create user
    hashed_password = get_password_hash(user_data.password)
    new_user = User(
        email=user_data.email,
        hashed_password=hashed_password,
        role="student"
    )
    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    
    # Create student profile
    student = Student(user_id=new_user.id, name=user_data.name)
    db.add(student)
    db.commit()
    db.refresh(student)
    
    # Create token
    access_token = create_access_token(data={"sub": str(new_user.id), "role": "student"})
    
    return {
        "access_token": access_token,
        "token_type": "bearer",
        "role": "student",
        "user_id": new_user.id,
        "name": student.name
    }


@router.post("/instructor/signup", response_model=Token)
def instructor_signup(user_data: UserCreate, db: Session = Depends(get_db)):
    # Check if user exists
    existing_user = db.query(User).filter(User.email == user_data.email).first()
    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email already registered"
        )
    
    # Create user
    hashed_password = get_password_hash(user_data.password)
    new_user = User(
        email=user_data.email,
        hashed_password=hashed_password,
        role="instructor"
    )
    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    
    # Create instructor profile
    instructor = Instructor(user_id=new_user.id, name=user_data.name)
    db.add(instructor)
    db.commit()
    db.refresh(instructor)
    
    # Create token
    access_token = create_access_token(data={"sub": str(new_user.id), "role": "instructor"})
    
    return {
        "access_token": access_token,
        "token_type": "bearer",
        "role": "instructor",
        "user_id": new_user.id,
        "name": instructor.name
    }


@router.post("/student/login", response_model=Token)
def student_login(user_data: UserLogin, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.email == user_data.email).first()
    
    if not user or user.role != "student":
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid credentials or not a student account"
        )
    
    if not verify_password(user_data.password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid credentials"
        )
    
    student = db.query(Student).filter(Student.user_id == user.id).first()
    
    access_token = create_access_token(data={"sub": str(user.id), "role": "student"})
    
    return {
        "access_token": access_token,
        "token_type": "bearer",
        "role": "student",
        "user_id": user.id,
        "name": student.name
    }


@router.post("/instructor/login", response_model=Token)
def instructor_login(user_data: UserLogin, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.email == user_data.email).first()
    
    if not user or user.role != "instructor":
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid credentials or not an instructor account"
        )
    
    if not verify_password(user_data.password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid credentials"
        )
    
    instructor = db.query(Instructor).filter(Instructor.user_id == user.id).first()
    
    access_token = create_access_token(data={"sub": str(user.id), "role": "instructor"})
    
    return {
        "access_token": access_token,
        "token_type": "bearer",
        "role": "instructor",
        "user_id": user.id,
        "name": instructor.name
    }


@router.post("/admin/login", response_model=Token)
def admin_login(user_data: UserLogin, db: Session = Depends(get_db)):
    # Hardcoded admin credentials
    if user_data.email != "admin@learninghub.com" or user_data.password != "123456":
        
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid admin credentials"
        )
    
    # Check if admin user exists, create if not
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
        db.refresh(admin_user)
    
    access_token = create_access_token(data={"sub": str(admin_user.id), "role": "admin"})
    
    return {
        "access_token": access_token,
        "token_type": "bearer",
        "role": "admin",
        "user_id": admin_user.id,
        "name": "Admin"
    }