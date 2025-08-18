import React, { useState, useRef, useCallback } from 'react';
import { Upload, Camera, FileImage, CheckCircle, XCircle, Clock, Eye } from 'lucide-react';
import { predictionAPI } from '../utils/api';
import { MLTask } from '../types';
import { STRINGS, COLORS, FILE_CONSTRAINTS, POLLING } from '../constants';

const PredictPage: React.FC = () => {
  const [selectedFile, setSelectedFile] = useState<File | null>(null);
  const [preview, setPreview] = useState<string>('');
  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState<MLTask | null>(null);
  const [message, setMessage] = useState('');
  const [messageType, setMessageType] = useState<'success' | 'error'>('success');
  const [taskId, setTaskId] = useState<number | null>(null);
  const fileInputRef = useRef<HTMLInputElement>(null);

  const showMessage = (text: string, type: 'success' | 'error') => {
    setMessage(text);
    setMessageType(type);
    setTimeout(() => setMessage(''), 5000);
  };

  const handleFileSelect = (file: File) => {
    if (!file.type.startsWith('image/')) {
      showMessage(STRINGS.MSG_INVALID_FILE, 'error');
      return;
    }

    if (file.size > FILE_CONSTRAINTS.MAX_SIZE) {
      showMessage(STRINGS.MSG_FILE_TOO_LARGE, 'error');
      return;
    }

    setSelectedFile(file);
    setResult(null);
    
    const reader = new FileReader();
    reader.onload = (e) => {
      setPreview(e.target?.result as string);
    };
    reader.readAsDataURL(file);
  };

  const handleFileChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0];
    if (file) {
      handleFileSelect(file);
    }
  };

  const handleDrop = useCallback((e: React.DragEvent) => {
    e.preventDefault();
    const file = e.dataTransfer.files[0];
    if (file) {
      handleFileSelect(file);
    }
  }, []);

  const handleDragOver = useCallback((e: React.DragEvent) => {
    e.preventDefault();
  }, []);

  const pollTaskResult = async (taskId: number) => {
    const maxAttempts = POLLING.MAX_ATTEMPTS;
    let attempts = 0;
    
    const poll = async () => {
      try {
        const response = await predictionAPI.getTaskStatus(taskId);
        const task = response.data;
        
        if (task.status === 'SUCCEEDED') {
          setResult(task);
          setLoading(false);
          showMessage(STRINGS.MSG_PREDICTION_SUCCESS, 'success');
          return;
        } else if (task.status === 'FAILED') {
          setLoading(false);
          showMessage(STRINGS.MSG_PROCESSING_ERROR, 'error');
          return;
        } else if (attempts < maxAttempts) {
          attempts++;
          setTimeout(poll, POLLING.TASK_RESULT_INTERVAL);
        } else {
          setLoading(false);
          showMessage(STRINGS.MSG_TIMEOUT_EXCEEDED, 'error');
        }
      } catch (error) {
        console.error('Error polling task:', error);
        if (attempts < maxAttempts) {
          attempts++;
          setTimeout(poll, POLLING.TASK_RESULT_INTERVAL);
        } else {
          setLoading(false);
          showMessage(STRINGS.MSG_RESULT_ERROR, 'error');
        }
      }
    };
    
    poll();
  };

  const handleSubmit = async () => {
    if (!selectedFile) {
      showMessage(STRINGS.MSG_SELECT_FILE, 'error');
      return;
    }

    try {
      setLoading(true);
      setResult(null);
      
      const response = await predictionAPI.predict(selectedFile);
      const newTaskId = response.data.task_id;
      setTaskId(newTaskId);
      
      showMessage(STRINGS.MSG_IMAGE_SENT, 'success');
      
      // Start polling for result
      await pollTaskResult(newTaskId);
      
    } catch (error: any) {
      setLoading(false);
      showMessage(error.response?.data?.detail || STRINGS.MSG_FILE_SEND_ERROR, 'error');
    }
  };

  const resetForm = () => {
    setSelectedFile(null);
    setPreview('');
    setResult(null);
    setTaskId(null);
    if (fileInputRef.current) {
      fileInputRef.current.value = '';
    }
  };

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

  return (
    <div className="container">
      <h1 style={{ marginBottom: '32px', display: 'flex', alignItems: 'center', gap: '12px' }}>
        <Camera size={32} />
        {STRINGS.PREDICT_TITLE}
      </h1>

      {message && (
        <div className={`alert alert-${messageType === 'success' ? 'success' : 'error'}`}>
          {message}
        </div>
      )}

      <div className="grid grid-2">
        <div className="card">
          <h3 style={{ marginBottom: '20px' }}>{STRINGS.PREDICT_UPLOAD_TITLE}</h3>
          
          <div
            className={`file-upload ${loading ? 'disabled' : ''}`}
            onDrop={handleDrop}
            onDragOver={handleDragOver}
            onClick={() => !loading && fileInputRef.current?.click()}
          >
            <input
              ref={fileInputRef}
              type="file"
              accept="image/*"
              onChange={handleFileChange}
              style={{ display: 'none' }}
              disabled={loading}
            />
            
            {preview ? (
              <div>
                <img
                  src={preview}
                  alt="Preview"
                  style={{
                    maxWidth: '100%',
                    maxHeight: '200px',
                    borderRadius: '8px',
                    marginBottom: '16px'
                  }}
                />
                <p style={{ color: COLORS.TEXT_SECONDARY }}>
                  {selectedFile?.name}
                </p>
              </div>
            ) : (
              <div>
                <Upload size={48} style={{ color: COLORS.PRIMARY, marginBottom: '16px' }} />
                <p style={{ marginBottom: '8px', fontWeight: '500' }}>
                  {STRINGS.PREDICT_DRAG_DROP}
                </p>
                <p style={{ color: COLORS.TEXT_SECONDARY, fontSize: '14px' }}>
                  {STRINGS.PREDICT_FORMATS}
                </p>
              </div>
            )}
          </div>

          <div style={{ display: 'flex', gap: '12px', marginTop: '20px' }}>
            <button
              onClick={handleSubmit}
              disabled={!selectedFile || loading}
              className="btn btn-primary"
              style={{ flex: 1 }}
            >
              {loading ? (
                <>
                  <div className="spinner" style={{ width: '16px', height: '16px', marginRight: '8px' }} />
                  {STRINGS.PREDICT_PROCESSING}
                </>
              ) : (
                <>
                  <FileImage size={16} />
                  {STRINGS.PREDICT_ANALYZE}
                </>
              )}
            </button>
            
            {(selectedFile || result) && (
              <button
                onClick={resetForm}
                disabled={loading}
                className="btn btn-secondary"
              >
                {STRINGS.PREDICT_RESET}
              </button>
            )}
          </div>
        </div>

        <div className="card">
          <h3 style={{ marginBottom: '20px' }}>{STRINGS.PREDICT_RESULT_TITLE}</h3>
          
          {loading && taskId && (
            <div className="alert alert-info">
              <div style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
                <div className="spinner" style={{ width: '16px', height: '16px' }} />
                <span>{STRINGS.PROCESSING_IMAGE}... (ID: {taskId})</span>
              </div>
            </div>
          )}

          {result ? (
            <div>
              {result.status === 'SUCCEEDED' && result.result ? (
                <div className="prediction-result">
                  <h3>🌍 {STRINGS.PREDICT_LOCATION}: {result.result.location_name}</h3>
                  {result.result.confidence && (
                    <p>{STRINGS.PREDICT_CONFIDENCE}: {Math.round(result.result.confidence * 100)}%</p>
                  )}
                </div>
              ) : (
                <div className="alert alert-error">
                  <div style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
                    {getStatusIcon(result.status)}
                    <span>
                      {STRINGS.PREDICT_TASK_STATUS}: {result.status === 'FAILED' ? STRINGS.STATUS_PROCESSING_ERROR : result.status}
                    </span>
                  </div>
                </div>
              )}

              <div style={{ marginTop: '20px', padding: '16px', background: COLORS.GRAY_50, borderRadius: '8px' }}>
                <h4 style={{ marginBottom: '12px' }}>{STRINGS.PREDICT_TASK_DETAILS}</h4>
                <div style={{ display: 'grid', gap: '8px', fontSize: '14px' }}>
                  <div><strong>{STRINGS.PREDICT_TASK_ID}:</strong> {result.id}</div>
                  <div><strong>{STRINGS.PREDICT_TASK_MODEL}:</strong> {result.model_name}</div>
                  <div><strong>{STRINGS.PREDICT_TASK_CREATED}:</strong> {new Date(result.created_at).toLocaleString('en-US')}</div>
                  <div style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
                    <strong>{STRINGS.PREDICT_TASK_STATUS}:</strong>
                    {getStatusIcon(result.status)}
                    {result.status}
                  </div>
                </div>
              </div>
            </div>
          ) : (
            <div style={{ textAlign: 'center', padding: '40px', color: COLORS.TEXT_SECONDARY }}>
              <Eye size={48} style={{ marginBottom: '16px', opacity: 0.5 }} />
              <p>{STRINGS.PREDICT_WAITING_RESULT}</p>
            </div>
          )}
        </div>
      </div>

      <div className="card" style={{ marginTop: '32px' }}>
        <h3 style={{ marginBottom: '16px' }}>{STRINGS.PREDICT_TIPS_TITLE}</h3>
        <div style={{ display: 'grid', gap: '12px' }}>
          <div>• {STRINGS.PREDICT_TIP_1}</div>
          <div>• {STRINGS.PREDICT_TIP_2}</div>
          <div>• {STRINGS.PREDICT_TIP_3}</div>
          <div>• {STRINGS.PREDICT_TIP_4}</div>
        </div>
      </div>
    </div>
  );
};

export default PredictPage;
