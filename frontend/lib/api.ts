/**
 * API Client for Crawler SaaS Platform
 */
import axios from 'axios';

const API_BASE_URL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000/api';

const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

// Request interceptor to add auth token
api.interceptors.request.use((config) => {
  if (typeof window !== 'undefined') {
    const token = localStorage.getItem('access_token');
    if (token) {
      config.headers.Authorization = `Bearer ${token}`;
    }
  }
  return config;
});

// Response interceptor to handle token refresh
api.interceptors.response.use(
  (response) => response,
  async (error) => {
    const originalRequest = error.config;
    
    if (error.response?.status === 401 && !originalRequest._retry) {
      originalRequest._retry = true;
      
      const refreshToken = localStorage.getItem('refresh_token');
      if (refreshToken) {
        try {
          const response = await axios.post(`${API_BASE_URL}/auth/refresh`, {
            refresh_token: refreshToken,
          });
          
          const { access_token, refresh_token } = response.data;
          localStorage.setItem('access_token', access_token);
          localStorage.setItem('refresh_token', refresh_token);
          
          originalRequest.headers.Authorization = `Bearer ${access_token}`;
          return api(originalRequest);
        } catch (refreshError) {
          localStorage.removeItem('access_token');
          localStorage.removeItem('refresh_token');
          window.location.href = '/login';
        }
      }
    }
    
    return Promise.reject(error);
  }
);

// Auth API
export const authApi = {
  login: (email: string, password: string) =>
    api.post('/auth/login', new URLSearchParams({ username: email, password }), {
      headers: { 'Content-Type': 'application/x-www-form-urlencoded' },
    }),
  
  register: (data: { email: string; username: string; password: string }) =>
    api.post('/auth/register', data),
  
  me: () => api.get('/auth/me'),
  
  logout: () => api.post('/auth/logout'),
};

// Projects API
export const projectsApi = {
  list: (params?: { page?: number; page_size?: number }) =>
    api.get('/projects', { params }),
  
  get: (id: number) => api.get(`/projects/${id}`),
  
  create: (data: { name: string; description?: string }) =>
    api.post('/projects', data),
  
  update: (id: number, data: { name?: string; description?: string }) =>
    api.patch(`/projects/${id}`, data),
  
  delete: (id: number) => api.delete(`/projects/${id}`),
};

// Crawlers API
export const crawlersApi = {
  list: (params?: { project_id?: number; page?: number; page_size?: number }) =>
    api.get('/crawlers', { params }),
  
  get: (id: number) => api.get(`/crawlers/${id}`),
  
  create: (data: any) => api.post('/crawlers', data),
  
  update: (id: number, data: any) => api.patch(`/crawlers/${id}`, data),
  
  delete: (id: number) => api.delete(`/crawlers/${id}`),
  
  run: (id: number) => api.post(`/crawlers/${id}/run`),
  
  test: (id: number, url: string) => api.post(`/crawlers/${id}/test?test_url=${url}`),
};

// Tasks API
export const tasksApi = {
  list: (params?: { crawler_id?: number; status?: string; page?: number; page_size?: number }) =>
    api.get('/tasks', { params }),
  
  get: (id: number) => api.get(`/tasks/${id}`),
  
  create: (data: { crawler_id: number; task_type?: string }) =>
    api.post('/tasks', data),
  
  cancel: (id: number) => api.delete(`/tasks/${id}`),
  
  logs: (id: number) => api.get(`/tasks/${id}/logs`),
};

// Datasets API
export const datasetsApi = {
  list: (params?: { crawler_id?: number; page?: number; page_size?: number }) =>
    api.get('/datasets', { params }),
  
  get: (id: number) => api.get(`/datasets/${id}`),
  
  data: (id: number, params?: { page?: number; page_size?: number }) =>
    api.get(`/datasets/${id}/data`, { params }),
  
  download: (id: number, format: string = 'json') =>
    api.get(`/datasets/${id}/download?format=${format}`, { responseType: 'blob' }),
};

// Billing API
export const billingApi = {
  plans: () => api.get('/billing/plans'),
  
  subscription: () => api.get('/billing/subscription'),
  
  usage: () => api.get('/billing/usage'),
  
  createCheckoutSession: (planId: string) =>
    api.post('/billing/checkout', { plan_id: planId }),
};

export default api;
