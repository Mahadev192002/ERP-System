// src/components/ui/Card.jsx
export function Card({ children, style = {} }) {
  return (
    <div style={{
      background: 'white', borderRadius: '1rem', padding: '1.5rem',
      border: '1px solid #e2e8f0', boxShadow: '0 1px 3px rgba(0,0,0,0.05)',
      ...style
    }}>
      {children}
    </div>
  );
}

// src/components/ui/StatCard.jsx
export function StatCard({ title, value, icon: Icon, color = '#1e40af', change, changeLabel }) {
  const colors = {
    blue: { bg: '#eff6ff', icon: '#1e40af' },
    green: { bg: '#f0fdf4', icon: '#16a34a' },
    orange: { bg: '#fff7ed', icon: '#ea580c' },
    red: { bg: '#fef2f2', icon: '#dc2626' },
    purple: { bg: '#f5f3ff', icon: '#7c3aed' },
  };
  const c = colors[color] || colors.blue;

  return (
    <div style={{
      background: 'white', borderRadius: '1rem', padding: '1.5rem',
      border: '1px solid #e2e8f0', boxShadow: '0 1px 3px rgba(0,0,0,0.05)'
    }}>
      <div style={{ display: 'flex', alignItems: 'flex-start', justifyContent: 'space-between' }}>
        <div>
          <p style={{ color: '#6b7280', fontSize: '0.875rem', margin: '0 0 0.5rem', fontWeight: 500 }}>{title}</p>
          <p style={{ color: '#111827', fontSize: '1.75rem', fontWeight: 700, margin: 0, lineHeight: 1 }}>{value}</p>
          {change !== undefined && (
            <p style={{ margin: '0.375rem 0 0', fontSize: '0.75rem', color: change >= 0 ? '#16a34a' : '#dc2626', fontWeight: 500 }}>
              {change >= 0 ? '↑' : '↓'} {Math.abs(change)}% {changeLabel}
            </p>
          )}
        </div>
        <div style={{
          width: '48px', height: '48px', borderRadius: '0.75rem',
          background: c.bg, display: 'flex', alignItems: 'center', justifyContent: 'center'
        }}>
          <Icon size={24} color={c.icon} />
        </div>
      </div>
    </div>
  );
}

// src/components/ui/Button.jsx
export function Button({ children, onClick, variant = 'primary', size = 'md', disabled = false, type = 'button', icon: Icon, style: extraStyle = {} }) {
  const variants = {
    primary: { background: '#1e40af', color: 'white', border: 'none' },
    secondary: { background: '#f1f5f9', color: '#374151', border: '1px solid #e2e8f0' },
    danger: { background: '#fef2f2', color: '#dc2626', border: '1px solid #fecaca' },
    success: { background: '#f0fdf4', color: '#16a34a', border: '1px solid #bbf7d0' },
    ghost: { background: 'transparent', color: '#6b7280', border: '1px solid #e2e8f0' },
  };
  const sizes = {
    sm: { padding: '0.4rem 0.75rem', fontSize: '0.8rem' },
    md: { padding: '0.6rem 1.25rem', fontSize: '0.875rem' },
    lg: { padding: '0.75rem 1.5rem', fontSize: '1rem' },
  };

  return (
    <button type={type} onClick={onClick} disabled={disabled}
      style={{
        ...variants[variant], ...sizes[size],
        borderRadius: '0.5rem', fontWeight: 600, cursor: disabled ? 'not-allowed' : 'pointer',
        opacity: disabled ? 0.6 : 1, display: 'inline-flex', alignItems: 'center', gap: '0.5rem',
        transition: 'opacity 0.15s', ...extraStyle
      }}>
      {Icon && <Icon size={size === 'sm' ? 14 : 16} />}
      {children}
    </button>
  );
}

// src/components/ui/Badge.jsx
export function Badge({ label, color = 'blue' }) {
  const colors = {
    blue: { bg: '#eff6ff', color: '#1d4ed8' },
    green: { bg: '#f0fdf4', color: '#15803d' },
    red: { bg: '#fef2f2', color: '#b91c1c' },
    orange: { bg: '#fff7ed', color: '#c2410c' },
    gray: { bg: '#f1f5f9', color: '#475569' },
    purple: { bg: '#f5f3ff', color: '#6d28d9' },
    yellow: { bg: '#fefce8', color: '#a16207' },
  };
  const c = colors[color] || colors.gray;
  return (
    <span style={{
      ...c, padding: '0.25rem 0.6rem', borderRadius: '999px',
      fontSize: '0.75rem', fontWeight: 600, textTransform: 'capitalize'
    }}>
      {label}
    </span>
  );
}

// src/components/ui/Table.jsx
export function Table({ headers, rows, emptyMessage = 'No data found' }) {
  return (
    <div style={{ overflowX: 'auto' }}>
      <table style={{ width: '100%', borderCollapse: 'collapse', fontSize: '0.875rem' }}>
        <thead>
          <tr style={{ background: '#f8fafc', borderBottom: '2px solid #e2e8f0' }}>
            {headers.map((h, i) => (
              <th key={i} style={{ padding: '0.75rem 1rem', textAlign: 'left', fontWeight: 600, color: '#374151', whiteSpace: 'nowrap' }}>
                {h}
              </th>
            ))}
          </tr>
        </thead>
        <tbody>
          {rows.length === 0 ? (
            <tr><td colSpan={headers.length} style={{ padding: '2rem', textAlign: 'center', color: '#9ca3af' }}>{emptyMessage}</td></tr>
          ) : rows.map((row, i) => (
            <tr key={i} style={{ borderBottom: '1px solid #f1f5f9' }}
              onMouseEnter={e => e.currentTarget.style.background = '#f8fafc'}
              onMouseLeave={e => e.currentTarget.style.background = 'transparent'}>
              {row.map((cell, j) => (
                <td key={j} style={{ padding: '0.875rem 1rem', color: '#374151' }}>{cell}</td>
              ))}
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}

// src/components/ui/LoadingSpinner.jsx
export function LoadingSpinner() {
  return (
    <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'center', padding: '3rem' }}>
      <div style={{
        width: '40px', height: '40px', border: '3px solid #e2e8f0',
        borderTopColor: '#1e40af', borderRadius: '50%',
        animation: 'spin 0.8s linear infinite'
      }} />
      <style>{`@keyframes spin { to { transform: rotate(360deg); } }`}</style>
    </div>
  );
}

// src/components/ui/Modal.jsx
export function Modal({ isOpen, onClose, title, children, width = '500px' }) {
  if (!isOpen) return null;
  return (
    <div style={{
      position: 'fixed', inset: 0, background: 'rgba(0,0,0,0.5)',
      display: 'flex', alignItems: 'center', justifyContent: 'center',
      zIndex: 1000, padding: '1rem'
    }} onClick={e => e.target === e.currentTarget && onClose()}>
      <div style={{
        background: 'white', borderRadius: '1rem', width, maxWidth: '95vw',
        maxHeight: '90vh', overflow: 'auto', boxShadow: '0 25px 50px rgba(0,0,0,0.25)'
      }}>
        <div style={{ padding: '1.5rem', borderBottom: '1px solid #e2e8f0', display: 'flex', alignItems: 'center', justifyContent: 'space-between' }}>
          <h3 style={{ margin: 0, fontSize: '1.125rem', fontWeight: 700, color: '#111827' }}>{title}</h3>
          <button onClick={onClose} style={{ background: 'none', border: 'none', fontSize: '1.25rem', cursor: 'pointer', color: '#6b7280' }}>✕</button>
        </div>
        <div style={{ padding: '1.5rem' }}>{children}</div>
      </div>
    </div>
  );
}

// Input component
export function Input({ label, type = 'text', value, onChange, placeholder, required, error }) {
  return (
    <div style={{ marginBottom: '1rem' }}>
      {label && <label style={{ display: 'block', fontWeight: 600, color: '#374151', marginBottom: '0.375rem', fontSize: '0.875rem' }}>{label}{required && <span style={{ color: '#ef4444' }}> *</span>}</label>}
      <input
        type={type} value={value} onChange={onChange} placeholder={placeholder} required={required}
        style={{
          width: '100%', padding: '0.625rem 0.875rem', border: `1.5px solid ${error ? '#ef4444' : '#e5e7eb'}`,
          borderRadius: '0.5rem', fontSize: '0.9rem', outline: 'none', boxSizing: 'border-box'
        }}
        onFocus={e => e.target.style.borderColor = '#1e40af'}
        onBlur={e => e.target.style.borderColor = error ? '#ef4444' : '#e5e7eb'}
      />
      {error && <p style={{ color: '#ef4444', fontSize: '0.75rem', margin: '0.25rem 0 0' }}>{error}</p>}
    </div>
  );
}

export function Select({ label, value, onChange, options, required }) {
  return (
    <div style={{ marginBottom: '1rem' }}>
      {label && <label style={{ display: 'block', fontWeight: 600, color: '#374151', marginBottom: '0.375rem', fontSize: '0.875rem' }}>{label}{required && <span style={{ color: '#ef4444' }}> *</span>}</label>}
      <select value={value} onChange={onChange} required={required}
        style={{ width: '100%', padding: '0.625rem 0.875rem', border: '1.5px solid #e5e7eb', borderRadius: '0.5rem', fontSize: '0.9rem', outline: 'none', boxSizing: 'border-box', background: 'white' }}>
        {options.map(opt => <option key={opt.value} value={opt.value}>{opt.label}</option>)}
      </select>
    </div>
  );
}

// Page header
export function PageHeader({ title, subtitle, action }) {
  return (
    <div style={{ display: 'flex', alignItems: 'flex-start', justifyContent: 'space-between', marginBottom: '1.5rem' }}>
      <div>
        <h1 style={{ margin: 0, fontSize: '1.5rem', fontWeight: 700, color: '#111827' }}>{title}</h1>
        {subtitle && <p style={{ margin: '0.25rem 0 0', color: '#6b7280', fontSize: '0.9rem' }}>{subtitle}</p>}
      </div>
      {action && <div>{action}</div>}
    </div>
  );
}
