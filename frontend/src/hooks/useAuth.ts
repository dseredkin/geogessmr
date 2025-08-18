import { useState, useEffect, createContext, useContext, ReactNode } from 'react';
import { User } from '../types';

interface AuthContextType {
  user: User | null;
  token: string | null;
  login: (token: string) => void;
  logout: () => void;
  isAuthenticated: boolean;
}

const AuthContext = createContext<AuthContextType | undefined>(undefined);

export const useAuth = () => {
  const context = useContext(AuthContext);
  if (context === undefined) {
    throw new Error('useAuth must be used within an AuthProvider');
  }
  return context;
};

export const useAuthProvider = () => {
  const [token, setToken] = useState<string | null>(null);
  const [user, setUser] = useState<User | null>(null);

  useEffect(() => {
    const savedToken = localStorage.getItem('token');
    if (savedToken) {
      setToken(savedToken);
      // In real app, this would be a request to get user data
      // For simplicity, parsing token (shouldn't do this in reality)
      try {
        const payload = JSON.parse(atob(savedToken.split('.')[1]));
        setUser({
          id: parseInt(payload.sub),
          email: payload.email,
          name: payload.email.split('@')[0], // Simplification
          role: payload.role || 'USER'
        });
      } catch (error) {
        localStorage.removeItem('token');
        setToken(null);
      }
    }
  }, []);

  const login = (newToken: string) => {
    localStorage.setItem('token', newToken);
    setToken(newToken);
    
    try {
      const payload = JSON.parse(atob(newToken.split('.')[1]));
      setUser({
        id: parseInt(payload.sub),
        email: payload.email,
        name: payload.email.split('@')[0],
        role: payload.role || 'USER'
      });
    } catch (error) {
      console.error('Failed to parse token:', error);
    }
  };

  const logout = () => {
    localStorage.removeItem('token');
    setToken(null);
    setUser(null);
  };

  return {
    user,
    token,
    login,
    logout,
    isAuthenticated: !!token,
  };
};

export { AuthContext };
