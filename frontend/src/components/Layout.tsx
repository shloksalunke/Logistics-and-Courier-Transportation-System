import React from 'react';
import { Link, useNavigate, useLocation } from 'react-router-dom';
import { Package, LogOut, Home, Key, CreditCard, Settings, Truck, Users } from 'lucide-react';

export const Layout: React.FC<{ children: React.ReactNode }> = ({ children }) => {
  const navigate = useNavigate();
  const location = useLocation();
  const token = localStorage.getItem('token');
  const userRole = localStorage.getItem('userRole');

  const handleLogout = () => {
    localStorage.removeItem('token');
    localStorage.removeItem('userRole');
    localStorage.removeItem('userId');
    navigate('/login');
  };

  const navItemStyle = (isActive: boolean) => ({
    display: 'flex',
    alignItems: 'center',
    gap: '0.5rem',
    fontWeight: 'bold',
    textTransform: 'uppercase' as const,
    padding: '0.5rem 1rem',
    border: `3px solid ${isActive ? 'var(--primary-color)' : 'transparent'}`,
    backgroundColor: isActive ? 'var(--accent-color)' : 'var(--bg-color)',
    transition: 'all 0.2s',
    position: 'relative'
  });

  const isActive = (path: string) => location.pathname === path;

  return (
    <div style={{ display: 'flex', flexDirection: 'column', minHeight: '100vh' }}>
      <header className="brutal-border brutal-shadow" style={{ 
        backgroundColor: 'var(--accent-color)', 
        padding: '1rem 2rem',
        display: 'flex',
        justifyContent: 'space-between',
        alignItems: 'center',
        margin: '1rem',
        marginBottom: '2rem'
      }}>
        <Link to="/" style={{ display: 'flex', alignItems: 'center', gap: '1rem', color: 'black' }}>
          <Package size={32} strokeWidth={3} />
          <h1 style={{ margin: 0, fontSize: '1.5rem' }}>COURIER LOGISTICS</h1>
        </Link>
        <nav style={{ display: 'flex', gap: '0.5rem', flexWrap: 'wrap', justifyContent: 'center', alignItems: 'center' }}>
          {token ? (
            <>
              <Link to="/dashboard" style={navItemStyle(isActive('/dashboard'))} className="brutal-shadow-interactive">
                <Home size={20} /> Dashboard
              </Link>
              
              {userRole !== 'ADMIN' && (
                <>
                  <Link to="/shipments" style={navItemStyle(isActive('/shipments'))} className="brutal-shadow-interactive">
                    <Truck size={20} /> Shipments
                  </Link>
                  <Link to="/payments" style={navItemStyle(isActive('/payments'))} className="brutal-shadow-interactive">
                    <CreditCard size={20} /> Payments
                  </Link>
                </>
              )}
              
              {userRole === 'ADMIN' && (
                <>
                  <Link to="/admin" style={navItemStyle(isActive('/admin'))} className="brutal-shadow-interactive">
                    <Settings size={20} /> Admin Panel
                  </Link>
                  <Link to="/agents" style={navItemStyle(isActive('/agents'))} className="brutal-shadow-interactive">
                    <Users size={20} /> Agents
                  </Link>
                </>
              )}

              {userRole === 'DELIVERY_AGENT' && (
                <Link to="/shipments" style={navItemStyle(isActive('/shipments'))} className="brutal-shadow-interactive">
                  <Truck size={20} /> My Deliveries
                </Link>
              )}
              
              <button 
                onClick={handleLogout} 
                style={{ 
                  display: 'flex',
                  alignItems: 'center',
                  gap: '0.5rem',
                  fontWeight: 'bold',
                  textTransform: 'uppercase',
                  padding: '0.5rem 1rem',
                  border: '3px solid var(--primary-color)',
                  backgroundColor: 'var(--primary-color)',
                  color: 'white',
                  cursor: 'pointer',
                  transition: 'all 0.2s'
                }}
                className="brutal-shadow-interactive"
              >
                <LogOut size={20} /> Logout
              </button>

              {token && (
                <div style={{ 
                  fontSize: '0.75rem', 
                  fontWeight: 'bold', 
                  padding: '0.3rem 0.8rem', 
                  backgroundColor: '#f0f0f0', 
                  border: '2px solid black',
                  borderRadius: '4px',
                  marginLeft: '0.5rem'
                }}>
                  {userRole === 'ADMIN' ? '🔐 ADMIN' : userRole === 'DELIVERY_AGENT' ? '🚚 COURIER' : '👤 CUSTOMER'}
                </div>
              )}
            </>
          ) : (
            <Link to="/login" style={navItemStyle(isActive('/login'))} className="brutal-shadow-interactive">
              <Key size={20} /> Login
            </Link>
          )}
        </nav>
      </header>

      <main style={{ flex: 1, padding: '0 1rem 2rem 1rem', maxWidth: '1400px', margin: '0 auto', width: '100%' }}>
        {children}
      </main>

      <footer className="brutal-border" style={{
        backgroundColor: 'var(--primary-color)',
        color: 'white',
        padding: '2rem',
        textAlign: 'center',
        marginTop: 'auto'
      }}>
        <p style={{ fontWeight: 800, margin: '0 0 0.5rem 0' }}>&copy; {new Date().getFullYear()} ADBMS PROJECT LOGISTICS. ALL RIGHTS RESERVED.</p>
        <p style={{ fontSize: '0.9rem', margin: 0 }}>Courier Management System v1.0 | Database-Driven Operations</p>
      </footer>
    </div>
  );
};
