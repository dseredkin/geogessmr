import axios, { AxiosResponse } from 'axios';
import {
  AuthResponse,
  Balance,
  TransactionHistory,
  MLTaskHistory,
  MLTask,
  TopUpRequest,
  WithdrawRequest,
  RegisterRequest,
  LoginRequest,
  PredictionResponse,
} from '../types';

const API_BASE_URL = '/api/v1';

const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

api.interceptors.request.use((config) => {
  const token = localStorage.getItem('token');
  if (token) {
    config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
});

api.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error.response?.status === 401) {
      localStorage.removeItem('token');
      window.location.href = '/login';
    }
    return Promise.reject(error);
  }
);

export const authAPI = {
  register: (data: RegisterRequest): Promise<AxiosResponse<AuthResponse>> =>
    api.post('/auth/signup', data),
  
  login: (data: LoginRequest): Promise<AxiosResponse<AuthResponse>> =>
    api.post('/auth/signin', data),
};

export const balanceAPI = {
  getBalance: (): Promise<AxiosResponse<Balance>> =>
    api.get('/balance/'),
  
  topUp: (data: TopUpRequest): Promise<AxiosResponse<Balance>> =>
    api.post('/balance/topup', data),
  
  withdraw: (data: WithdrawRequest): Promise<AxiosResponse<Balance>> =>
    api.post('/balance/withdraw', data),
  
  getHistory: (): Promise<AxiosResponse<TransactionHistory>> =>
    api.get('/balance/history'),
};

export const predictionAPI = {
  predict: (file: File, choices?: string[]): Promise<AxiosResponse<{ task_id: number }>> => {
    const formData = new FormData();
    formData.append('file', file);
    if (choices && choices.length > 0) {
      formData.append('choices', choices.join(','));
    }
    
    return api.post('/prediction/predict', formData, {
      headers: {
        'Content-Type': 'multipart/form-data',
      },
    });
  },
  
  getHistory: (): Promise<AxiosResponse<MLTaskHistory>> =>
    api.get('/prediction/history'),
  
  getTaskStatus: (taskId: number): Promise<AxiosResponse<MLTask>> =>
    api.get(`/prediction/task/${taskId}`),
};

export const adminAPI = {
  getAllTransactions: (): Promise<AxiosResponse<TransactionHistory[]>> =>
    api.get('/admin/transactions'),
  
  topUpUserBalance: (userId: number, amount: string): Promise<AxiosResponse<Balance>> =>
    api.post(`/admin/users/${userId}/topup`, { amount }),
};

export default api;
