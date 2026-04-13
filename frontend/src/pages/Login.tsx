import React, { useState } from 'react';
import { useNavigate, Link } from 'react-router-dom';
import { Layout } from '../components/Layout';
import { Card } from '../components/Card';
import { InputField } from '../components/InputField';
import { Button } from '../components/Button';
import { authApi } from '../api/client';

export const Login: React.FC = () => {
  const [userType, setUserType] = useState<'CUSTOMER' | 'ADMIN' | 'DELIVERY_AGENT'>('CUSTOMER');
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [error, setError] = useState('');
  const [loading, setLoading] = useState(false);
  const [showCredentials, setShowCredentials] = useState(true);
  const navigate = useNavigate();

  const copyToClipboard = (text: string) => {
    navigator.clipboard.writeText(text);
  };

  const handleLogin = async (e: React.FormEvent) => {
    e.preventDefault();
    setError('');
    setLoading(true);
    
    try {
      const response = await authApi.login({ email, password });
      if (response.data.access_token) {
        localStorage.setItem('token', response.data.access_token);
        const actualRole = response.data.role || 'CUSTOMER';
        localStorage.setItem('userRole', actualRole);
        if (response.data.user_id) {
            localStorage.setItem('userId', response.data.user_id.toString());
        }
        // Route based on actual role from backend
        if (actualRole === 'ADMIN') {
          navigate('/admin');
        } else if (actualRole === 'DELIVERY_AGENT') {
          navigate('/dashboard');
        } else {
          navigate('/dashboard');
        }
      }
    } catch (err: any) {
      setError(err.response?.data?.detail || 'Login failed. Please check your credentials.');
    } finally {
      setLoading(false);
    }
  };

  return (
    <Layout>
      {/* Admin Credentials Banner */}
      {showCredentials && (
        <div style={{
          backgroundColor: '#FFF3CD',
          border: '3px solid #FF6B35',
          padding: '1.5rem',
          margin: '1rem auto',
          maxWidth: '600px',
          marginBottom: '2rem'
        }}>
          <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '1rem' }}>
            <h3 style={{ margin: 0, color: '#FF6B35', fontSize: '1.2rem' }}>🔐 ADMIN TEST CREDENTIALS</h3>
            <button
              onClick={() => setShowCredentials(false)}
              style={{
                background: 'none',
                border: 'none',
                fontSize: '1.5rem',
                cursor: 'pointer',
                color: '#FF6B35'
              }}
            >
              ✕
            </button>
          </div>
          <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '1rem' }}>
            <div>
              <p style={{ margin: '0 0 0.5rem 0', fontWeight: 'bold', color: '#333' }}>Email:</p>
              <div style={{ display: 'flex', gap: '0.5rem' }}>
                <code style={{ flex: 1, padding: '0.5rem', backgroundColor: '#fff', border: '1px solid #FF6B35', borderRadius: '4px', fontFamily: 'monospace' }}>
                  admin@courier.com
                </code>
                <button
                  onClick={() => copyToClipboard('admin@courier.com')}
                  style={{
                    padding: '0.5rem 1rem',
                    backgroundColor: '#FF6B35',
                    color: 'white',
                    border: 'none',
                    borderRadius: '4px',
                    cursor: 'pointer',
                    fontWeight: 'bold',
                    fontSize: '0.85rem'
                  }}
                >
                  COPY
                </button>
              </div>
            </div>
            <div>
              <p style={{ margin: '0 0 0.5rem 0', fontWeight: 'bold', color: '#333' }}>Password:</p>
              <div style={{ display: 'flex', gap: '0.5rem' }}>
                <code style={{ flex: 1, padding: '0.5rem', backgroundColor: '#fff', border: '1px solid #FF6B35', borderRadius: '4px', fontFamily: 'monospace' }}>
                  Admin@12345
                </code>
                <button
                  onClick={() => copyToClipboard('Admin@12345')}
                  style={{
                    padding: '0.5rem 1rem',
                    backgroundColor: '#FF6B35',
                    color: 'white',
                    border: 'none',
                    borderRadius: '4px',
                    cursor: 'pointer',
                    fontWeight: 'bold',
                    fontSize: '0.85rem'
                  }}
                >
                  COPY
                </button>
              </div>
            </div>
          </div>
          <p style={{ margin: '1rem 0 0 0', fontSize: '0.85rem', color: '#666', fontStyle: 'italic' }}>
            Tip: Click ADMIN below to select admin role, then paste credentials
          </p>
        </div>
      )}

      {/* Hide button if banner is closed */}
      {!showCredentials && (
        <div style={{ textAlign: 'center', marginBottom: '1rem' }}>
          <button
            onClick={() => setShowCredentials(true)}
            style={{
              padding: '0.5rem 1rem',
              backgroundColor: 'transparent',
              border: '2px dashed #FF6B35',
              color: '#FF6B35',
              cursor: 'pointer',
              fontWeight: 'bold',
              fontSize: '0.85rem',
              borderRadius: '4px'
            }}
          >
            Show Admin Credentials
          </button>
        </div>
      )}

      <div style={{ display: 'flex', justifyContent: 'center', alignItems: 'center', minHeight: '60vh' }}>
        <Card style={{ maxWidth: '400px', width: '100%', borderTop: '10px solid var(--primary-color)' }}>
          <h2 style={{ fontSize: '2rem', marginBottom: '1.5rem', textAlign: 'center' }}>SYSTEM ACCESS</h2>
          
          {/* User Type Selector */}
          <div style={{ marginBottom: '1.5rem', display: 'flex', gap: '0.5rem', flexWrap: 'wrap' }}>
            {(['CUSTOMER', 'ADMIN', 'DELIVERY_AGENT'] as const).map(type => (
              <button
                key={type}
                onClick={() => setUserType(type)}
                style={{
                  flex: 1,
                  minWidth: '100px',
                  padding: '0.6rem',
                  border: '3px solid ' + (userType === type ? 'var(--primary-color)' : '#ccc'),
                  backgroundColor: userType === type ? 'var(--primary-color)' : 'white',
                  color: userType === type ? 'white' : 'black',
                  fontWeight: 'bold',
                  cursor: 'pointer',
                  textTransform: 'uppercase',
                  fontSize: '0.75rem'
                }}
              >
                {type === 'DELIVERY_AGENT' ? 'COURIER' : type}
              </button>
            ))}
          </div>

          {error && (
            <div className="brutal-border" style={{ padding: '1rem', backgroundColor: 'var(--danger-color)', color: 'white', marginBottom: '1.5rem', fontWeight: 'bold' }}>
              ERROR: {error}
            </div>
          )}

          <form onSubmit={handleLogin}>
            <InputField 
              label="Email Address" 
              type="email" 
              value={email} 
              onChange={(e) => setEmail(e.target.value)} 
              required 
              placeholder="operator@system.com"
            />
            <InputField 
              label="Password" 
              type="password" 
              value={password} 
              onChange={(e) => setPassword(e.target.value)} 
              required 
              placeholder="Enter secure key"
            />
            
            <Button 
              type="submit" 
              variant="accent" 
              style={{ width: '100%', marginTop: '1rem' }}
              disabled={loading}
            >
              {loading ? 'AUTHENTICATING...' : 'LOGIN'}
            </Button>
          </form>

          <div style={{ marginTop: '2rem', textAlign: 'center', fontWeight: 'bold' }}>
            <p>NEW OPERATOR?</p>
            <Link to="/register" style={{ color: 'var(--primary-color)', textDecoration: 'underline' }}>
              INITIALIZE REGISTRATION
            </Link>
          </div>
        </Card>
      </div>
    </Layout>
  );
};
