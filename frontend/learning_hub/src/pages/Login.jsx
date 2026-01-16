import React, { useState } from 'react';
import { useNavigate, useParams } from 'react-router-dom';
import { authAPI } from '../utils/api';
import { setAuth } from '../utils/auth';

function Login() {
  const { role } = useParams();
  const navigate = useNavigate();
  const [isSignup, setIsSignup] = useState(false);
  const [formData, setFormData] = useState({
    email: '',
    password: '',
    name: ''
  });
  const [error, setError] = useState('');
  const [loading, setLoading] = useState(false);

  const isAdmin = role === 'admin';

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError('');
    setLoading(true);

    try {
      let response;
      
      if (isAdmin) {
        response = await authAPI.adminLogin({
          email: formData.email,
          password: formData.password
        });
      } else if (isSignup) {
        if (role === 'student') {
          response = await authAPI.studentSignup(formData);
        } else {
          response = await authAPI.instructorSignup(formData);
        }
      } else {
        if (role === 'student') {
          response = await authAPI.studentLogin(formData);
        } else {
          response = await authAPI.instructorLogin(formData);
        }
      }

      const { access_token, role: userRole, user_id, name } = response.data;
      setAuth(access_token, userRole, user_id, name);

      // Redirect based on role
      if (userRole === 'student') {
        navigate('/student/dashboard');
      } else if (userRole === 'instructor') {
        navigate('/instructor/dashboard');
      } else if (userRole === 'admin') {
        navigate('/admin/dashboard');
      }
    } catch (err) {
      const detail = err.response?.data?.detail;

      if (Array.isArray(detail)) {
        setError(detail[0]?.msg || 'Authentication failed');
      } else if (typeof detail === 'string') {
        setError(detail);
      } else {
        setError('Authentication failed');
      }

    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="home-container">
      <div className="home-card">
        <h1>
          {isAdmin ? 'Admin Login' : `${role.charAt(0).toUpperCase() + role.slice(1)} ${isSignup ? 'Signup' : 'Login'}`}
        </h1>
        <p style={{ marginBottom: '24px' }}>
          {isAdmin ? 'Enter admin credentials' : isSignup ? 'Create your account' : 'Welcome back!'}
        </p>

        {error && (
          <div className="alert alert-error">{error}</div>
        )}

        <form onSubmit={handleSubmit}>
          {isSignup && !isAdmin && (
            <div className="input-group">
              <label>Name</label>
              <input
                type="text"
                value={formData.name}
                onChange={(e) => setFormData({ ...formData, name: e.target.value })}
                required
                placeholder="Enter your full name"
              />
            </div>
          )}

          <div className="input-group">
            <label>{isAdmin ? 'Username' : 'Email'}</label>
            <input
              type={isAdmin ? 'text' : 'email'}
              value={formData.email}
              onChange={(e) => setFormData({ ...formData, email: e.target.value })}
              required
              placeholder={isAdmin ? 'admin' : 'your@email.com'}
            />
          </div>

          <div className="input-group">
            <label>Password</label>
            <input
              type="password"
              value={formData.password}
              onChange={(e) => setFormData({ ...formData, password: e.target.value })}
              required
              placeholder={isAdmin ? '123456' : 'Enter password'}
            />
          </div>

          <button 
            type="submit" 
            className="btn btn-primary" 
            style={{ width: '100%' }}
            disabled={loading}
          >
            {loading ? 'Processing...' : (isSignup ? 'Sign Up' : 'Login')}
          </button>
        </form>

        {!isAdmin && (
          <div style={{ marginTop: '16px', textAlign: 'center' }}>
            <button
              type="button"
              className="btn btn-secondary"
              style={{ width: '100%' }}
              onClick={() => {
                setIsSignup(!isSignup);
                setError('');
              }}
            >
              {isSignup ? 'Already have an account? Login' : 'Create new account'}
            </button>
          </div>
        )}

        <div style={{ marginTop: '16px', textAlign: 'center' }}>
          <button
            type="button"
            style={{ background: 'none', border: 'none', color: '#667eea', cursor: 'pointer', textDecoration: 'underline' }}
            onClick={() => navigate('/')}
          >
            ← Back to Home
          </button>
        </div>
      </div>
    </div>
  );
}

export default Login;