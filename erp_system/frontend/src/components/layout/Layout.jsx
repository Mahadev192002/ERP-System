// src/components/layout/Layout.jsx - Main app layout wrapper
import React, { useState } from 'react';
import { Outlet } from 'react-router-dom';
import Sidebar from './Sidebar';
import { useAuth } from '../../store/AuthContext';
import { Bell, Search } from 'lucide-react';

export default function Layout() {
  const [collapsed, setCollapsed] = useState(false);
  const { user } = useAuth();

  return (
    <div style={{ display: 'flex', minHeight: '100vh', background: '#f8fafc', fontFamily: 'Inter, sans-serif' }}>
      <Sidebar collapsed={collapsed} setCollapsed={setCollapsed} />
      
      <div style={{ flex: 1, display: 'flex', flexDirection: 'column', overflow: 'hidden' }}>
        {/* Top Header */}
        <header style={{
          background: 'white', borderBottom: '1px solid #e2e8f0',
          padding: '0 1.5rem', height: '60px', display: 'flex', alignItems: 'center',
          gap: '1rem', flexShrink: 0
        }}>
          {/* Search */}
          <div style={{ flex: 1, maxWidth: '400px', position: 'relative' }}>
            <Search style={{ position: 'absolute', left: '10px', top: '50%', transform: 'translateY(-50%)', color: '#9ca3af' }} size={16} />
            <input placeholder="Search anything..."
              style={{
                width: '100%', padding: '0.5rem 0.75rem 0.5rem 2.25rem',
                border: '1px solid #e5e7eb', borderRadius: '0.5rem',
                fontSize: '0.875rem', outline: 'none', background: '#f9fafb', boxSizing: 'border-box'
              }} />
          </div>
          
          <div style={{ marginLeft: 'auto', display: 'flex', alignItems: 'center', gap: '1rem' }}>
            {/* Notifications */}
            <button style={{ background: 'none', border: 'none', cursor: 'pointer', position: 'relative', color: '#64748b' }}>
              <Bell size={20} />
              <span style={{
                position: 'absolute', top: '-4px', right: '-4px',
                background: '#ef4444', color: 'white', borderRadius: '50%',
                width: '16px', height: '16px', fontSize: '10px',
                display: 'flex', alignItems: 'center', justifyContent: 'center'
              }}>3</span>
            </button>
            
            {/* Avatar */}
            <div style={{
              width: '36px', height: '36px', borderRadius: '50%',
              background: 'linear-gradient(135deg, #1e40af, #7c3aed)',
              display: 'flex', alignItems: 'center', justifyContent: 'center',
              color: 'white', fontWeight: 700, fontSize: '0.875rem', cursor: 'pointer'
            }}>
              {user?.first_name?.[0]}{user?.last_name?.[0]}
            </div>
          </div>
        </header>

        {/* Page Content */}
        <main style={{ flex: 1, overflow: 'auto', padding: '1.5rem' }}>
          <Outlet />
        </main>
      </div>
    </div>
  );
}
