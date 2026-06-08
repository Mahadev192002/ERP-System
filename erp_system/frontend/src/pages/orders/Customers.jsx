// src/pages/orders/Customers.jsx
import React, { useEffect, useState } from 'react';
import { ordersAPI } from '../../services/api';
import { Card, Table, Badge, Button, Modal, Input, Select, LoadingSpinner, PageHeader } from '../../components/ui/index.jsx';
import toast from 'react-hot-toast';
import { Plus, Search } from 'lucide-react';

export default function Customers() {
  const [customers, setCustomers] = useState([]);
  const [total, setTotal] = useState(0);
  const [page, setPage] = useState(1);
  const [search, setSearch] = useState('');
  const [loading, setLoading] = useState(true);
  const [showModal, setShowModal] = useState(false);
  const [form, setForm] = useState({ customer_type: 'individual', first_name: '', last_name: '', company_name: '', email: '', phone: '', billing_city: '', billing_country: 'India' });

  const loadData = async () => {
    setLoading(true);
    try {
      const res = await ordersAPI.getCustomers({ page, page_size: 20, search: search || undefined });
      setCustomers(res.data.items || []);
      setTotal(res.data.total || 0);
    } catch { toast.error('Failed to load customers'); }
    finally { setLoading(false); }
  };

  useEffect(() => { loadData(); }, [page, search]);

  const handleCreate = async (e) => {
    e.preventDefault();
    try {
      await ordersAPI.createCustomer(form);
      toast.success('Customer created!');
      setShowModal(false);
      setForm({ customer_type: 'individual', first_name: '', last_name: '', company_name: '', email: '', phone: '', billing_city: '', billing_country: 'India' });
      loadData();
    } catch (err) { toast.error(err.response?.data?.detail || 'Failed to create'); }
  };

  const rows = customers.map(c => [
    <div>
      <p style={{ margin: 0, fontWeight: 600, fontSize: '0.875rem' }}>
        {c.customer_type === 'business' ? c.company_name : `${c.first_name || ''} ${c.last_name || ''}`.trim()}
      </p>
      <p style={{ margin: 0, fontSize: '0.75rem', color: '#9ca3af' }}>{c.customer_code}</p>
    </div>,
    <Badge label={c.customer_type} color={c.customer_type === 'business' ? 'blue' : 'purple'} />,
    c.email || '—',
    c.phone || '—',
    c.billing_city || '—',
    `₹${parseFloat(c.outstanding_balance || 0).toLocaleString()}`,
    <Button variant="ghost" size="sm">View Orders</Button>
  ]);

  return (
    <div>
      <PageHeader
        title="Customers"
        subtitle={`${total} customers`}
        action={<Button icon={Plus} onClick={() => setShowModal(true)}>Add Customer</Button>}
      />
      <Card>
        <div style={{ display: 'flex', gap: '0.75rem', marginBottom: '1.25rem' }}>
          <div style={{ flex: 1, position: 'relative' }}>
            <Search style={{ position: 'absolute', left: '10px', top: '50%', transform: 'translateY(-50%)', color: '#9ca3af' }} size={16} />
            <input value={search} onChange={e => setSearch(e.target.value)} placeholder="Search customers..."
              style={{ width: '100%', padding: '0.6rem 0.75rem 0.6rem 2.25rem', border: '1.5px solid #e5e7eb', borderRadius: '0.5rem', fontSize: '0.875rem', outline: 'none', boxSizing: 'border-box' }} />
          </div>
        </div>
        {loading ? <LoadingSpinner /> : (
          <Table headers={['Customer', 'Type', 'Email', 'Phone', 'City', 'Outstanding', 'Actions']} rows={rows} emptyMessage="No customers found." />
        )}
      </Card>

      <Modal isOpen={showModal} onClose={() => setShowModal(false)} title="Add Customer" width="600px">
        <form onSubmit={handleCreate}>
          <Select label="Customer Type" value={form.customer_type} onChange={e => setForm({ ...form, customer_type: e.target.value })}
            options={[{ value: 'individual', label: 'Individual' }, { value: 'business', label: 'Business' }]} />
          {form.customer_type === 'individual' ? (
            <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '0 1rem' }}>
              <Input label="First Name" value={form.first_name} onChange={e => setForm({ ...form, first_name: e.target.value })} required />
              <Input label="Last Name" value={form.last_name} onChange={e => setForm({ ...form, last_name: e.target.value })} />
            </div>
          ) : (
            <Input label="Company Name" value={form.company_name} onChange={e => setForm({ ...form, company_name: e.target.value })} required />
          )}
          <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '0 1rem' }}>
            <Input label="Email" type="email" value={form.email} onChange={e => setForm({ ...form, email: e.target.value })} />
            <Input label="Phone" value={form.phone} onChange={e => setForm({ ...form, phone: e.target.value })} />
            <Input label="City" value={form.billing_city} onChange={e => setForm({ ...form, billing_city: e.target.value })} />
          </div>
          <div style={{ display: 'flex', justifyContent: 'flex-end', gap: '0.75rem', marginTop: '0.5rem' }}>
            <Button variant="ghost" onClick={() => setShowModal(false)}>Cancel</Button>
            <Button type="submit">Create Customer</Button>
          </div>
        </form>
      </Modal>
    </div>
  );
}
