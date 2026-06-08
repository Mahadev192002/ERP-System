// src/pages/users/Users.jsx
import React, { useEffect, useState } from 'react';
import { usersAPI, authAPI } from '../../services/api';
import { Card, Table, Badge, Button, Modal, Input, Select, LoadingSpinner, PageHeader } from '../../components/ui/index.jsx';
import toast from 'react-hot-toast';
import { Plus, Search, UserCog } from 'lucide-react';

const roleColors = { super_admin: 'red', admin: 'purple', manager: 'blue', hr: 'green', accountant: 'yellow', employee: 'gray', viewer: 'gray' };
const statusColors = { active: 'green', inactive: 'gray', suspended: 'red', pending: 'orange' };

export default function Users() {
  const [users, setUsers] = useState([]);
  const [total, setTotal] = useState(0);
  const [page, setPage] = useState(1);
  const [search, setSearch] = useState('');
  const [loading, setLoading] = useState(true);
  const [showModal, setShowModal] = useState(false);
  const [form, setForm] = useState({ email: '', password: '', first_name: '', last_name: '', role: 'employee', phone: '' });

  const loadData = async () => {
    setLoading(true);
    try {
      const res = await usersAPI.getUsers({ page, page_size: 20, search: search || undefined });
      setUsers(res.data.items || []);
      setTotal(res.data.total || 0);
    } catch { toast.error('Failed to load users'); }
    finally { setLoading(false); }
  };

  useEffect(() => { loadData(); }, [page, search]);

  const handleCreate = async (e) => {
    e.preventDefault();
    try {
      await authAPI.register(form);
      toast.success('User created!');
      setShowModal(false);
      setForm({ email: '', password: '', first_name: '', last_name: '', role: 'employee', phone: '' });
      loadData();
    } catch (err) { toast.error(err.response?.data?.detail || 'Failed to create user'); }
  };

  const handleDelete = async (id, email) => {
    if (!window.confirm(`Deactivate user "${email}"?`)) return;
    try {
      await usersAPI.deleteUser(id);
      toast.success('User deactivated');
      loadData();
    } catch { toast.error('Failed'); }
  };

  const rows = users.map(u => [
    <div style={{ display: 'flex', alignItems: 'center', gap: '0.75rem' }}>
      <div style={{
        width: '36px', height: '36px', borderRadius: '50%',
        background: 'linear-gradient(135deg,#1e40af,#7c3aed)',
        display: 'flex', alignItems: 'center', justifyContent: 'center',
        color: 'white', fontWeight: 700, fontSize: '0.8rem', flexShrink: 0
      }}>
        {u.first_name?.[0]}{u.last_name?.[0]}
      </div>
      <div>
        <p style={{ margin: 0, fontWeight: 600, fontSize: '0.875rem' }}>{u.first_name} {u.last_name}</p>
        <p style={{ margin: 0, fontSize: '0.75rem', color: '#9ca3af' }}>{u.email}</p>
      </div>
    </div>,
    <Badge label={u.role?.replace('_', ' ')} color={roleColors[u.role] || 'gray'} />,
    <Badge label={u.status} color={statusColors[u.status] || 'gray'} />,
    u.last_login ? new Date(u.last_login).toLocaleDateString() : 'Never',
    u.is_verified ? <Badge label="Verified" color="green" /> : <Badge label="Unverified" color="orange" />,
    new Date(u.created_at).toLocaleDateString(),
    <Button variant="danger" size="sm" onClick={() => handleDelete(u.id, u.email)}>Deactivate</Button>
  ]);

  return (
    <div>
      <PageHeader
        title="User Management"
        subtitle={`${total} users — Admin access only`}
        action={<Button icon={Plus} onClick={() => setShowModal(true)}>Create User</Button>}
      />
      <Card>
        <div style={{ display: 'flex', gap: '0.75rem', marginBottom: '1.25rem' }}>
          <div style={{ flex: 1, position: 'relative' }}>
            <Search style={{ position: 'absolute', left: '10px', top: '50%', transform: 'translateY(-50%)', color: '#9ca3af' }} size={16} />
            <input value={search} onChange={e => setSearch(e.target.value)} placeholder="Search by name or email..."
              style={{ width: '100%', padding: '0.6rem 0.75rem 0.6rem 2.25rem', border: '1.5px solid #e5e7eb', borderRadius: '0.5rem', fontSize: '0.875rem', outline: 'none', boxSizing: 'border-box' }} />
          </div>
        </div>
        {loading ? <LoadingSpinner /> : (
          <Table headers={['User', 'Role', 'Status', 'Last Login', 'Verified', 'Created', 'Actions']} rows={rows} emptyMessage="No users found." />
        )}
        {total > 20 && (
          <div style={{ display: 'flex', justifyContent: 'center', gap: '0.5rem', marginTop: '1rem' }}>
            <Button variant="ghost" size="sm" disabled={page === 1} onClick={() => setPage(p => p - 1)}>← Prev</Button>
            <span style={{ padding: '0.4rem 0.75rem', fontSize: '0.875rem', color: '#6b7280' }}>Page {page}</span>
            <Button variant="ghost" size="sm" disabled={page * 20 >= total} onClick={() => setPage(p => p + 1)}>Next →</Button>
          </div>
        )}
      </Card>

      <Modal isOpen={showModal} onClose={() => setShowModal(false)} title="Create New User" width="560px">
        <form onSubmit={handleCreate}>
          <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '0 1rem' }}>
            <Input label="First Name" value={form.first_name} onChange={e => setForm({ ...form, first_name: e.target.value })} required />
            <Input label="Last Name" value={form.last_name} onChange={e => setForm({ ...form, last_name: e.target.value })} required />
            <Input label="Email" type="email" value={form.email} onChange={e => setForm({ ...form, email: e.target.value })} required style={{ gridColumn: '1/-1' }} />
            <Input label="Password" type="password" value={form.password} onChange={e => setForm({ ...form, password: e.target.value })} placeholder="Min 8 chars, 1 uppercase, 1 digit" required />
            <Input label="Phone" value={form.phone} onChange={e => setForm({ ...form, phone: e.target.value })} placeholder="+91-9876543210" />
          </div>
          <Select label="Role" value={form.role} onChange={e => setForm({ ...form, role: e.target.value })}
            options={['employee', 'hr', 'manager', 'accountant', 'admin'].map(r => ({ value: r, label: r.charAt(0).toUpperCase() + r.slice(1) }))} />
          <div style={{ padding: '0.75rem', background: '#fefce8', borderRadius: '0.5rem', marginBottom: '1rem', fontSize: '0.8rem', color: '#a16207' }}>
            💡 Password must have at least 8 characters, 1 uppercase letter, and 1 number.
          </div>
          <div style={{ display: 'flex', justifyContent: 'flex-end', gap: '0.75rem' }}>
            <Button variant="ghost" onClick={() => setShowModal(false)}>Cancel</Button>
            <Button type="submit" icon={UserCog}>Create User</Button>
          </div>
        </form>
      </Modal>
    </div>
  );
}
