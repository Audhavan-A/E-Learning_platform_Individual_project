# 📚 Learning Hub – Online Course Management System

Learning Hub is a full-stack web application designed to manage online courses with clear role separation between **Admin**, **Instructor**, and **Student**. The system supports course creation, video management, student enrollment, and progress tracking through a structured and scalable architecture.

---

## 📝 Problem Statement

Managing online courses, videos, and student progress manually can lead to inconsistencies and poor tracking. Learning Hub provides a centralized platform where:

- Instructors can create and manage courses and upload videos
- Students can enroll in courses and track video progress
- Admins can control the entire system (users, courses, videos)

This ensures transparency, accountability, and structured learning.

---

## ⚙️ Features

### 👨‍💼 Admin
- View all courses and videos
- Approve or reject uploaded videos
- Delete courses, videos, students, instructors
- Delete users by email

### 👨‍🏫 Instructor
- Create courses
- Upload videos to courses
- View enrolled students
- Track course content

### 🎓 Student
- Register and log in securely
- Enroll in courses
- Watch videos
- Track progress (watched status & last position)

---

## 🔑 Authentication & Authorization

- JWT-based authentication
- OAuth2 password flow
- Role-based access control:
  - Admin → Full access
  - Instructor → Course & video management
  - Student → Enrollment & progress only

---

## 📊 ER Diagram Description<p align="center">
<p>
  <img src="https://github.com/user-attachments/assets/15b73d05-dab9-464a-8517-2fde7c8339df" width="700"/>
</p>


This structure ensures normalized data storage and accurate progress tracking.

---

# 📂 Project Structure
```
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
│── frontend
│   └── learning_hub
│        ├── public
│        ├── src
│        │   ├── components
│        │   │   ├── CourseCard.jsx
│        │   │   ├── Navbar.jsx
│        │   │   ├── ProgressBar.jsx
│        │   │   └── VideoPlayer.jsx
│        │   │
│        │   ├── pages
│        │   │   ├── AdminDashboard.jsx
│        │   │   ├── CoursePage.jsx
│        │   │   ├── Home.jsx
│        │   │   ├── InstructorDashboard.jsx
│        │   │   ├── Login.jsx
│        │   │   ├── Signup.jsx
│        │   │   ├── StudentDashboard.jsx
│        │   │   └── VideoPlayerPage.jsx
│        │   │
│        │   ├── utils
│        │   │   ├── api.js
│        │   │   └── auth.js
│        │   │
│        │   ├── App.jsx
│        │   ├── main.jsx
│        │   ├── App.css
│        │   └── index.css
│        │
│        ├── index.html
│        ├── package.json
│        ├── vite.config.js
│── README.md
```



## 📡 API Overview (Backend)

### Auth
- `POST /auth/student/signup`
- `POST /auth/student/login`
- `POST /auth/instructor/signup`
- `POST /auth/instructor/login`
- `POST /auth/admin/login`

### Courses
- `POST /courses/`
- `GET /courses/`
- `GET /courses/{id}`

### Videos
- `POST /videos/`
- `GET /videos/course/{course_id}`

### Enrollment
- `POST /enrollments/`
- `GET /enrollments/my`

### Progress
- `POST /progress/update`
- `GET /progress/video/{video_id}`
- `GET /progress/course/{course_id}`

### Admin
- `GET /admin/courses`
- `GET /admin/videos`
- `POST /admin/approve-video`
- `DELETE /admin/courses/{id}`
- `DELETE /admin/videos/{id}`
- `DELETE /admin/users/by-email`

---

## 🧪 Testing

- Backend testing using **Pytest**
- Covers authentication, courses, enrollments, admin actions, and progress tracking

Run tests:
```bash
pytest

⚙️GettingStarted

**Backend**

cd backend
python -m venv env
env\Scripts\activate   # Windows
pip install -r requirements.txt
uvicorn app.main:app --reload


Swagger UI:

http://localhost:8080/docs

**Frontend**
cd frontend/learning_hub
npm install
npm run dev


Frontend URL:

http://localhost:5173

📌 Notes

Admin has complete control over the system

Video progress is tracked per student per video

Backend and frontend are separated for scalability

This README serves as the main project documentation

✅ Conclusion

Learning Hub provides a structured, role-based online learning system with clear data relationships, secure authentication, and scalable architecture. The ER diagram ensures consistency between backend models and real-world workflows.


