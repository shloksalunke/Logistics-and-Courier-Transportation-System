import React, { useState } from 'react';
import { useNavigate, Link } from 'react-router-dom';
import { Layout } from '../components/Layout';
import { Card } from '../components/Card';
import { InputField, SelectField } from '../components/InputField';
import { Button } from '../components/Button';
import { authApi } from '../api/client';

export const Register: React.FC = () => {
  const [formData, setFormData] = useState({
    name: '',
    email: '',
    phone: '',
    password: '',
    role: 'CUSTOMER',
    address: '',
    city: '',
    agent_role: 'GENERAL'
  });
  const [error, setError] = useState('');
  const [loading, setLoading] = useState(false);
  const navigate = useNavigate();

  const handleChange = (e: React.ChangeEvent<HTMLInputElement | HTMLSelectElement>) => {
    setFormData({ ...formData, [e.target.name]: e.target.value });
  };

  const handleRegister = async (e: React.FormEvent) => {
    e.preventDefault();
    setError('');
    setLoading(true);

    try {
      if (formData.role === 'DELIVERY_AGENT') {
        const payload = { 
          name: formData.name,
          email: formData.email,
          phone: formData.phone,
          password: formData.password,
          agent_role: formData.agent_role
        };
        await authApi.registerCourier(payload);
      } else {
        await authApi.registerCustomer(formData);
      }
      navigate('/login');
    } catch (err: any) {
      if (Array.isArray(err.response?.data?.detail)) {
        const messages = err.response.data.detail.map((d: any) => `${d.loc?.[1] || 'Field'}: ${d.msg}`).join(' | ');
        setError(messages);
      } else if (typeof err.response?.data?.detail === 'object') {
        setError(JSON.stringify(err.response.data.detail));
      } else {
        setError(err.response?.data?.detail || 'Registration failed.');
      }
    } finally {
      setLoading(false);
    }
  };

  return (
    <Layout>
      <div style={{ display: 'flex', justifyContent: 'center', alignItems: 'center', padding: '2rem 0' }}>
        <Card style={{ maxWidth: '600px', width: '100%', borderTop: '10px solid var(--secondary-color)' }}>
          <h2 style={{ fontSize: '2rem', marginBottom: '1.5rem', textAlign: 'center' }}>NEW OPERATOR REGISTRATION</h2>

          {error && (
            <div className="brutal-border" style={{ padding: '1rem', backgroundColor: 'var(--danger-color)', color: 'white', marginBottom: '1.5rem', fontWeight: 'bold' }}>
              ERROR: {error}
            </div>
          )}

          <form onSubmit={handleRegister} style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '0 1rem' }}>
            <div style={{ gridColumn: '1 / -1' }}>
              <SelectField
                label="Role Registration"
                name="role"
                value={formData.role}
                onChange={handleChange}
                options={[
                  { label: 'CUSTOMER', value: 'CUSTOMER' },
                  { label: 'DELIVERY AGENT (COURIER)', value: 'DELIVERY_AGENT' }
                ]}
              />
            </div>

            {formData.role === 'DELIVERY_AGENT' && (
              <div style={{ gridColumn: '1 / -1' }}>
                <SelectField
                  label="Agent Type"
                  name="agent_role"
                  value={formData.agent_role}
                  onChange={handleChange}
                  options={[
                    { label: 'GENERAL', value: 'GENERAL' },
                    { label: 'BIKE AGENT', value: 'BIKE_AGENT' },
                    { label: 'TRUCK AGENT', value: 'TRUCK_AGENT' }
                  ]}
                />
              </div>
            )}

            <InputField label="Full Name" name="name" value={formData.name} onChange={handleChange} required />
            <InputField label="Email Address" type="email" name="email" value={formData.email} onChange={handleChange} required />
            <InputField label="Phone Number" name="phone" value={formData.phone} onChange={handleChange} required />
            <InputField label="Password" type="password" name="password" value={formData.password} onChange={handleChange} required />
            <InputField label="City" name="city" value={formData.city} onChange={handleChange} required={formData.role === 'CUSTOMER'} />
            <InputField label="Full Address" name="address" value={formData.address} onChange={handleChange} required={formData.role === 'CUSTOMER'} />

            <div style={{ gridColumn: '1 / -1', marginTop: '1rem' }}>
              <Button type="submit" variant="secondary" style={{ width: '100%' }} disabled={loading}>
                {loading ? 'PROCESSING...' : 'INITIALIZE REGISTRATION'}
              </Button>
            </div>
          </form>

          <div style={{ marginTop: '2rem', textAlign: 'center', fontWeight: 'bold' }}>
            <p>SYSTEM ALREADY ACCESSED?</p>
            <Link to="/login" style={{ color: 'var(--secondary-color)', textDecoration: 'underline' }}>
              RETURN TO LOGIN
            </Link>
          </div>
        </Card>
      </div>
    </Layout>
  );
};
