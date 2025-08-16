export { STRINGS } from './strings';
export { COLORS, SIZES, TRANSITIONS, Z_INDEX } from './colors';

export const API_ENDPOINTS = {
  AUTH: {
    SIGNUP: '/auth/signup',
    SIGNIN: '/auth/signin',
  },
  BALANCE: {
    GET: '/balance/',
    TOPUP: '/balance/topup',
    WITHDRAW: '/balance/withdraw',
    HISTORY: '/balance/history',
  },
  PREDICTION: {
    PREDICT: '/prediction/predict',
    HISTORY: '/prediction/history',
    TASK: '/prediction/task',
  },
  ADMIN: {
    TRANSACTIONS: '/admin/transactions',
    USER_TOPUP: '/admin/users',
  },
} as const;

export const ROUTES = {
  HOME: '/',
  LOGIN: '/login',
  REGISTER: '/register',
  PREDICT: '/predict',
  BALANCE: '/balance',
  HISTORY: '/history',
  ADMIN: '/admin',
} as const;

export const FILE_CONSTRAINTS = {
  MAX_SIZE: 10 * 1024 * 1024, // 10MB
  ACCEPTED_TYPES: ['image/jpeg', 'image/jpg', 'image/png', 'image/gif'],
  ACCEPTED_EXTENSIONS: ['.jpg', '.jpeg', '.png', '.gif'],
} as const;

export const POLLING = {
  TASK_RESULT_INTERVAL: 1000, // 1 second
  MAX_ATTEMPTS: 30, // 30 seconds total
} as const;

export const PASSWORD_CONSTRAINTS = {
  MIN_LENGTH: 10,
} as const;
