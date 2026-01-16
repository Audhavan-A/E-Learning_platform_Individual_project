export const setAuth = (token, role, userId, name) => {
  localStorage.setItem('token', token);
  localStorage.setItem('role', role);
  localStorage.setItem('userId', userId);
  localStorage.setItem('name', name);
};

export const getAuth = () => {
  return {
    token: localStorage.getItem('token'),
    role: localStorage.getItem('role'),
    userId: localStorage.getItem('userId'),
    name: localStorage.getItem('name')
  };
};

export const clearAuth = () => {
  localStorage.removeItem('token');
  localStorage.removeItem('role');
  localStorage.removeItem('userId');
  localStorage.removeItem('name');
};

export const isAuthenticated = () => {
  return !!localStorage.getItem('token');
};