import React from 'react';
import { useNavigate } from 'react-router-dom';

function Home() {
  const navigate = useNavigate();

  return (
    <div className="home-container">
      <div className="home-card">
        <h1>Learning Hub</h1>
        <p>Your Gateway to Knowledge</p>
        <div className="home-buttons">
          <button 
            className="btn btn-primary" 
            onClick={() => navigate('/login/student')}
          >
            Student Login / Signup
          </button>
          <button 
            className="btn btn-primary" 
            onClick={() => navigate('/login/instructor')}
          >
            Instructor Login / Signup
          </button>
          <button 
            className="btn btn-secondary" 
            onClick={() => navigate('/login/admin')}
          >
            Admin Login
          </button>
        </div>
      </div>
    </div>
  );
}

export default Home;



