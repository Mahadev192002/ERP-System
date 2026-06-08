// src/services/api.js
// ============================================================
// Centralized API client - all HTTP calls go through here
// Using axios with interceptors for automatic auth token injection
// ============================================================

import axios from 'axios';

// Base URL - in development, requests proxy to http://localhost:8000
// In production, set REACT_APP_API_URL in your .env
const BASE_URL = process.env.REACT_APP_API_URL || '/api/v1';

// Create axios instance with default config
const api = axios.create({
  baseURL: BASE_URL,
  timeout: 30000, // 30 second timeout
  headers: {
    'Content-Type': 'application/json',
  },
});

// ---- REQUEST INTERCEPTOR ----
// Automatically adds JWT token to every request
// So you don't have to manually add it in every API call
api.interceptors.request.use(
  (config) => {
    const token = localStorage.getItem('access_token');
    if (token) {
      config.headers.Authorization = `Bearer ${token}`;
    }
    return config;
  },
  (error) => Promise.reject(error)
);

// ---- RESPONSE INTERCEPTOR ----
// Automatically handles token refresh when access token expires
api.interceptors.response.use(
  (response) => response,
  async (error) => {
    const originalRequest = error.config;
    
    // If 401 and we haven't tried refreshing yet
    if (error.response?.status === 401 && !originalRequest._retry) {
      originalRequest._retry = true;
      
      try {
        const refreshToken = localStorage.getItem('refresh_token');
        if (refreshToken) {
          const { data } = await axios.post(`${BASE_URL}/auth/refresh`, {
            refresh_token: refreshToken
          });
          localStorage.setItem('access_token', data.access_token);
          originalRequest.headers.Authorization = `Bearer ${data.access_token}`;
          return api(originalRequest); // Retry the original request
        }
      } catch {
        // Refresh failed - logout user
        localStorage.clear();
        window.location.href = '/login';
      }
    }
    
    return Promise.reject(error);
  }
);

// ============================================================
// AUTH API
// ============================================================
export const authAPI = {
  login: (email, password) => api.post('/auth/login', { email, password }),
  register: (data) => api.post('/auth/register', data),
  getMe: () => api.get('/auth/me'),
  changePassword: (data) => api.put('/auth/change-password', data),
  forgotPassword: (email) => api.post('/auth/forgot-password', { email }),
  logout: () => { localStorage.clear(); window.location.href = '/login'; }
};

// ============================================================
// DASHBOARD API
// ============================================================
export const dashboardAPI = {
  getKPIs: () => api.get('/dashboard/kpi'),
  getRevenueChart: (year) => api.get(`/dashboard/revenue-chart?year=${year}`),
  getRecentActivity: () => api.get('/dashboard/recent-activity'),
  getInventorySummary: () => api.get('/dashboard/inventory-summary'),
};

// ============================================================
// INVENTORY API
// ============================================================
export const inventoryAPI = {
  // Products
  getProducts: (params) => api.get('/inventory/products', { params }),
  getProduct: (id) => api.get(`/inventory/products/${id}`),
  createProduct: (data) => api.post('/inventory/products', data),
  updateProduct: (id, data) => api.put(`/inventory/products/${id}`, data),
  deleteProduct: (id) => api.delete(`/inventory/products/${id}`),
  getLowStock: () => api.get('/inventory/products/low-stock'),
  
  // Stock Transactions
  recordTransaction: (data) => api.post('/inventory/stock-transactions', data),
  
  // Categories
  getCategories: () => api.get('/inventory/categories'),
  createCategory: (data) => api.post('/inventory/categories', data),
  
  // Suppliers
  getSuppliers: (search) => api.get('/inventory/suppliers', { params: { search } }),
  createSupplier: (data) => api.post('/inventory/suppliers', data),
  
  // Warehouses
  getWarehouses: () => api.get('/inventory/warehouses'),
  createWarehouse: (data) => api.post('/inventory/warehouses', data),
};

// ============================================================
// HR API
// ============================================================
export const hrAPI = {
  getDepartments: () => api.get('/hr/departments'),
  createDepartment: (data) => api.post('/hr/departments', data),
  
  getEmployees: (params) => api.get('/hr/employees', { params }),
  getEmployee: (id) => api.get(`/hr/employees/${id}`),
  createEmployee: (data) => api.post('/hr/employees', data),
  updateEmployee: (id, data) => api.put(`/hr/employees/${id}`, data),
  
  markAttendance: (data) => api.post('/hr/attendance', data),
  getAttendance: (empId, month, year) => api.get(`/hr/attendance/${empId}?month=${month}&year=${year}`),
  
  submitLeave: (data) => api.post('/hr/leave-requests', data),
  processLeave: (id, data) => api.put(`/hr/leave-requests/${id}/process`, data),
  
  generatePayroll: (data) => api.post('/hr/payroll', data),
};

// ============================================================
// FINANCE API
// ============================================================
export const financeAPI = {
  getExpenses: (params) => api.get('/finance/expenses', { params }),
  createExpense: (data) => api.post('/finance/expenses', data),
  approveExpense: (id, approve, reason) =>
    api.put(`/finance/expenses/${id}/approve?approve=${approve}${reason ? `&reason=${reason}` : ''}`),
  
  getInvoices: (params) => api.get('/finance/invoices', { params }),
  createInvoice: (data) => api.post('/finance/invoices', data),
  
  getRevenues: (params) => api.get('/finance/revenues', { params }),
  createRevenue: (data) => api.post('/finance/revenues', data),
  
  getFinancialSummary: (year, month) =>
    api.get(`/finance/summary?year=${year}${month ? `&month=${month}` : ''}`),
};

// ============================================================
// ORDERS API
// ============================================================
export const ordersAPI = {
  getCustomers: (params) => api.get('/orders/customers', { params }),
  createCustomer: (data) => api.post('/orders/customers', data),
  
  getOrders: (params) => api.get('/orders/', { params }),
  createOrder: (data) => api.post('/orders/', data),
  updateOrderStatus: (id, data) => api.put(`/orders/${id}/status`, data),
  
  recordPayment: (data) => api.post('/orders/payments', data),
  getOrderStats: () => api.get('/orders/stats/overview'),
};

// ============================================================
// USERS API
// ============================================================
export const usersAPI = {
  getUsers: (params) => api.get('/users/', { params }),
  getUser: (id) => api.get(`/users/${id}`),
  updateUser: (id, data) => api.put(`/users/${id}`, data),
  deleteUser: (id) => api.delete(`/users/${id}`),
};

export default api;
