// src/pages/orders/Orders.jsx
import React, { useEffect, useState } from 'react';
import { ordersAPI } from '../../services/api';
import { Card, Table, Badge, Button, Modal, Input, LoadingSpinner, PageHeader } from '../../components/ui/index.jsx';
import toast from 'react-hot-toast';
import { Plus, Search, ShoppingCart } from 'lucide-react';

const statusColors = {
  pending: 'orange', confirmed: 'blue', processing: 'purple',
  shipped: 'blue', delivered: 'green', cancelled: 'red', returned: 'gray'
};
const payColors = { pending: 'orange', partial: 'yellow', paid: 'green', refunded: 'gray', failed: 'red' };

export default function Orders() {
  const [orders, setOrders] = useState([]);
  const [total, setTotal] = useState(0);
  const [page, setPage] = useState(1);
  const [search, setSearch] = useState('');
  const [loading, setLoading] = useState(true);
  const [stats, setStats] = useState({});
  const [showStatusModal, setShowStatusModal] = useState(false);
  const [selectedOrder, setSelectedOrder] = useState(null);
  const [newStatus, setNewStatus] = useState('');

  const loadData = async () => {
    setLoading(true);
    try {
      const [oRes, sRes] = await Promise.all([
        ordersAPI.getOrders({ page, page_size: 20, search: search || undefined }),
        ordersAPI.getOrderStats()
      ]);
      setOrders(oRes.data.items || []);
      setTotal(oRes.data.total || 0);
      setStats(sRes.data || {});
    } catch { toast.error('Failed to load orders'); }
    finally { setLoading(false); }
  };

  useEffect(() => { loadData(); }, [page, search]);

  const handleUpdateStatus = async () => {
    if (!selectedOrder || !newStatus) return;
    try {
      await ordersAPI.updateOrderStatus(selectedOrder.id, { status: newStatus });
      toast.success('Order status updated!');
      setShowStatusModal(false);
      loadData();
    } catch (err) { toast.error(err.response?.data?.detail || 'Failed to update'); }
  };

  const rows = orders.map(o => [
    <span style={{ fontWeight: 700, color: '#1e40af' }}>{o.order_number}</span>,
    o.order_date ? new Date(o.order_date).toLocaleDateString() : '—',
    <Badge label={o.status} color={statusColors[o.status] || 'gray'} />,
    <Badge label={o.payment_status} color={payColors[o.payment_status] || 'gray'} />,
    <span style={{ fontWeight: 600 }}>₹{parseFloat(o.total_amount || 0).toLocaleString()}</span>,
    o.order_items?.length || 0,
    <Button variant="ghost" size="sm" onClick={() => { setSelectedOrder(o); setNewStatus(o.status); setShowStatusModal(true); }}>
      Update Status
    </Button>
  ]);

  return (
    <div>
      <PageHeader title="Orders" subtitle={`${total} total orders`} />

      {/* Stats */}
      <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(160px, 1fr))', gap: '1rem', marginBottom: '1.5rem' }}>
        {[
          { label: "Today's Orders", value: stats.today_orders || 0, color: '#1e40af' },
          { label: 'Pending', value: stats.pending_orders || 0, color: '#ea580c' },
          { label: 'Total Revenue', value: `₹${((stats.total_revenue || 0) / 1000).toFixed(1)}K`, color: '#16a34a' },
        ].map((s, i) => (
          <div key={i} style={{ background: 'white', borderRadius: '0.75rem', padding: '1rem', border: '1px solid #e2e8f0' }}>
            <p style={{ margin: 0, color: '#6b7280', fontSize: '0.8rem' }}>{s.label}</p>
            <p style={{ margin: '0.25rem 0 0', fontSize: '1.5rem', fontWeight: 700, color: s.color }}>{s.value}</p>
          </div>
        ))}
      </div>

      <Card>
        <div style={{ display: 'flex', gap: '0.75rem', marginBottom: '1.25rem' }}>
          <div style={{ flex: 1, position: 'relative' }}>
            <Search style={{ position: 'absolute', left: '10px', top: '50%', transform: 'translateY(-50%)', color: '#9ca3af' }} size={16} />
            <input value={search} onChange={e => setSearch(e.target.value)} placeholder="Search by order number..."
              style={{ width: '100%', padding: '0.6rem 0.75rem 0.6rem 2.25rem', border: '1.5px solid #e5e7eb', borderRadius: '0.5rem', fontSize: '0.875rem', outline: 'none', boxSizing: 'border-box' }} />
          </div>
        </div>

        {loading ? <LoadingSpinner /> : (
          <Table
            headers={['Order #', 'Date', 'Status', 'Payment', 'Total', 'Items', 'Action']}
            rows={rows}
            emptyMessage="No orders found."
          />
        )}
        {total > 20 && (
          <div style={{ display: 'flex', justifyContent: 'center', gap: '0.5rem', marginTop: '1rem' }}>
            <Button variant="ghost" size="sm" disabled={page === 1} onClick={() => setPage(p => p - 1)}>← Prev</Button>
            <span style={{ padding: '0.4rem 0.75rem', fontSize: '0.875rem', color: '#6b7280' }}>Page {page}</span>
            <Button variant="ghost" size="sm" disabled={page * 20 >= total} onClick={() => setPage(p => p + 1)}>Next →</Button>
          </div>
        )}
      </Card>

      {/* Update Status Modal */}
      <Modal isOpen={showStatusModal} onClose={() => setShowStatusModal(false)} title={`Update Order ${selectedOrder?.order_number}`}>
        <div style={{ marginBottom: '1rem' }}>
          <label style={{ display: 'block', fontWeight: 600, marginBottom: '0.5rem', fontSize: '0.875rem', color: '#374151' }}>New Status</label>
          <select value={newStatus} onChange={e => setNewStatus(e.target.value)}
            style={{ width: '100%', padding: '0.625rem', border: '1.5px solid #e5e7eb', borderRadius: '0.5rem', fontSize: '0.9rem' }}>
            {['pending', 'confirmed', 'processing', 'shipped', 'delivered', 'cancelled'].map(s => (
              <option key={s} value={s}>{s.charAt(0).toUpperCase() + s.slice(1)}</option>
            ))}
          </select>
        </div>
        <div style={{ display: 'flex', justifyContent: 'flex-end', gap: '0.75rem' }}>
          <Button variant="ghost" onClick={() => setShowStatusModal(false)}>Cancel</Button>
          <Button onClick={handleUpdateStatus}>Update</Button>
        </div>
      </Modal>
    </div>
  );
}
