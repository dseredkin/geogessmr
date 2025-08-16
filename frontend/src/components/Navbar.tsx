import React from 'react';
import { Link, useLocation } from 'react-router-dom';
import { LogOut, User } from 'lucide-react';
import { useAuth } from '../hooks/useAuth';
import BalanceDisplay from './BalanceDisplay';
import { STRINGS, ROUTES } from '../constants';

const Navbar: React.FC = () => {
  const { user, logout, isAuthenticated } = useAuth();
  const location = useLocation();

  const isActive = (path: string) => location.pathname === path;

  if (!isAuthenticated) {
    return null;
  }

  return (
    <nav className="navbar">
      <div className="container">
        <div className="navbar-content">
          <Link to={ROUTES.HOME} className="navbar-brand">
            {STRINGS.APP_NAME}
          </Link>
          
          <div className="navbar-nav">
            <Link 
              to={ROUTES.HOME} 
              className={`navbar-link ${isActive(ROUTES.HOME) ? 'active' : ''}`}
            >
              {STRINGS.NAV_HOME}
            </Link>
            
            <Link 
              to={ROUTES.PREDICT} 
              className={`navbar-link ${isActive(ROUTES.PREDICT) ? 'active' : ''}`}
            >
              {STRINGS.NAV_PREDICTIONS}
            </Link>
            
            <Link 
              to={ROUTES.HISTORY} 
              className={`navbar-link ${isActive(ROUTES.HISTORY) ? 'active' : ''}`}
            >
              {STRINGS.NAV_HISTORY}
            </Link>
            
            <Link 
              to={ROUTES.BALANCE} 
              className={`navbar-link ${isActive(ROUTES.BALANCE) ? 'active' : ''}`}
            >
              {STRINGS.NAV_BALANCE}
            </Link>
            
            {user?.role === 'ADMIN' && (
              <Link 
                to={ROUTES.ADMIN} 
                className={`navbar-link ${isActive(ROUTES.ADMIN) ? 'active' : ''}`}
              >
                {STRINGS.NAV_ADMIN}
              </Link>
            )}
            
            <BalanceDisplay />
            
            <div style={{ display: 'flex', alignItems: 'center', gap: '12px' }}>
              <div style={{ display: 'flex', alignItems: 'center', gap: '4px' }}>
                <User size={16} />
                <span>{user?.name}</span>
              </div>
              
              <button 
                onClick={logout}
                className="btn btn-secondary"
                style={{ padding: '6px 12px', fontSize: '12px' }}
              >
                <LogOut size={14} />
                {STRINGS.NAV_LOGOUT}
              </button>
            </div>
          </div>
        </div>
      </div>
    </nav>
  );
};

export default Navbar;
