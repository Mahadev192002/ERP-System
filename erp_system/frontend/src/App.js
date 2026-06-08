// src/App.js - Main React Application with Routes
import React from 'react';
import { BrowserRouter, Routes, Route, Navigate } from 'react-router-dom';
import { Toaster } from 'react-hot-toast';
import { AuthProvider, useAuth } from './store/AuthContext';

// Pages
import Login from './pages/Login';
import Dashboard from './pages/Dashboard';
import Layout from './components/layout/Layout';

// Inventory
import Products from './pages/inventory/Products';

// HR
import Employees from './pages/hr/Employees';

// Finance
import Expenses from './pages/finance/Expenses';
import Invoices from './pages/finance/Invoices';

// Orders
import Orders from './pages/orders/Orders';
import Customers from './pages/orders/Customers';

// Users
import Users from './pages/users/Users';

// Placeholder for pages not yet built
function ComingSoon({ title }) {
  return (
    <div style={{ display: 'flex', flexDirection: 'column', alignItems: 'center', justifyContent: 'center', minHeight: '50vh', color: '#6b7280' }}>
      <div style={{ fontSize: '3rem', marginBottom: '1rem' }}>🚧</div>
      <h2 style={{ margin: 0, color: '#374151' }}>{title}</h2>
      <p style={{ marginTop: '0.5rem' }}>This page is ready in the backend — connect the API to complete it.</p>
    </div>
  );
}

// Route guard — redirects to /login if not authenticated
function ProtectedRoute({ children, adminOnly = false }) {
  const { user, loading, isAdmin } = useAuth();
  if (loading) return (
    <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'center', minHeight: '100vh' }}>
      <div style={{ width: '40px', height: '40px', border: '3px solid #e2e8f0', borderTopColor: '#1e40af', borderRadius: '50%', animation: 'spin 0.8s linear infinite' }} />
      <style>{`@keyframes spin{to{transform:rotate(360deg)}}`}</style>
    </div>
  );
  if (!user) return <Navigate to="/login" replace />;
  if (adminOnly && !isAdmin) return <Navigate to="/dashboard" replace />;
  return children;
}

export default function App() {
  return (
    <AuthProvider>
      <BrowserRouter>
        {/* Toast notifications (top-right corner popups) */}
        <Toaster position="top-right" toastOptions={{
          duration: 3500,
          style: { borderRadius: '0.75rem', fontFamily: 'Inter, sans-serif', fontSize: '0.875rem' },
          success: { iconTheme: { primary: '#16a34a', secondary: '#fff' } },
          error: { iconTheme: { primary: '#dc2626', secondary: '#fff' } }
        }} />

        <Routes>
          {/* Public routes */}
          <Route path="/login" element={<Login />} />
          <Route path="/" element={<Navigate to="/dashboard" replace />} />

          {/* Protected routes — all wrapped in Layout (sidebar + header) */}
          <Route path="/" element={<ProtectedRoute><Layout /></ProtectedRoute>}>
            <Route path="dashboard" element={<Dashboard />} />

            {/* Inventory */}
            <Route path="inventory/products" element={<Products />} />
            <Route path="inventory/suppliers" element={<ComingSoon title="Suppliers Management" />} />
            <Route path="inventory/warehouses" element={<ComingSoon title="Warehouse Management" />} />

            {/* HR */}
            <Route path="hr/employees" element={<Employees />} />
            <Route path="hr/attendance" element={<ComingSoon title="Attendance Tracking" />} />
            <Route path="hr/leaves" element={<ComingSoon title="Leave Management" />} />
            <Route path="hr/payroll" element={<ComingSoon title="Payroll Processing" />} />

            {/* Finance */}
            <Route path="finance/expenses" element={<Expenses />} />
            <Route path="finance/invoices" element={<Invoices />} />
            <Route path="finance/revenues" element={<ComingSoon title="Revenue Tracking" />} />

            {/* Orders */}
            <Route path="orders/list" element={<Orders />} />
            <Route path="orders/customers" element={<Customers />} />

            {/* User Management — Admin only */}
            <Route path="users" element={<ProtectedRoute adminOnly><Users /></ProtectedRoute>} />

            {/* Catch-all inside layout */}
            <Route path="*" element={<Navigate to="/dashboard" replace />} />
          </Route>
        </Routes>
      </BrowserRouter>
    </AuthProvider>
  );
}
