import React from 'react';

function CourseCard({ course, onEnroll, onView, isEnrolled, showProgress, progress }) {
  return (
    <div className="card">
      <h3 style={{ marginBottom: '8px', color: '#1f2937' }}>{course.title}</h3>
      <p style={{ color: '#6b7280', marginBottom: '12px' }}>
        by {course.instructor_name}
      </p>
      <p style={{ fontSize: '14px', color: '#9ca3af', marginBottom: '16px' }}>
        {course.approved_video_count} videos
      </p>
      
      {showProgress && progress && (
        <div style={{ marginBottom: '16px' }}>
          <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: '4px' }}>
            <span style={{ fontSize: '14px', color: '#6b7280' }}>Progress</span>
            <span style={{ fontSize: '14px', fontWeight: '600', color: '#667eea' }}>
              {progress.completion_percentage}%
            </span>
          </div>
          <div className="progress-bar">
            <div 
              className="progress-fill" 
              style={{ width: `${progress.completion_percentage}%` }}
            ></div>
          </div>
          <p style={{ fontSize: '12px', color: '#9ca3af', marginTop: '4px' }}>
            {progress.watched_videos} / {progress.total_videos} videos completed
          </p>
        </div>
      )}
      
      <div style={{ display: 'flex', gap: '8px' }}>
        {!isEnrolled ? (
          <button 
            className="btn btn-primary" 
            style={{ flex: 1 }}
            onClick={() => onEnroll(course.id)}
          >
            Enroll Now
          </button>
        ) : (
          <button 
            className="btn btn-success" 
            style={{ flex: 1 }}
            onClick={() => onView(course.id)}
          >
            View Course
          </button>
        )}
      </div>
    </div>
  );
}

export default CourseCard;