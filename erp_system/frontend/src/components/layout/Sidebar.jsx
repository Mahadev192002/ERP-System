// src/components/layout/Sidebar.jsx
import React, { useState } from 'react';
import { NavLink, useNavigate } from 'react-router-dom';
import { useAuth } from '../../store/AuthContext';
import {
  LayoutDashboard, Package, Users, DollarSign, ShoppingCart,
  UserCog, LogOut, Building2, Menu, X, ChevronRight,
  BarChart3, Boxes, Truck, Warehouse, UserCheck, Calendar,
  FileText, CreditCard, UserPlus, Settings
} from 'lucide-react';

const navItems = [
  { path: '/dashboard', label: 'Dashboard', icon: LayoutDashboard },
  {
    label: 'Inventory', icon: Package, children: [
      { path: '/inventory/products', label: 'Products', icon: Boxes },
      { path: '/inventory/suppliers', label: 'Suppliers', icon: Truck },
      { path: '/inventory/warehouses', label: 'Warehouses', icon: Warehouse },
    ]
  },
  {
    label: 'Human Resources', icon: Users, children: [
      { path: '/hr/employees', label: 'Employees', icon: UserCheck },
      { path: '/hr/attendance', label: 'Attendance', icon: Calendar },
      { path: '/hr/leaves', label: 'Leave Requests', icon: FileText },
      { path: '/hr/payroll', label: 'Payroll', icon: CreditCard },
    ]
  },
  {
    label: 'Finance', icon: DollarSign, children: [
      { path: '/finance/expenses', label: 'Expenses', icon: CreditCard },
      { path: '/finance/invoices', label: 'Invoices', icon: FileText },
      { path: '/finance/revenues', label: 'Revenue', icon: BarChart3 },
    ]
  },
  {
    label: 'Orders', icon: ShoppingCart, children: [
      { path: '/orders/list', label: 'All Orders', icon: ShoppingCart },
      { path: '/orders/customers', label: 'Customers', icon: UserPlus },
    ]
  },
  { path: '/users', label: 'User Management', icon: UserCog, adminOnly: true },
];

const BLUE = '#1e40af';
const DARK = '#0f172a';

export default function Sidebar({ collapsed, setCollapsed }) {
  const { user, logout, isAdmin } = useAuth();
  const [openMenus, setOpenMenus] = useState({ 'Inventory': true });

  const toggleMenu = (label) => setOpenMenus(prev => ({ ...prev, [label]: !prev[label] }));

  const linkStyle = (isActive) => ({
    display: 'flex', alignItems: 'center', gap: '0.75rem',
    padding: '0.6rem 1rem', borderRadius: '0.5rem', textDecoration: 'none',
    color: isActive ? 'white' : '#94a3b8', fontWeight: isActive ? 600 : 400,
    background: isActive ? BLUE : 'transparent', fontSize: '0.875rem',
    transition: 'all 0.15s', whiteSpace: 'nowrap', overflow: 'hidden'
  });

  return (
    <div style={{
      width: collapsed ? '64px' : '240px', minHeight: '100vh',
      background: DARK, display: 'flex', flexDirection: 'column',
      transition: 'width 0.25s', flexShrink: 0, position: 'relative', zIndex: 10
    }}>
      {/* Header */}
      <div style={{ padding: '1rem', display: 'flex', alignItems: 'center', gap: '0.75rem', borderBottom: '1px solid #1e293b' }}>
        <div style={{
          width: '36px', height: '36px', borderRadius: '0.5rem', flexShrink: 0,
          background: 'linear-gradient(135deg, #1e40af, #7c3aed)',
          display: 'flex', alignItems: 'center', justifyContent: 'center'
        }}>
          <Building2 color="white" size={20} />
        </div>
        {!collapsed && <span style={{ color: 'white', fontWeight: 700, fontSize: '1rem' }}>ERP System</span>}
        <button onClick={() => setCollapsed(!collapsed)}
          style={{ marginLeft: 'auto', background: 'none', border: 'none', color: '#64748b', cursor: 'pointer', padding: '0.25rem' }}>
          {collapsed ? <Menu size={18} /> : <X size={18} />}
        </button>
      </div>

      {/* Navigation */}
      <nav style={{ flex: 1, padding: '0.75rem', overflowY: 'auto', overflowX: 'hidden' }}>
        {navItems.map((item) => {
          if (item.adminOnly && !isAdmin) return null;

          if (item.children) {
            const isOpen = openMenus[item.label];
            const Icon = item.icon;
            return (
              <div key={item.label} style={{ marginBottom: '0.25rem' }}>
                <button onClick={() => toggleMenu(item.label)}
                  style={{
                    width: '100%', display: 'flex', alignItems: 'center', gap: '0.75rem',
                    padding: '0.6rem 1rem', borderRadius: '0.5rem', background: 'none',
                    border: 'none', color: '#94a3b8', cursor: 'pointer', fontSize: '0.875rem',
                    whiteSpace: 'nowrap', overflow: 'hidden'
                  }}>
                  <Icon size={18} style={{ flexShrink: 0 }} />
                  {!collapsed && <>
                    <span style={{ flex: 1, textAlign: 'left' }}>{item.label}</span>
                    <ChevronRight size={14} style={{ transform: isOpen ? 'rotate(90deg)' : 'none', transition: 'transform 0.2s' }} />
                  </>}
                </button>
                {!collapsed && isOpen && (
                  <div style={{ paddingLeft: '1rem' }}>
                    {item.children.map(child => {
                      const CIcon = child.icon;
                      return (
                        <NavLink key={child.path} to={child.path}
                          style={({ isActive }) => linkStyle(isActive)}
                          onMouseEnter={e => { if (!e.currentTarget.style.background.includes('40af')) e.currentTarget.style.background = '#1e293b'; }}
                          onMouseLeave={e => { if (!e.currentTarget.style.background.includes('40af')) e.currentTarget.style.background = 'transparent'; }}>
                          <CIcon size={16} style={{ flexShrink: 0 }} />
                          {child.label}
                        </NavLink>
                      );
                    })}
                  </div>
                )}
              </div>
            );
          }

          const Icon = item.icon;
          return (
            <NavLink key={item.path} to={item.path}
              style={({ isActive }) => ({ ...linkStyle(isActive), marginBottom: '0.25rem' })}
              onMouseEnter={e => { if (!e.currentTarget.style.background.includes('40af')) e.currentTarget.style.background = '#1e293b'; }}
              onMouseLeave={e => { if (!e.currentTarget.style.background.includes('40af')) e.currentTarget.style.background = 'transparent'; }}>
              <Icon size={18} style={{ flexShrink: 0 }} />
              {!collapsed && item.label}
            </NavLink>
          );
        })}
      </nav>

      {/* User Profile */}
      <div style={{ padding: '0.75rem', borderTop: '1px solid #1e293b' }}>
        {!collapsed && user && (
          <div style={{ padding: '0.75rem', marginBottom: '0.5rem', background: '#1e293b', borderRadius: '0.5rem' }}>
            <p style={{ color: 'white', fontWeight: 600, margin: 0, fontSize: '0.875rem' }}>
              {user.first_name} {user.last_name}
            </p>
            <p style={{ color: '#64748b', margin: '0.125rem 0 0', fontSize: '0.75rem', textTransform: 'capitalize' }}>
              {user.role?.replace('_', ' ')}
            </p>
          </div>
        )}
        <button onClick={logout}
          style={{
            width: '100%', display: 'flex', alignItems: 'center', gap: '0.75rem',
            padding: '0.6rem 1rem', background: 'none', border: 'none',
            color: '#ef4444', cursor: 'pointer', borderRadius: '0.5rem',
            fontSize: '0.875rem', whiteSpace: 'nowrap', overflow: 'hidden'
          }}>
          <LogOut size={18} style={{ flexShrink: 0 }} />
          {!collapsed && 'Logout'}
        </button>
      </div>
    </div>
  );
}
