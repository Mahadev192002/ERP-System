// src/pages/inventory/Products.jsx - Full Inventory Management Page
import React, { useEffect, useState } from 'react';
import { inventoryAPI } from '../../services/api';
import { Card, Table, Badge, Button, Modal, Input, Select, LoadingSpinner, PageHeader } from '../../components/ui/index.jsx';
import toast from 'react-hot-toast';
import { Plus, Search, RefreshCw, AlertTriangle, Package } from 'lucide-react';

const statusColors = { active: 'green', inactive: 'gray', discontinued: 'red', out_of_stock: 'orange' };

export default function Products() {
  const [products, setProducts] = useState([]);
  const [total, setTotal] = useState(0);
  const [page, setPage] = useState(1);
  const [search, setSearch] = useState('');
  const [loading, setLoading] = useState(true);
  const [showModal, setShowModal] = useState(false);
  const [categories, setCategories] = useState([]);
  const [suppliers, setSuppliers] = useState([]);
  const [form, setForm] = useState({ name: '', sku: '', selling_price: '', cost_price: '', minimum_stock: 5, unit_of_measure: 'piece', tax_rate: 18 });

  const loadData = async () => {
    setLoading(true);
    try {
      const [pRes, cRes, sRes] = await Promise.all([
        inventoryAPI.getProducts({ page, page_size: 20, search: search || undefined }),
        inventoryAPI.getCategories(),
        inventoryAPI.getSuppliers()
      ]);
      setProducts(pRes.data.items || []);
      setTotal(pRes.data.total || 0);
      setCategories(cRes.data || []);
      setSuppliers(sRes.data || []);
    } catch (e) { toast.error('Failed to load products'); }
    finally { setLoading(false); }
  };

  useEffect(() => { loadData(); }, [page, search]);

  const handleCreate = async (e) => {
    e.preventDefault();
    try {
      await inventoryAPI.createProduct({ ...form, selling_price: parseFloat(form.selling_price), cost_price: parseFloat(form.cost_price || 0), minimum_stock: parseInt(form.minimum_stock) });
      toast.success('Product created!');
      setShowModal(false);
      setForm({ name: '', sku: '', selling_price: '', cost_price: '', minimum_stock: 5, unit_of_measure: 'piece', tax_rate: 18 });
      loadData();
    } catch (e) { toast.error(e.response?.data?.detail || 'Failed to create product'); }
  };

  const handleDelete = async (id, name) => {
    if (!window.confirm(`Delete "${name}"?`)) return;
    try {
      await inventoryAPI.deleteProduct(id);
      toast.success('Product deleted');
      loadData();
    } catch (e) { toast.error('Failed to delete'); }
  };

  const rows = products.map(p => [
    <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
      <div style={{ width: '36px', height: '36px', borderRadius: '0.5rem', background: '#eff6ff', display: 'flex', alignItems: 'center', justifyContent: 'center' }}>
        <Package size={18} color="#1e40af" />
      </div>
      <div>
        <p style={{ margin: 0, fontWeight: 600, fontSize: '0.875rem', color: '#111827' }}>{p.name}</p>
        <p style={{ margin: 0, fontSize: '0.75rem', color: '#9ca3af' }}>{p.sku}</p>
      </div>
    </div>,
    <Badge label={p.status} color={statusColors[p.status] || 'gray'} />,
    <span style={{ fontWeight: 600 }}>₹{parseFloat(p.selling_price || 0).toLocaleString()}</span>,
    <span style={{
      fontWeight: 700, color: p.current_stock <= p.minimum_stock ? '#ef4444' : '#111827',
      display: 'flex', alignItems: 'center', gap: '0.375rem'
    }}>
      {p.current_stock <= p.minimum_stock && <AlertTriangle size={14} />}
      {p.current_stock}
    </span>,
    p.minimum_stock,
    p.unit_of_measure,
    <div style={{ display: 'flex', gap: '0.5rem' }}>
      <Button variant="ghost" size="sm">Edit</Button>
      <Button variant="danger" size="sm" onClick={() => handleDelete(p.id, p.name)}>Delete</Button>
    </div>
  ]);

  return (
    <div>
      <PageHeader
        title="Products"
        subtitle={`${total} products in inventory`}
        action={<Button icon={Plus} onClick={() => setShowModal(true)}>Add Product</Button>}
      />

      {/* Stats Row */}
      <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(160px, 1fr))', gap: '1rem', marginBottom: '1.5rem' }}>
        {[
          { label: 'Total Products', value: total, color: '#1e40af' },
          { label: 'Low Stock', value: products.filter(p => p.current_stock <= p.minimum_stock).length, color: '#ea580c' },
          { label: 'Active', value: products.filter(p => p.status === 'active').length, color: '#16a34a' },
        ].map((s, i) => (
          <div key={i} style={{ background: 'white', borderRadius: '0.75rem', padding: '1rem', border: '1px solid #e2e8f0' }}>
            <p style={{ margin: 0, color: '#6b7280', fontSize: '0.8rem' }}>{s.label}</p>
            <p style={{ margin: '0.25rem 0 0', fontSize: '1.5rem', fontWeight: 700, color: s.color }}>{s.value}</p>
          </div>
        ))}
      </div>

      <Card>
        {/* Search */}
        <div style={{ display: 'flex', gap: '0.75rem', marginBottom: '1.25rem', alignItems: 'center' }}>
          <div style={{ flex: 1, position: 'relative' }}>
            <Search style={{ position: 'absolute', left: '10px', top: '50%', transform: 'translateY(-50%)', color: '#9ca3af' }} size={16} />
            <input value={search} onChange={e => setSearch(e.target.value)} placeholder="Search by name or SKU..."
              style={{ width: '100%', padding: '0.6rem 0.75rem 0.6rem 2.25rem', border: '1.5px solid #e5e7eb', borderRadius: '0.5rem', fontSize: '0.875rem', outline: 'none', boxSizing: 'border-box' }} />
          </div>
          <Button variant="ghost" icon={RefreshCw} onClick={loadData}>Refresh</Button>
        </div>

        {loading ? <LoadingSpinner /> : (
          <Table
            headers={['Product', 'Status', 'Price', 'Stock', 'Min Stock', 'Unit', 'Actions']}
            rows={rows}
            emptyMessage="No products found. Create your first product!"
          />
        )}

        {/* Pagination */}
        {total > 20 && (
          <div style={{ display: 'flex', justifyContent: 'center', gap: '0.5rem', marginTop: '1rem' }}>
            <Button variant="ghost" size="sm" disabled={page === 1} onClick={() => setPage(p => p - 1)}>← Prev</Button>
            <span style={{ padding: '0.4rem 0.75rem', fontSize: '0.875rem', color: '#6b7280' }}>Page {page}</span>
            <Button variant="ghost" size="sm" disabled={page * 20 >= total} onClick={() => setPage(p => p + 1)}>Next →</Button>
          </div>
        )}
      </Card>

      {/* Create Product Modal */}
      <Modal isOpen={showModal} onClose={() => setShowModal(false)} title="Add New Product" width="600px">
        <form onSubmit={handleCreate}>
          <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '0 1rem' }}>
            <Input label="Product Name" value={form.name} onChange={e => setForm({ ...form, name: e.target.value })} placeholder="e.g. Laptop Dell Inspiron" required />
            <Input label="SKU" value={form.sku} onChange={e => setForm({ ...form, sku: e.target.value })} placeholder="e.g. LAP-DELL-001" required />
            <Input label="Selling Price (₹)" type="number" value={form.selling_price} onChange={e => setForm({ ...form, selling_price: e.target.value })} placeholder="0.00" required />
            <Input label="Cost Price (₹)" type="number" value={form.cost_price} onChange={e => setForm({ ...form, cost_price: e.target.value })} placeholder="0.00" />
            <Input label="Minimum Stock" type="number" value={form.minimum_stock} onChange={e => setForm({ ...form, minimum_stock: e.target.value })} />
            <Input label="Tax Rate (%)" type="number" value={form.tax_rate} onChange={e => setForm({ ...form, tax_rate: e.target.value })} />
            <Select label="Unit of Measure" value={form.unit_of_measure} onChange={e => setForm({ ...form, unit_of_measure: e.target.value })}
              options={['piece', 'kg', 'liter', 'box', 'set', 'pair'].map(u => ({ value: u, label: u }))} />
          </div>
          <div style={{ display: 'flex', justifyContent: 'flex-end', gap: '0.75rem', marginTop: '0.5rem' }}>
            <Button variant="ghost" onClick={() => setShowModal(false)}>Cancel</Button>
            <Button type="submit" icon={Plus}>Create Product</Button>
          </div>
        </form>
      </Modal>
    </div>
  );
}
