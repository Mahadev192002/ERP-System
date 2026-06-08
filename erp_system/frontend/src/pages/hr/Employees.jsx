// src/pages/hr/Employees.jsx
import React, { useEffect, useState } from 'react';
import { hrAPI } from '../../services/api';
import { Card, Table, Badge, Button, Modal, Input, Select, LoadingSpinner, PageHeader } from '../../components/ui/index.jsx';
import toast from 'react-hot-toast';
import { Plus, Search, Users } from 'lucide-react';

export default function Employees() {
  const [employees, setEmployees] = useState([]);
  const [total, setTotal] = useState(0);
  const [departments, setDepartments] = useState([]);
  const [page, setPage] = useState(1);
  const [search, setSearch] = useState('');
  const [loading, setLoading] = useState(true);
  const [showModal, setShowModal] = useState(false);
  const [showDeptModal, setShowDeptModal] = useState(false);
  const [deptForm, setDeptForm] = useState({ name: '', code: '', description: '' });

  const loadData = async () => {
    setLoading(true);
    try {
      const [eRes, dRes] = await Promise.all([
        hrAPI.getEmployees({ page, page_size: 20, search: search || undefined }),
        hrAPI.getDepartments()
      ]);
      setEmployees(eRes.data.items || []);
      setTotal(eRes.data.total || 0);
      setDepartments(dRes.data || []);
    } catch { toast.error('Failed to load'); }
    finally { setLoading(false); }
  };

  useEffect(() => { loadData(); }, [page, search]);

  const handleCreateDept = async (e) => {
    e.preventDefault();
    try {
      await hrAPI.createDepartment(deptForm);
      toast.success('Department created!');
      setShowDeptModal(false);
      setDeptForm({ name: '', code: '', description: '' });
      loadData();
    } catch (err) { toast.error(err.response?.data?.detail || 'Failed'); }
  };

  const rows = employees.map(emp => [
    <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
      <div style={{
        width: '36px', height: '36px', borderRadius: '50%',
        background: 'linear-gradient(135deg,#1e40af,#7c3aed)',
        display: 'flex', alignItems: 'center', justifyContent: 'center',
        color: 'white', fontWeight: 700, fontSize: '0.8rem', flexShrink: 0
      }}>
        {emp.employee_id?.slice(0, 2).toUpperCase()}
      </div>
      <div>
        <p style={{ margin: 0, fontWeight: 600, fontSize: '0.875rem' }}>{emp.employee_id}</p>
        <p style={{ margin: 0, fontSize: '0.75rem', color: '#9ca3af' }}>{emp.job_title}</p>
      </div>
    </div>,
    emp.job_title,
    emp.employment_type?.replace('_', ' '),
    emp.hire_date,
    emp.basic_salary ? `₹${parseFloat(emp.basic_salary).toLocaleString()}` : '—',
    <Badge label={emp.is_active ? 'Active' : 'Inactive'} color={emp.is_active ? 'green' : 'gray'} />,
    <Button variant="ghost" size="sm">View</Button>
  ]);

  return (
    <div>
      <PageHeader
        title="Employees"
        subtitle={`${total} total employees`}
        action={
          <div style={{ display: 'flex', gap: '0.75rem' }}>
            <Button variant="ghost" icon={Plus} onClick={() => setShowDeptModal(true)}>Add Department</Button>
            <Button icon={Plus} onClick={() => setShowModal(true)}>Add Employee</Button>
          </div>
        }
      />

      {/* Departments strip */}
      <div style={{ display: 'flex', gap: '0.75rem', marginBottom: '1.25rem', flexWrap: 'wrap' }}>
        {departments.map(d => (
          <div key={d.id} style={{ padding: '0.5rem 1rem', background: 'white', borderRadius: '0.5rem', border: '1px solid #e2e8f0', fontSize: '0.8rem' }}>
            <span style={{ fontWeight: 600, color: '#1e40af' }}>{d.code}</span>
            <span style={{ color: '#6b7280', marginLeft: '0.375rem' }}>{d.name}</span>
          </div>
        ))}
        {departments.length === 0 && (
          <p style={{ color: '#9ca3af', fontSize: '0.875rem' }}>No departments yet. Add one first.</p>
        )}
      </div>

      <Card>
        <div style={{ display: 'flex', gap: '0.75rem', marginBottom: '1.25rem' }}>
          <div style={{ flex: 1, position: 'relative' }}>
            <Search style={{ position: 'absolute', left: '10px', top: '50%', transform: 'translateY(-50%)', color: '#9ca3af' }} size={16} />
            <input value={search} onChange={e => setSearch(e.target.value)} placeholder="Search by ID, name or title..."
              style={{ width: '100%', padding: '0.6rem 0.75rem 0.6rem 2.25rem', border: '1.5px solid #e5e7eb', borderRadius: '0.5rem', fontSize: '0.875rem', outline: 'none', boxSizing: 'border-box' }} />
          </div>
        </div>
        {loading ? <LoadingSpinner /> : (
          <Table
            headers={['Employee', 'Title', 'Type', 'Hire Date', 'Salary', 'Status', 'Actions']}
            rows={rows}
            emptyMessage="No employees found."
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

      {/* Add Department Modal */}
      <Modal isOpen={showDeptModal} onClose={() => setShowDeptModal(false)} title="Add Department">
        <form onSubmit={handleCreateDept}>
          <Input label="Department Name" value={deptForm.name} onChange={e => setDeptForm({ ...deptForm, name: e.target.value })} placeholder="e.g. Engineering" required />
          <Input label="Code" value={deptForm.code} onChange={e => setDeptForm({ ...deptForm, code: e.target.value })} placeholder="e.g. ENG" required />
          <Input label="Description" value={deptForm.description} onChange={e => setDeptForm({ ...deptForm, description: e.target.value })} placeholder="Optional description" />
          <div style={{ display: 'flex', justifyContent: 'flex-end', gap: '0.75rem' }}>
            <Button variant="ghost" onClick={() => setShowDeptModal(false)}>Cancel</Button>
            <Button type="submit">Create Department</Button>
          </div>
        </form>
      </Modal>

      {/* Add Employee Modal - simplified */}
      <Modal isOpen={showModal} onClose={() => setShowModal(false)} title="Add Employee" width="600px">
        <div style={{ padding: '1rem', background: '#f0fdf4', borderRadius: '0.5rem', textAlign: 'center' }}>
          <Users size={32} color="#16a34a" style={{ marginBottom: '0.5rem' }} />
          <p style={{ margin: 0, color: '#166534', fontWeight: 600 }}>Employee creation requires a linked User account.</p>
          <p style={{ margin: '0.5rem 0 0', color: '#16a34a', fontSize: '0.875rem' }}>
            First create a User in User Management, then come back here to create their Employee profile.
          </p>
        </div>
        <div style={{ display: 'flex', justifyContent: 'flex-end', marginTop: '1rem' }}>
          <Button variant="ghost" onClick={() => setShowModal(false)}>Close</Button>
        </div>
      </Modal>
    </div>
  );
}
