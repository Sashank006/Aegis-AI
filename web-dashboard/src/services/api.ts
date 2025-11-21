import axios from 'axios';
import { User, Issue, IssueUpdate, AuthResponse } from '../types';

const API_BASE_URL = 'http://localhost:8000';

const api = axios.create({
  baseURL: API_BASE_URL,
  timeout: 10000,
});

// Request interceptor to add auth token
api.interceptors.request.use(
  (config) => {
    const token = localStorage.getItem('access_token');
    if (token) {
      config.headers.Authorization = `Bearer ${token}`;
    }
    return config;
  },
  (error) => {
    return Promise.reject(error);
  }
);

// Response interceptor to handle auth errors
api.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error.response?.status === 401) {
      localStorage.removeItem('access_token');
      window.location.href = '/login';
    }
    return Promise.reject(error);
  }
);

export const authAPI = {
  login: async (email: string, password: string): Promise<AuthResponse> => {
    const formData = new FormData();
    formData.append('username', email);
    formData.append('password', password);
    
    const response = await api.post('/auth/login', formData, {
      headers: {
        'Content-Type': 'multipart/form-data',
      },
    });
    return response.data;
  },

  getCurrentUser: async (): Promise<User> => {
    const response = await api.get('/auth/me');
    return response.data;
  },
};

export const issuesAPI = {
  getIssues: async (skip: number = 0, limit: number = 100, filters?: {
    status?: string;
    issue_type?: string;
  }): Promise<Issue[]> => {
    const params: any = { skip, limit };
    if (filters?.status) params.status = filters.status;
    if (filters?.issue_type) params.issue_type = filters.issue_type;
    
    const response = await api.get('/issues/', { params });
    return response.data;
  },

  getIssue: async (issueId: number): Promise<Issue> => {
    const response = await api.get(`/issues/${issueId}`);
    return response.data;
  },

  updateIssue: async (issueId: number, updates: IssueUpdate): Promise<Issue> => {
    const response = await api.patch(`/issues/${issueId}`, updates);
    return response.data;
  },

  verifyIssue: async (issueId: number): Promise<any> => {
    const response = await api.post(`/issues/${issueId}/verify`);
    return response.data;
  },
};

export default api;

