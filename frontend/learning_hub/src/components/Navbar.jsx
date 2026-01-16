import React from 'react';
import { useNavigate } from 'react-router-dom';
import { getAuth, clearAuth } from '../utils/auth';

function Navbar() {
  const navigate = useNavigate();
  const { name, role } = getAuth();

  const handleLogout = () => {
    clearAuth();
    navigate('/');
  };

  return (
    <div className="navbar">
      <div className="navbar-content">
        <h2>🎓 Learning Hub</h2>
        <div className="navbar-actions">
          <span style={{ color: '#6b7280' }}>
            Welcome, <strong>{name}</strong> ({role})
          </span>
          <button className="btn btn-secondary" onClick={handleLogout}>
            Logout
          </button>
        </div>
      </div>
    </div>
  );
}

export default Navbar;