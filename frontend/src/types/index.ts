export interface User {
  id: number;
  email: string;
  name: string;
  role: 'USER' | 'ADMIN';
}

export interface AuthResponse {
  token: string;
  expires_at: string;
}

export interface Balance {
  id: number;
  owner_id: number;
  amount: string;
}

export interface Transaction {
  id: number;
  amount: string;
  balance_id: number;
  task_id?: number;
  timestamp: string;
}

export interface TransactionHistory {
  balance: Balance;
  transactions: Transaction[];
}

export interface PredictionRequest {
  file: File;
  choices?: string[];
}

export interface PredictionResponse {
  id: number;
  country_name: string;
  confidence?: number;
}

export interface MLTask {
  id: number;
  user_id: number;
  image_id: string;
  model_name: string;
  status: 'PENDING' | 'RUNNING' | 'SUCCEEDED' | 'FAILED';
  created_at: string;
  result?: PredictionResponse;
}

export interface MLTaskHistory {
  tasks: MLTask[];
}

export interface TopUpRequest {
  amount: string;
}

export interface WithdrawRequest {
  amount: string;
}

export interface RegisterRequest {
  email: string;
  password: string;
  name: string;
}

export interface LoginRequest {
  email: string;
  password: string;
}

export interface ApiError {
  detail: string;
  timestamp?: string;
}
