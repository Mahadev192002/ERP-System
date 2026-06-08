// src/pages/finance/Invoices.jsx
import React, { useEffect, useState } from 'react';
import { financeAPI } from '../../services/api';
import { Card, Table, Badge, Button, LoadingSpinner, PageHeader } from '../../components/ui/index.jsx';
import toast from 'react-hot-toast';
import { FileText } from 'lucide-react';

const statusColors = { draft: 'gray', sent: 'blue', paid: 'green', overdue: 'red', cancelled: 'gray' };

export default function Invoices() {
  const [invoices, setInvoices] = useState([]);
  const [total, setTotal] = useState(0);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    financeAPI.getInvoices({ page: 1, page_size: 20 })
      .then(res => { setInvoices(res.data.items || []); setTotal(res.data.total || 0); })
      .catch(() => toast.error('Failed to load invoices'))
      .finally(() => setLoading(false));
  }, []);

  const rows = invoices.map(inv => [
    <span style={{ fontWeight: 700, color: '#1e40af' }}>{inv.invoice_number}</span>,
    inv.invoice_date,
    inv.due_date,
    <span style={{ fontWeight: 600 }}>₹{parseFloat(inv.total_amount || 0).toLocaleString()}</span>,
    <span style={{ color: '#16a34a', fontWeight: 600 }}>₹{parseFloat(inv.paid_amount || 0).toLocaleString()}</span>,
    <Badge label={inv.status} color={statusColors[inv.status] || 'gray'} />,
    <Button variant="ghost" size="sm" icon={FileText}>View PDF</Button>
  ]);

  return (
    <div>
      <PageHeader title="Invoices" subtitle={`${total} invoices`} />
      <Card>
        {loading ? <LoadingSpinner /> : (
          <Table headers={['Invoice #', 'Date', 'Due', 'Total', 'Paid', 'Status', 'Actions']} rows={rows} emptyMessage="No invoices found." />
        )}
      </Card>
    </div>
  );
}
