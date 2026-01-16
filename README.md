# 📘 Learning Hub – Full Stack Application

Learning Hub is a full-stack web application that allows students to enroll in courses, watch videos, track progress, instructors to manage courses and videos, and admins to manage the entire platform.

# 📂 Project Structure
LEARNING HUB
│
├── backend
│   ├── app
│   │   ├── routers
│   │   │   ├── admin.py
│   │   │   ├── auth_router.py
│   │   │   ├── courses.py
│   │   │   ├── enrollments.py
│   │   │   ├── progress.py
│   │   │   └── videos.py
│   │   ├── auth.py
│   │   ├── database.py
│   │   ├── dependencies.py
│   │   ├── main.py
│   │   ├── models.py
│   │   └── schemas.py
│   │
│   ├── tests
│   ├── uploads
│   ├── requirements.txt
│   ├── learning_hub.db
│   └── test.db
│
└── frontend
    └── learning_hub
        ├── public
        ├── src
        │   ├── components
        │   │   ├── CourseCard.jsx
        │   │   ├── Navbar.jsx
        │   │   ├── ProgressBar.jsx
        │   │   └── VideoPlayer.jsx
        │   │
        │   ├── pages
        │   │   ├── AdminDashboard.jsx
        │   │   ├── CoursePage.jsx
        │   │   ├── Home.jsx
        │   │   ├── InstructorDashboard.jsx
        │   │   ├── Login.jsx
        │   │   ├── Signup.jsx
        │   │   ├── StudentDashboard.jsx
        │   │   └── VideoPlayerPage.jsx
        │   │
        │   ├── utils
        │   │   ├── api.js
        │   │   └── auth.js
        │   │
        │   ├── App.jsx
        │   ├── main.jsx
        │   ├── App.css
        │   └── index.css
        │
        ├── index.html
        ├── package.json
        ├── vite.config.js
        └── README.md

# 🚀 How to Run the Project


# 1️⃣ Backend Setup
cd backend
python -m venv env
env\Scripts\activate   # Windows
pip install -r requirements.txt
uvicorn app.main:app --reload


Backend runs at:

http://127.0.0.1:8080

# 2️⃣ Frontend Setup
cd frontend/learning_hub
npm install
npm run dev


Frontend runs at:

http://localhost:5173

# 🔑 Features

# Student

Signup & Login
Enroll in courses
Watch videos
Auto-resume video playback
Track video & course progress

# Instructor

Create courses
Upload videos
Manage course content

# Admin

Approve or reject videos
Delete videos, courses, students, instructors
Full platform control

# 🧪 Testing (Backend)
cd backend
pytest


All tests are located inside:

backend/tests

# 📦 Tech Stack

Frontend

React (Vite)
JavaScript
CSS

Backend

FastAPI
SQLAlchemy
SQLite
JWT Authentication