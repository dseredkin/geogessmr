import React from 'react';
import { X, CheckCircle, XCircle, Clock } from 'lucide-react';
import { MLTask } from '../types';
import { STRINGS, COLORS } from '../constants';

interface TaskDetailsModalProps {
  task: MLTask | null;
  isOpen: boolean;
  onClose: () => void;
}

const TaskDetailsModal: React.FC<TaskDetailsModalProps> = ({ task, isOpen, onClose }) => {
  if (!isOpen || !task) return null;

  const getStatusIcon = (status: string) => {
    switch (status) {
      case 'SUCCEEDED':
        return <CheckCircle size={20} style={{ color: COLORS.SUCCESS }} />;
      case 'FAILED':
        return <XCircle size={20} style={{ color: COLORS.ERROR }} />;
      case 'RUNNING':
      case 'PENDING':
        return <Clock size={20} style={{ color: COLORS.WARNING }} />;
      default:
        return null;
    }
  };

  const getStatusText = (status: string) => {
    switch (status) {
      case 'SUCCEEDED':
        return STRINGS.STATUS_SUCCEEDED;
      case 'FAILED':
        return STRINGS.STATUS_FAILED;
      case 'RUNNING':
        return STRINGS.STATUS_RUNNING;
      case 'PENDING':
        return STRINGS.STATUS_PENDING;
      default:
        return status;
    }
  };

  return (
    <div style={{
      position: 'fixed',
      top: 0,
      left: 0,
      right: 0,
      bottom: 0,
      backgroundColor: 'rgba(0, 0, 0, 0.5)',
      display: 'flex',
      alignItems: 'center',
      justifyContent: 'center',
      zIndex: 1000,
      padding: '20px'
    }}>
      <div style={{
        backgroundColor: COLORS.WHITE,
        borderRadius: '12px',
        padding: '24px',
        maxWidth: '500px',
        width: '100%',
        maxHeight: '80vh',
        overflowY: 'auto'
      }}>
        <div style={{
          display: 'flex',
          justifyContent: 'space-between',
          alignItems: 'center',
          marginBottom: '20px'
        }}>
          <h2 style={{ margin: 0, color: COLORS.TEXT_PRIMARY }}>
            {STRINGS.TASK_DETAILS_TITLE}
          </h2>
          <button
            onClick={onClose}
            style={{
              background: 'none',
              border: 'none',
              cursor: 'pointer',
              padding: '4px',
              color: COLORS.TEXT_SECONDARY
            }}
          >
            <X size={24} />
          </button>
        </div>

        <div style={{ display: 'grid', gap: '16px' }}>
          <div>
            <strong>{STRINGS.PREDICT_TASK_ID}:</strong> #{task.id}
          </div>
          
          <div>
            <strong>{STRINGS.TABLE_USER_ID}:</strong> #{task.user_id}
          </div>
          
          <div>
            <strong>{STRINGS.PREDICT_TASK_MODEL}:</strong> {task.model_name}
          </div>
          
          <div>
            <strong>{STRINGS.PREDICT_TASK_CREATED}:</strong>{' '}
            {new Date(task.created_at).toLocaleString('en-US')}
          </div>
          
          <div style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
            <strong>{STRINGS.PREDICT_TASK_STATUS}:</strong>
            {getStatusIcon(task.status)}
            {getStatusText(task.status)}
          </div>

          {task.result ? (
            <div>
              <h3 style={{ 
                marginBottom: '12px', 
                color: COLORS.TEXT_PRIMARY,
                display: 'flex',
                alignItems: 'center',
                gap: '8px'
              }}>
                🌍 {STRINGS.TABLE_RESULT}
              </h3>
              
              <div style={{
                background: COLORS.GRADIENT_PRIMARY,
                color: COLORS.WHITE,
                padding: '16px',
                borderRadius: '8px',
                textAlign: 'center'
              }}>
                <div style={{ fontSize: '20px', fontWeight: 'bold', marginBottom: '8px' }}>
                  {task.result.location_name}
                </div>
                {task.result.confidence && (
                  <div style={{ opacity: 0.9 }}>
                    {STRINGS.PREDICT_CONFIDENCE}: {Math.round(task.result.confidence * 100)}%
                  </div>
                )}
              </div>
            </div>
          ) : (
            <div style={{
              textAlign: 'center',
              padding: '20px',
              color: COLORS.TEXT_SECONDARY,
              fontStyle: 'italic'
            }}>
              {STRINGS.TASK_DETAILS_NO_RESULT}
            </div>
          )}
        </div>

        <div style={{ marginTop: '24px', textAlign: 'center' }}>
          <button onClick={onClose} className="btn btn-primary">
            {STRINGS.TASK_DETAILS_CLOSE}
          </button>
        </div>
      </div>
    </div>
  );
};

export default TaskDetailsModal;
