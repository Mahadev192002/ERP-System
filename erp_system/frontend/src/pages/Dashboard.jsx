// src/pages/Dashboard.jsx - Main Dashboard with KPIs and Charts
import React, { useEffect, useState } from 'react';
import { dashboardAPI } from '../services/api';
import { StatCard, Card, LoadingSpinner } from '../components/ui/index.jsx';
import { useAuth } from '../store/AuthContext';
import {
  BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer, LineChart, Line
} from 'recharts';
import {
  Users, Package, ShoppingCart, DollarSign,
  AlertTriangle, Clock, TrendingUp, Activity
} from 'lucide-react';

export default function Dashboard() {
  const { user } = useAuth();
  const [kpis, setKpis] = useState(null);
  const [revenueData, setRevenueData] = useState([]);
  const [activity, setActivity] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    Promise.all([
      dashboardAPI.getKPIs(),
      dashboardAPI.getRevenueChart(new Date().getFullYear()),
      dashboardAPI.getRecentActivity()
    ]).then(([kRes, rRes, aRes]) => {
      setKpis(kRes.data);
      setRevenueData(rRes.data.data || []);
      setActivity(aRes.data || []);
    }).catch(console.error)
      .finally(() => setLoading(false));
  }, []);

  const formatCurrency = (v) => `₹${(v / 1000).toFixed(0)}K`;

  if (loading) return <LoadingSpinner />;

  return (
    <div>
      {/* Welcome */}
      <div style={{ marginBottom: '1.5rem' }}>
        <h1 style={{ margin: 0, fontSize: '1.5rem', fontWeight: 700, color: '#111827' }}>
          Good morning, {user?.first_name}! 👋
        </h1>
        <p style={{ margin: '0.25rem 0 0', color: '#6b7280' }}>
          Here's what's happening in your business today.
        </p>
      </div>

      {/* KPI Cards */}
      <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(220px, 1fr))', gap: '1rem', marginBottom: '1.5rem' }}>
        <StatCard title="Total Employees" value={kpis?.total_employees || 0} icon={Users} color="blue" />
        <StatCard title="Total Products" value={kpis?.total_products || 0} icon={Package} color="purple" />
        <StatCard title="Orders This Month" value={kpis?.monthly_orders || 0} icon={ShoppingCart} color="green" />
        <StatCard
          title="Monthly Revenue"
          value={`₹${((kpis?.monthly_revenue || 0) / 1000).toFixed(1)}K`}
          icon={DollarSign} color="green"
        />
        <StatCard title="Low Stock Alerts" value={kpis?.low_stock_products || 0} icon={AlertTriangle} color="orange" />
        <StatCard title="Pending Orders" value={kpis?.pending_orders || 0} icon={Clock} color="orange" />
        <StatCard title="Pending Expenses" value={kpis?.pending_expenses || 0} icon={TrendingUp} color="red" />
        <StatCard title="Total Users" value={kpis?.total_users || 0} icon={Activity} color="blue" />
      </div>

      <div style={{ display: 'grid', gridTemplateColumns: '2fr 1fr', gap: '1rem' }}>
        {/* Revenue Chart */}
        <Card>
          <h2 style={{ margin: '0 0 1.25rem', fontSize: '1.125rem', fontWeight: 700, color: '#111827' }}>
            📈 Monthly Revenue ({new Date().getFullYear()})
          </h2>
          <ResponsiveContainer width="100%" height={280}>
            <BarChart data={revenueData} margin={{ top: 5, right: 10, left: 0, bottom: 5 }}>
              <CartesianGrid strokeDasharray="3 3" stroke="#f1f5f9" />
              <XAxis dataKey="month" tick={{ fontSize: 12, fill: '#6b7280' }} />
              <YAxis tickFormatter={formatCurrency} tick={{ fontSize: 12, fill: '#6b7280' }} />
              <Tooltip formatter={(v) => [`₹${v.toLocaleString()}`, 'Revenue']} />
              <Bar dataKey="revenue" fill="#1e40af" radius={[4, 4, 0, 0]} />
            </BarChart>
          </ResponsiveContainer>
        </Card>

        {/* Recent Activity */}
        <Card>
          <h2 style={{ margin: '0 0 1.25rem', fontSize: '1.125rem', fontWeight: 700, color: '#111827' }}>
            🕐 Recent Activity
          </h2>
          <div style={{ display: 'flex', flexDirection: 'column', gap: '0.75rem', maxHeight: '280px', overflowY: 'auto' }}>
            {activity.length === 0 ? (
              <p style={{ color: '#9ca3af', textAlign: 'center', padding: '1rem' }}>No recent activity</p>
            ) : activity.slice(0, 10).map((log, i) => (
              <div key={i} style={{ display: 'flex', gap: '0.75rem', alignItems: 'flex-start' }}>
                <div style={{
                  width: '8px', height: '8px', borderRadius: '50%', background: '#1e40af',
                  marginTop: '5px', flexShrink: 0
                }} />
                <div>
                  <p style={{ margin: 0, fontSize: '0.8rem', color: '#374151', fontWeight: 500 }}>
                    {log.action} {log.resource_type}
                  </p>
                  {log.description && (
                    <p style={{ margin: '0.125rem 0 0', fontSize: '0.75rem', color: '#9ca3af' }}>
                      {log.description}
                    </p>
                  )}
                  <p style={{ margin: '0.125rem 0 0', fontSize: '0.7rem', color: '#d1d5db' }}>
                    {log.created_at ? new Date(log.created_at).toLocaleString() : ''}
                  </p>
                </div>
              </div>
            ))}
          </div>
        </Card>
      </div>

      {/* Orders Overview */}
      <Card style={{ marginTop: '1rem' }}>
        <h2 style={{ margin: '0 0 1.25rem', fontSize: '1.125rem', fontWeight: 700, color: '#111827' }}>
          📊 Orders Trend
        </h2>
        <ResponsiveContainer width="100%" height={200}>
          <LineChart data={revenueData} margin={{ top: 5, right: 10, left: 0, bottom: 5 }}>
            <CartesianGrid strokeDasharray="3 3" stroke="#f1f5f9" />
            <XAxis dataKey="month" tick={{ fontSize: 12, fill: '#6b7280' }} />
            <YAxis tick={{ fontSize: 12, fill: '#6b7280' }} />
            <Tooltip />
            <Line type="monotone" dataKey="orders" stroke="#7c3aed" strokeWidth={2} dot={{ r: 4 }} />
          </LineChart>
        </ResponsiveContainer>
      </Card>
    </div>
  );
}
