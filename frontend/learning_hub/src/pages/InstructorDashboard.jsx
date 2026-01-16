import React, { useState, useEffect } from 'react';
import Navbar from '../components/Navbar';
import { courseAPI, videoAPI } from '../utils/api';

function InstructorDashboard() {
  const [courses, setCourses] = useState([]);
  const [showCourseModal, setShowCourseModal] = useState(false);
  const [showVideoModal, setShowVideoModal] = useState(false);
  const [selectedCourse, setSelectedCourse] = useState(null);
  const [courseTitle, setCourseTitle] = useState('');
  const [videoData, setVideoData] = useState({ title: '', file: null });
  const [loading, setLoading] = useState(true);
  const [uploading, setUploading] = useState(false);

  useEffect(() => {
    loadCourses();
  }, []);

  const loadCourses = async () => {
    try {
      const res = await courseAPI.getInstructorCourses();
      setCourses(res.data);
    } catch (error) {
      console.error('Failed to load courses:', error);
    } finally {
      setLoading(false);
    }
  };

  const handleCreateCourse = async (e) => {
    e.preventDefault();
    try {
      await courseAPI.create({ title: courseTitle });
      setCourseTitle('');
      setShowCourseModal(false);
      loadCourses();
      alert('Course created successfully!');
    } catch (error) {
      alert('Failed to create course: ' + (error.response?.data?.detail || 'Unknown error'));
    }
  };

  const handleUploadVideo = async (e) => {
    e.preventDefault();
    if (!videoData.file) {
      alert('Please select a video file');
      return;
    }

    setUploading(true);
    try {
      const formData = new FormData();
      formData.append('title', videoData.title);
      formData.append('course_id', selectedCourse.id);
      formData.append('file', videoData.file);

      await videoAPI.upload(formData);
      setVideoData({ title: '', file: null });
      setShowVideoModal(false);
      loadCourses();
      alert('Video uploaded successfully! Waiting for admin approval.');
    } catch (error) {
      alert('Failed to upload video: ' + (error.response?.data?.detail || 'Unknown error'));
    } finally {
      setUploading(false);
    }
  };

  const handleFileChange = (e) => {
    const file = e.target.files[0];
    if (file) {
      if (!file.type.startsWith('video/')) {
        alert('Please select a video file');
        return;
      }
      setVideoData({ ...videoData, file });
    }
  };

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
        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
          <h2>My Courses</h2>
          <button className="btn btn-primary" onClick={() => setShowCourseModal(true)}>
            + Create Course
          </button>
        </div>
      </div>

      {courses.length === 0 ? (
        <div className="empty-state">
          <h3>No courses yet</h3>
          <p>Create your first course to get started!</p>
        </div>
      ) : (
        <div className="grid grid-2">
          {courses.map((course) => (
            <div key={course.id} className="card">
              <h3 style={{ marginBottom: '8px' }}>{course.title}</h3>
              <p style={{ color: '#6b7280', marginBottom: '12px', fontSize: '14px' }}>
                Created: {new Date(course.created_at).toLocaleDateString()}
              </p>
              <div style={{ display: 'flex', gap: '8px', marginBottom: '12px' }}>
                <span className="badge badge-success">
                  {course.approved_video_count} Approved
                </span>
                <span className="badge badge-warning">
                  {course.video_count - course.approved_video_count} Pending
                </span>
              </div>
              <button
                className="btn btn-primary"
                style={{ width: '100%' }}
                onClick={() => {
                  setSelectedCourse(course);
                  setShowVideoModal(true);
                }}
              >
                + Upload Video
              </button>
            </div>
          ))}
        </div>
      )}

      {/* Create Course Modal */}
      {showCourseModal && (
        <div className="modal-overlay" onClick={() => setShowCourseModal(false)}>
          <div className="modal" onClick={(e) => e.stopPropagation()}>
            <h2>Create New Course</h2>
            <form onSubmit={handleCreateCourse}>
              <div className="input-group">
                <label>Course Title</label>
                <input
                  type="text"
                  value={courseTitle}
                  onChange={(e) => setCourseTitle(e.target.value)}
                  required
                  placeholder="Enter course title"
                />
              </div>
              <div className="modal-actions">
                <button type="submit" className="btn btn-primary">
                  Create Course
                </button>
                <button 
                  type="button" 
                  className="btn btn-secondary" 
                  onClick={() => setShowCourseModal(false)}
                >
                  Cancel
                </button>
              </div>
            </form>
          </div>
        </div>
      )}

      {/* Upload Video Modal */}
      {showVideoModal && (
        <div className="modal-overlay" onClick={() => setShowVideoModal(false)}>
          <div className="modal" onClick={(e) => e.stopPropagation()}>
            <h2>Upload Video to {selectedCourse?.title}</h2>
            <form onSubmit={handleUploadVideo}>
              <div className="input-group">
                <label>Video Title</label>
                <input
                  type="text"
                  value={videoData.title}
                  onChange={(e) => setVideoData({ ...videoData, title: e.target.value })}
                  required
                  placeholder="Enter video title"
                />
              </div>
              <div className="input-group">
                <label>Video File</label>
                <input
                  type="file"
                  accept="video/*"
                  onChange={handleFileChange}
                  required
                />
                {videoData.file && (
                  <p style={{ fontSize: '12px', color: '#6b7280', marginTop: '4px' }}>
                    Selected: {videoData.file.name}
                  </p>
                )}
              </div>
              <div className="modal-actions">
                <button 
                  type="submit" 
                  className="btn btn-primary"
                  disabled={uploading}
                >
                  {uploading ? 'Uploading...' : 'Upload Video'}
                </button>
                <button 
                  type="button" 
                  className="btn btn-secondary" 
                  onClick={() => setShowVideoModal(false)}
                  disabled={uploading}
                >
                  Cancel
                </button>
              </div>
            </form>
          </div>
        </div>
      )}
    </div>
  );
}

export default InstructorDashboard;