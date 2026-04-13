import axios from 'axios';

const API_BASE_URL = 'http://127.0.0.1:8000';

export const apiClient = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

// Interceptor to add auth token
apiClient.interceptors.request.use((config) => {
  const token = localStorage.getItem('token');
  if (token && config.headers) {
    config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
});

// Response interceptor for error handling
apiClient.interceptors.response.use(
  (response) => response,
  (error) => {
    // Log the error for debugging
    console.error('API Error:', error.response?.status, error.response?.data);
    
    if (error.response?.status === 401) {
      // Unauthorized - clear auth and redirect to login
      localStorage.removeItem('token');
      localStorage.removeItem('userRole');
      localStorage.removeItem('userId');
      
      // Redirect after a short delay to ensure error is handled first
      setTimeout(() => {
        window.location.href = '/login';
      }, 100);
      
      return Promise.reject({
        ...error,
        message: 'Session expired. Please login again.'
      });
    }
    
    if (error.response?.status === 403) {
      // Forbidden - user doesn't have permission
      return Promise.reject({
        ...error,
        message: 'You do not have permission to perform this action.'
      });
    }
    
    if (error.response?.status === 500) {
      // Server error
      return Promise.reject({
        ...error,
        message: 'Server error. Please try again later.'
      });
    }
    
    return Promise.reject(error);
  }
);

// Auth API
export const authApi = {
  registerCustomer: (data: any) => apiClient.post('/auth/register/customer', data),
  registerCourier: (data: any) => apiClient.post('/auth/register/agent', data),
  login: (data: any) => apiClient.post('/auth/login', data),
};

// Shipments API
export const shipmentsApi = {
  create: (data: any) => apiClient.post('/shipments/', data),
  getAll: () => apiClient.get('/shipments/'),
  search: (query: string) => apiClient.get(`/shipments/search?q=${query}`),
  getById: (id: number) => apiClient.get(`/shipments/${id}`),
  updateStatus: (id: number, data: any) => apiClient.put(`/shipments/${id}/status`, data),
};

// Payments API
export const paymentsApi = {
  process: (data: any) => apiClient.post('/payments/process', data),
  search: (query: string) => apiClient.get(`/payments/search?q=${query}`),
};

// Tracking API (if available)
export const trackingApi = {
  getByShipment: (shipmentId: number) => apiClient.get(`/tracking/shipment/${shipmentId}`),
};

// Dashboard API
export const dashboardApi = {
  getSummary: () => apiClient.get('/dashboard/summary'),
  getAdminSummary: () => apiClient.get('/dashboard/admin/summary'),
};

// Admin API
export const adminApi = {
  getAgents: () => apiClient.get('/admin/data/agents'),
  getVehicles: () => apiClient.get('/admin/data/vehicles'),
  getRoutes: () => apiClient.get('/admin/data/routes'),
  assignAgent: (data: any) => apiClient.post('/admin/assign', data),
  calculateRatings: () => apiClient.post('/admin/jobs/calculate-ratings'),
  processPayments: () => apiClient.post('/admin/jobs/process-payments'),
  archiveShipments: (months: number) => apiClient.post(`/admin/jobs/archive-shipments?months=${months}`),
  getRevenue: (year: number, month: number) => apiClient.get(`/admin/reports/revenue?year=${year}&month=${month}`),
};
