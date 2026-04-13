import React from 'react';
import { BrowserRouter as Router, Routes, Route, Navigate } from 'react-router-dom';
import { Login } from './pages/Login';
import { Register } from './pages/Register';
import { Dashboard } from './pages/Dashboard';
import { Shipments } from './pages/Shipments';
import { Payments } from './pages/Payments';
import { AdminPanel } from './pages/AdminPanel';
import { Agents } from './pages/Agents';

function App() {
  const isAuthenticated = () => {
    return localStorage.getItem('token') !== null;
  };

  const ProtectedRoute = ({ children, requiredRoles }: { children: React.ReactNode, requiredRoles?: string[] }) => {
    if (!isAuthenticated()) {
      return <Navigate to="/login" />;
    }
    if (requiredRoles && requiredRoles.length > 0) {
      const userRole = localStorage.getItem('userRole') || 'CUSTOMER';
      if (!requiredRoles.includes(userRole) && userRole !== 'ADMIN') {
         return <Navigate to="/dashboard" />;
      }
    }
    return <>{children}</>;
  };

  return (
    <Router>
      <Routes>
        <Route path="/login" element={<Login />} />
        <Route path="/register" element={<Register />} />
        
        <Route path="/" element={<Navigate to="/dashboard" />} />
        
        <Route path="/dashboard" element={
          <ProtectedRoute>
            <Dashboard />
          </ProtectedRoute>
        } />
        
        <Route path="/shipments" element={
          <ProtectedRoute>
            <Shipments />
          </ProtectedRoute>
        } />

        <Route path="/payments" element={
          <ProtectedRoute>
            <Payments />
          </ProtectedRoute>
        } />

        <Route path="/admin" element={
          <ProtectedRoute requiredRoles={['ADMIN']}>
            <AdminPanel />
          </ProtectedRoute>
        } />

        <Route path="/agents" element={
          <ProtectedRoute requiredRoles={['ADMIN']}>
            <Agents />
          </ProtectedRoute>
        } />
      </Routes>
    </Router>
  );
}

export default App;
