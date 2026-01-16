import React, { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import Navbar from '../components/Navbar';
import CourseCard from '../components/CourseCard';
import { courseAPI, enrollmentAPI, progressAPI } from '../utils/api';

function StudentDashboard() {
  const navigate = useNavigate();
  const [courses, setCourses] = useState([]);
  const [enrolledCourses, setEnrolledCourses] = useState(new Set());
  const [progress, setProgress] = useState({});
  const [loading, setLoading] = useState(true);
  const [searchQuery, setSearchQuery] = useState('');

  useEffect(() => {
    loadData();
  }, []);

  const loadData = async () => {
    try {
      const [coursesRes, enrollmentsRes, progressRes] = await Promise.all([
        courseAPI.getApprovedCourses(),
        enrollmentAPI.getMyEnrollments(),
        progressAPI.getAllProgress()
      ]);

      setCourses(coursesRes.data);
      setEnrolledCourses(new Set(enrollmentsRes.data.map(e => e.course_id)));
      
      const progressMap = {};
      progressRes.data.forEach(p => {
        progressMap[p.course_id] = p;
      });
      setProgress(progressMap);
    } catch (error) {
      console.error('Failed to load data:', error);
    } finally {
      setLoading(false);
    }
  };

  const handleEnroll = async (courseId) => {
    try {
      await enrollmentAPI.enroll({ course_id: courseId });
      setEnrolledCourses(new Set([...enrolledCourses, courseId]));
      alert('Successfully enrolled in the course!');
    } catch (error) {
      alert('Failed to enroll: ' + (error.response?.data?.detail || 'Unknown error'));
    }
  };

  const handleSearch = async () => {
    try {
      const res = await courseAPI.getApprovedCourses(searchQuery);
      setCourses(res.data);
    } catch (error) {
      console.error('Search failed:', error);
    }
  };

  const enrolledCoursesList = courses.filter(c => enrolledCourses.has(c.id));
  const availableCoursesList = courses.filter(c => !enrolledCourses.has(c.id));

  if (loading) {
    return (
      <div className="container">
        <Navbar />
        <div className="loading">Loading...</div>
      </div>
    );
  }

  return (
    <div className="container">
      <Navbar />

      <div className="card">
        <h2 style={{ marginBottom: '16px' }}>Search Courses</h2>
        <div style={{ display: 'flex', gap: '12px' }}>
          <input
            type="text"
            className="search-bar"
            placeholder="Search by course title or instructor name..."
            value={searchQuery}
            onChange={(e) => setSearchQuery(e.target.value)}
            onKeyPress={(e) => e.key === 'Enter' && handleSearch()}
            style={{ flex: 1 }}
          />
          <button className="btn btn-primary" onClick={handleSearch}>
            Search
          </button>
          <button className="btn btn-secondary" onClick={() => {
            setSearchQuery('');
            loadData();
          }}>
            Clear
          </button>
        </div>
      </div>

      {enrolledCoursesList.length > 0 && (
        <>
          <h2 style={{ color: 'white', margin: '24px 0 16px' }}>My Courses</h2>
          <div className="grid grid-2">
            {enrolledCoursesList.map((course) => (
              <CourseCard
                key={course.id}
                course={course}
                isEnrolled={true}
                showProgress={true}
                progress={progress[course.id]}
                onView={(id) => navigate(`/student/course/${id}`)}
              />
            ))}
          </div>
        </>
      )}

      {availableCoursesList.length > 0 && (
        <>
          <h2 style={{ color: 'white', margin: '24px 0 16px' }}>Available Courses</h2>
          <div className="grid grid-2">
            {availableCoursesList.map((course) => (
              <CourseCard
                key={course.id}
                course={course}
                isEnrolled={false}
                onEnroll={handleEnroll}
              />
            ))}
          </div>
        </>
      )}

      {courses.length === 0 && (
        <div className="empty-state">
          <h3>No courses found</h3>
          <p>Check back later for new courses!</p>
        </div>
      )}
    </div>
  );
}

export default StudentDashboard;