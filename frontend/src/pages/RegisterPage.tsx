import React, { useState } from 'react';
import { Link, Navigate } from 'react-router-dom';
import { UserPlus, LogIn } from 'lucide-react';
import { authAPI } from '../utils/api';
import { useAuth } from '../hooks/useAuth';
import { RegisterRequest } from '../types';
import { STRINGS, ROUTES, COLORS, PASSWORD_CONSTRAINTS } from '../constants';

const RegisterPage: React.FC = () => {
  const { login, isAuthenticated } = useAuth();
  const [formData, setFormData] = useState<RegisterRequest>({
    email: '',
    password: '',
    name: '',
  });
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');

  if (isAuthenticated) {
    return <Navigate to={ROUTES.HOME} replace />;
  }

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setLoading(true);
    setError('');

    try {
      const response = await authAPI.register(formData);
      login(response.data.token);
    } catch (error: any) {
      setError(error.response?.data?.detail || STRINGS.MSG_REGISTRATION_ERROR);
    } finally {
      setLoading(false);
    }
  };

  const handleChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    setFormData(prev => ({
      ...prev,
      [e.target.name]: e.target.value
    }));
  };

  return (
    <div style={{ 
      minHeight: '100vh', 
      display: 'flex', 
      alignItems: 'center', 
      justifyContent: 'center',
      background: COLORS.GRADIENT_PRIMARY
    }}>
      <div style={{ width: '100%', maxWidth: '400px', padding: '20px' }}>
        <div className="card">
          <div className="text-center mb-4">
            <h1 style={{ color: COLORS.TEXT_PRIMARY, marginBottom: '8px' }}>
              {STRINGS.AUTH_REGISTER_TITLE}
            </h1>
            <p style={{ color: COLORS.TEXT_SECONDARY }}>
              {STRINGS.AUTH_REGISTER_SUBTITLE}
            </p>
          </div>

          {error && (
            <div className="alert alert-error">
              {error}
            </div>
          )}

          <form onSubmit={handleSubmit}>
            <div className="form-group">
              <label className="form-label">{STRINGS.AUTH_NAME}</label>
              <input
                type="text"
                name="name"
                value={formData.name}
                onChange={handleChange}
                className="form-control"
                required
                autoComplete="name"
              />
            </div>

            <div className="form-group">
              <label className="form-label">{STRINGS.AUTH_EMAIL}</label>
              <input
                type="email"
                name="email"
                value={formData.email}
                onChange={handleChange}
                className="form-control"
                required
                autoComplete="email"
              />
            </div>

            <div className="form-group">
              <label className="form-label">{STRINGS.AUTH_PASSWORD}</label>
              <input
                type="password"
                name="password"
                value={formData.password}
                onChange={handleChange}
                className="form-control"
                required
                autoComplete="new-password"
                minLength={PASSWORD_CONSTRAINTS.MIN_LENGTH}
              />
              <small style={{ color: COLORS.TEXT_SECONDARY, fontSize: '12px' }}>
                {STRINGS.AUTH_PASSWORD_MIN}
              </small>
            </div>

            <button 
              type="submit" 
              className="btn btn-primary"
              disabled={loading}
              style={{ width: '100%', marginBottom: '16px' }}
            >
              <UserPlus size={16} />
              {loading ? STRINGS.AUTH_REGISTERING : STRINGS.AUTH_REGISTER_BUTTON}
            </button>
          </form>

          <div className="text-center">
            <p style={{ color: COLORS.TEXT_SECONDARY, marginBottom: '12px' }}>
              {STRINGS.AUTH_HAVE_ACCOUNT}
            </p>
            <Link to={ROUTES.LOGIN} className="btn btn-secondary">
              <LogIn size={16} />
              {STRINGS.AUTH_LOGIN_BUTTON}
            </Link>
          </div>
        </div>
      </div>
    </div>
  );
};

export default RegisterPage;
