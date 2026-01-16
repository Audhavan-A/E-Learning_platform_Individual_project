import axios from "axios";
import { getAuth, clearAuth } from "./auth";

/* ===================== BASE CONFIG ===================== */

const API_BASE_URL = "http://localhost:8080";

const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    "Content-Type": "application/json",
  },
});

/* ===================== INTERCEPTORS ===================== */

// Attach token automatically
api.interceptors.request.use(
  (config) => {
    const { token } = getAuth();
    if (token) {
      config.headers.Authorization = `Bearer ${token}`;
    }
    return config;
  },
  (error) => Promise.reject(error)
);

// Handle unauthorized globally
api.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error.response?.status === 401) {
      clearAuth();
      console.warn("Unauthorized – auth cleared");
    }
    return Promise.reject(error);
  }
);

export default api;

/* ===================== AUTH APIs ===================== */

export const authAPI = {
  studentSignup: (data) => api.post("/auth/student/signup", data),
  studentLogin: (data) => api.post("/auth/student/login", data),

  instructorSignup: (data) => api.post("/auth/instructor/signup", data),
  instructorLogin: (data) => api.post("/auth/instructor/login", data),

  adminLogin: (data) => api.post("/auth/admin/login", data),
};

/* ===================== COURSE APIs ===================== */

export const courseAPI = {
  create: (data) => api.post("/courses/", data),

  getInstructorCourses: () => api.get("/courses/instructor"),

  getApprovedCourses: (search = "") =>
    api.get(`/courses/approved?search=${search}`),

  getCourse: (courseId) => api.get(`/courses/${courseId}`),
};

/* ===================== VIDEO APIs ===================== */

export const videoAPI = {
  upload: (formData) =>
    api.post("/videos/upload", formData, {
      headers: { "Content-Type": "multipart/form-data" },
    }),

  getCourseVideos: (courseId) =>
    api.get(`/videos/course/${courseId}`),

  getInstructorCourseVideos: (courseId) =>
    api.get(`/videos/instructor/course/${courseId}`),

  getStreamUrl: (videoId, token) =>
    `${API_BASE_URL}/videos/stream/${videoId}?token=${token}`,
};

/* ===================== ENROLLMENT APIs ===================== */

export const enrollmentAPI = {
  enroll: (data) => api.post("/enrollments/", data),

  getMyEnrollments: () => api.get("/enrollments/my-courses"),

  checkEnrollment: (courseId) =>
    api.get(`/enrollments/check/${courseId}`),
};

/* ===================== PROGRESS APIs ===================== */

export const progressAPI = {
  update: (data) => api.post("/progress/update", data),

  getVideoProgress: (videoId) =>
    api.get(`/progress/video/${videoId}`),

  getCourseProgress: (courseId) =>
    api.get(`/progress/course/${courseId}`),

  getAllProgress: () => api.get("/progress/all"),
};

/* ===================== ADMIN APIs ===================== */

export const adminAPI = {
  /* READ */
  getAllCourses: () => api.get("/admin/courses"),

  getAllVideos: (pendingOnly = false) =>
    api.get(`/admin/videos?pending_only=${pendingOnly}`),

  /* APPROVE / REJECT */
  approveVideo: (data) =>
    api.post("/admin/approve-video", data),

  /* DELETE */
  deleteVideo: (videoId) =>
    api.delete(`/admin/videos/${videoId}`),

  deleteCourse: (courseId) =>
    api.delete(`/admin/courses/${courseId}`),

  deleteUserByEmail: (email) =>
    api.delete("/admin/users/by-email", {
      params: { email },
    }),
};
