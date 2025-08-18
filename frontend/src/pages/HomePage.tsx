import React from 'react';
import { Link } from 'react-router-dom';
import { Camera, DollarSign, History, Upload, Shield, Zap } from 'lucide-react';
import { useAuth } from '../hooks/useAuth';
import { STRINGS, ROUTES, COLORS } from '../constants';

const HomePage: React.FC = () => {
  const { user } = useAuth();

  return (
    <div className="container">
      <div style={{ 
        textAlign: 'center', 
        padding: '60px 0',
        background: COLORS.GRADIENT_PRIMARY,
        color: 'white',
        borderRadius: '12px',
        marginBottom: '40px'
      }}>
        <h1 style={{ fontSize: '48px', marginBottom: '16px', fontWeight: '700' }}>
          {STRINGS.HOME_TITLE}
        </h1>
        <p style={{ fontSize: '20px', opacity: '0.9', marginBottom: '32px' }}>
          {STRINGS.HOME_SUBTITLE}
        </p>
        <Link to={ROUTES.PREDICT} className="btn btn-primary" style={{ fontSize: '18px', padding: '16px 32px' }}>
          <Camera size={20} />
          {STRINGS.HOME_UPLOAD_BUTTON}
        </Link>
      </div>

      <div style={{ marginBottom: '40px' }}>
        <h2 style={{ textAlign: 'center', marginBottom: '32px', color: COLORS.TEXT_PRIMARY }}>
          {STRINGS.HOME_FEATURES_TITLE}
        </h2>
        
        <div className="grid grid-2">
          <div className="card text-center">
            <Camera size={48} style={{ color: COLORS.PRIMARY, margin: '0 auto 16px' }} />
            <h3 style={{ marginBottom: '12px' }}>{STRINGS.FEATURE_RECOGNITION_TITLE}</h3>
            <p style={{ color: COLORS.TEXT_SECONDARY, marginBottom: '20px' }}>
              {STRINGS.FEATURE_RECOGNITION_DESC}
            </p>
            <Link to={ROUTES.PREDICT} className="btn btn-primary">
              {STRINGS.COMMON_TRY_AGAIN}
            </Link>
          </div>

          <div className="card text-center">
            <DollarSign size={48} style={{ color: COLORS.SUCCESS, margin: '0 auto 16px' }} />
            <h3 style={{ marginBottom: '12px' }}>{STRINGS.FEATURE_BALANCE_TITLE}</h3>
            <p style={{ color: COLORS.TEXT_SECONDARY, marginBottom: '20px' }}>
              {STRINGS.FEATURE_BALANCE_DESC}
            </p>
            <Link to={ROUTES.BALANCE} className="btn btn-primary">
              {STRINGS.NAV_BALANCE}
            </Link>
          </div>

          <div className="card text-center">
            <History size={48} style={{ color: '#6f42c1', margin: '0 auto 16px' }} />
            <h3 style={{ marginBottom: '12px' }}>{STRINGS.FEATURE_HISTORY_TITLE}</h3>
            <p style={{ color: COLORS.TEXT_SECONDARY, marginBottom: '20px' }}>
              {STRINGS.FEATURE_HISTORY_DESC}
            </p>
            <Link to={ROUTES.HISTORY} className="btn btn-primary">
              {STRINGS.NAV_HISTORY}
            </Link>
          </div>

          {user?.role === 'ADMIN' && (
            <div className="card text-center">
              <Shield size={48} style={{ color: COLORS.ERROR, margin: '0 auto 16px' }} />
              <h3 style={{ marginBottom: '12px' }}>{STRINGS.FEATURE_ADMIN_TITLE}</h3>
              <p style={{ color: COLORS.TEXT_SECONDARY, marginBottom: '20px' }}>
                {STRINGS.FEATURE_ADMIN_DESC}
              </p>
              <Link to={ROUTES.ADMIN} className="btn btn-primary">
                {STRINGS.NAV_ADMIN}
              </Link>
            </div>
          )}
        </div>
      </div>

      <div className="card">
        <h3 style={{ marginBottom: '20px' }}>{STRINGS.HOME_HOW_IT_WORKS}</h3>
        
        <div style={{ display: 'grid', gap: '24px' }}>
          <div style={{ display: 'flex', gap: '16px', alignItems: 'flex-start' }}>
            <div style={{
              background: COLORS.PRIMARY,
              color: 'white',
              borderRadius: '50%',
              width: '32px',
              height: '32px',
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'center',
              fontWeight: 'bold',
              flexShrink: 0
            }}>
              1
            </div>
            <div>
              <h4 style={{ marginBottom: '8px' }}>{STRINGS.STEP_1_TITLE}</h4>
              <p style={{ color: COLORS.TEXT_SECONDARY, margin: 0 }}>
                {STRINGS.STEP_1_DESC}
              </p>
            </div>
          </div>

          <div style={{ display: 'flex', gap: '16px', alignItems: 'flex-start' }}>
            <div style={{
              background: COLORS.SUCCESS,
              color: 'white',
              borderRadius: '50%',
              width: '32px',
              height: '32px',
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'center',
              fontWeight: 'bold',
              flexShrink: 0
            }}>
              2
            </div>
            <div>
              <h4 style={{ marginBottom: '8px' }}>{STRINGS.STEP_2_TITLE}</h4>
              <p style={{ color: COLORS.TEXT_SECONDARY, margin: 0 }}>
                {STRINGS.STEP_2_DESC}
              </p>
            </div>
          </div>

          <div style={{ display: 'flex', gap: '16px', alignItems: 'flex-start' }}>
            <div style={{
              background: '#6f42c1',
              color: 'white',
              borderRadius: '50%',
              width: '32px',
              height: '32px',
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'center',
              fontWeight: 'bold',
              flexShrink: 0
            }}>
              3
            </div>
            <div>
              <h4 style={{ marginBottom: '8px' }}>{STRINGS.STEP_3_TITLE}</h4>
              <p style={{ color: COLORS.TEXT_SECONDARY, margin: 0 }}>
                {STRINGS.STEP_3_DESC}
              </p>
            </div>
          </div>
        </div>
      </div>

      <div className="card" style={{ background: COLORS.GRAY_50 }}>
        <div style={{ textAlign: 'center' }}>
          <Zap size={48} style={{ color: COLORS.WARNING, margin: '0 auto 16px' }} />
          <h3 style={{ marginBottom: '16px' }}>{STRINGS.HOME_READY_TO_START}</h3>
          <p style={{ color: COLORS.TEXT_SECONDARY, marginBottom: '24px' }}>
            {STRINGS.HOME_TRY_NOW}
          </p>
          <Link to={ROUTES.PREDICT} className="btn btn-primary" style={{ fontSize: '16px', padding: '12px 24px' }}>
            <Upload size={18} />
            {STRINGS.HOME_UPLOAD_FIRST}
          </Link>
        </div>
      </div>
    </div>
  );
};

export default HomePage;
