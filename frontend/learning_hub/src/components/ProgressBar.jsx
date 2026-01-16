import React from 'react';

function ProgressBar({ percentage }) {
  return (
    <div>
      <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: '4px' }}>
        <span style={{ fontSize: '14px', color: '#6b7280' }}>Completion</span>
        <span style={{ fontSize: '14px', fontWeight: '600', color: '#667eea' }}>
          {percentage}%
        </span>
      </div>
      <div className="progress-bar">
        <div className="progress-fill" style={{ width: `${percentage}%` }}></div>
      </div>
    </div>
  );
}

export default ProgressBar;
