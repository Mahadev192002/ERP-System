// src/pages/finance/Expenses.jsx
import React, { useEffect, useState } from 'react';
import { financeAPI } from '../../services/api';
import { Card, Table, Badge, Button, Modal, Input, Select, LoadingSpinner, PageHeader } from '../../components/ui/index.jsx';
import toast from 'react-hot-toast';
import { Plus, Search, CheckCircle, XCircle } from 'lucide-react';

const statusColors = { pending: 'orange', approved: 'green', rejected: 'red', paid: 'blue' };

export default function Expenses() {
  const [expenses, setExpenses] = useState([]);
  const [total, setTotal] = useState(0);
  const [page, setPage] = useState(1);
  const [loading, setLoading] = useState(true);
  const [showModal, setShowModal] = useState(false);
  const [form, setForm] = useState({ title: '', category: '', amount: '', expense_date: new Date().toISOString().split('T')[0], description: '' });

  const categories = ['Travel', 'Meals & Entertainment', 'Office Supplies', 'Equipment', 'Software', 'Marketing', 'Training', 'Other'];

  const loadData = async () => {
    setLoading(true);
    try {
      const res = await financeAPI.getExpenses({ page, page_size: 20 });
      setExpenses(res.data.items || []);
      setTotal(res.data.total || 0);
    } catch { toast.error('Failed to load expenses'); }
    finally { setLoading(false); }
  };

  useEffect(() => { loadData(); }, [page]);

  const handleCreate = async (e) => {
    e.preventDefault();
    try {
      await financeAPI.createExpense({ ...form, amount: parseFloat(form.amount) });
      toast.success('Expense submitted!');
      setShowModal(false);
      setForm({ title: '', category: '', amount: '', expense_date: new Date().toISOString().split('T')[0], description: '' });
      loadData();
    } catch (err) { toast.error(err.response?.data?.detail || 'Failed'); }
  };

  const handleApprove = async (id, approve) => {
    try {
      await financeAPI.approveExpense(id, approve);
      toast.success(approve ? 'Expense approved!' : 'Expense rejected');
      loadData();
    } catch (err) { toast.error('Failed to process'); }
  };

  const rows = expenses.map(e => [
    <div>
      <p style={{ margin: 0, fontWeight: 600, fontSize: '0.875rem' }}>{e.title}</p>
      <p style={{ margin: 0, fontSize: '0.75rem', color: '#9ca3af' }}>{e.category}</p>
    </div>,
    <span style={{ fontWeight: 600 }}>₹{parseFloat(e.amount || 0).toLocaleString()}</span>,
    e.expense_date,
    <Badge label={e.status} color={statusColors[e.status] || 'gray'} />,
    e.status === 'pending' ? (
      <div style={{ display: 'flex', gap: '0.5rem' }}>
        <Button variant="success" size="sm" icon={CheckCircle} onClick={() => handleApprove(e.id, true)}>Approve</Button>
        <Button variant="danger" size="sm" icon={XCircle} onClick={() => handleApprove(e.id, false)}>Reject</Button>
      </div>
    ) : '—'
  ]);

  return (
    <div>
      <PageHeader
        title="Expenses"
        subtitle="Track and approve business expenses"
        action={<Button icon={Plus} onClick={() => setShowModal(true)}>Submit Expense</Button>}
      />

      {/* Summary */}
      <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(160px, 1fr))', gap: '1rem', marginBottom: '1.5rem' }}>
        {[
          { label: 'Total Expenses', value: total, color: '#111827' },
          { label: 'Pending Approval', value: expenses.filter(e => e.status === 'pending').length, color: '#ea580c' },
          { label: 'Approved', value: expenses.filter(e => e.status === 'approved').length, color: '#16a34a' },
          { label: 'Total Amount', value: `₹${expenses.reduce((s, e) => s + parseFloat(e.amount || 0), 0).toLocaleString()}`, color: '#1e40af' },
        ].map((s, i) => (
          <div key={i} style={{ background: 'white', borderRadius: '0.75rem', padding: '1rem', border: '1px solid #e2e8f0' }}>
            <p style={{ margin: 0, color: '#6b7280', fontSize: '0.8rem' }}>{s.label}</p>
            <p style={{ margin: '0.25rem 0 0', fontSize: '1.25rem', fontWeight: 700, color: s.color }}>{s.value}</p>
          </div>
        ))}
      </div>

      <Card>
        {loading ? <LoadingSpinner /> : (
          <Table headers={['Expense', 'Amount', 'Date', 'Status', 'Actions']} rows={rows} emptyMessage="No expenses found." />
        )}
      </Card>

      <Modal isOpen={showModal} onClose={() => setShowModal(false)} title="Submit Expense">
        <form onSubmit={handleCreate}>
          <Input label="Title" value={form.title} onChange={e => setForm({ ...form, title: e.target.value })} placeholder="e.g. Client lunch at Taj" required />
          <Select label="Category" value={form.category} onChange={e => setForm({ ...form, category: e.target.value })} required
            options={[{ value: '', label: 'Select category...' }, ...categories.map(c => ({ value: c, label: c }))]} />
          <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '0 1rem' }}>
            <Input label="Amount (₹)" type="number" value={form.amount} onChange={e => setForm({ ...form, amount: e.target.value })} required />
            <Input label="Date" type="date" value={form.expense_date} onChange={e => setForm({ ...form, expense_date: e.target.value })} required />
          </div>
          <Input label="Description" value={form.description} onChange={e => setForm({ ...form, description: e.target.value })} placeholder="Optional notes" />
          <div style={{ display: 'flex', justifyContent: 'flex-end', gap: '0.75rem' }}>
            <Button variant="ghost" onClick={() => setShowModal(false)}>Cancel</Button>
            <Button type="submit">Submit Expense</Button>
          </div>
        </form>
      </Modal>
    </div>
  );
}
