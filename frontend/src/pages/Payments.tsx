import React, { useState, useEffect } from 'react';
import { Layout } from '../components/Layout';
import { Card } from '../components/Card';
import { Button } from '../components/Button';
import { InputField, SelectField } from '../components/InputField';
import { paymentsApi, shipmentsApi } from '../api/client';
import { AlertCircle, DollarSign } from 'lucide-react';

export const Payments: React.FC = () => {
  const [shipments, setShipments] = useState<any[]>([]);
  const [formData, setFormData] = useState({
    shipment_id: '',
    amount: '',
    mode: 'CARD',
    payer_type: 'CUSTOMER'
  });
  
  const [status, setStatus] = useState<{ type: 'success' | 'error', message: string } | null>(null);
  const [loading, setLoading] = useState(false);
  const [loadingShipments, setLoadingShipments] = useState(true);
  const userRole = localStorage.getItem('userRole');

  useEffect(() => {
    fetchShipments();
  }, []);

  const fetchShipments = async () => {
    try {
      const response = await shipmentsApi.search('');
      setShipments(response.data.filter((s: any) => s.status !== 'CANCELLED'));
    } catch (err) {
      console.error('Failed to load shipments', err);
    } finally {
      setLoadingShipments(false);
    }
  };

  const selectedShipment = shipments.find(s => s.shipment_id === parseInt(formData.shipment_id));
  const suggestedAmount = selectedShipment ? (selectedShipment.weight * 5).toFixed(2) : '';

  const handleProcess = async (e: React.FormEvent) => {
    e.preventDefault();
    setLoading(true);
    setStatus(null);
    
    try {
      const parsedAmount = parseFloat(formData.amount);
      const parsedShipmentId = parseInt(formData.shipment_id);

      if (isNaN(parsedAmount) || isNaN(parsedShipmentId)) {
        setStatus({ type: 'error', message: 'INVALID NUMERICAL INPUT. PLEASE CHECK FIELDS.' });
        setLoading(false);
        return;
      }

      const payerId = userRole === 'ADMIN' ? 0 : (localStorage.getItem('userId') ? parseInt(localStorage.getItem('userId') as string) : 1);

      await paymentsApi.process({ 
        mode: formData.mode, 
        shipment_id: parsedShipmentId, 
        amount: parsedAmount,
        payer_id: payerId,
        payer_type: formData.payer_type
      });
      setStatus({ type: 'success', message: 'TRANSACTION AUTHORIZED AND PROCESSED.' });
      setFormData({ shipment_id: '', amount: '', mode: 'CARD', payer_type: userRole === 'ADMIN' ? 'ADMIN' : 'CUSTOMER' });
    } catch (err: any) {
      setStatus({ type: 'error', message: err.response?.data?.detail || 'TRANSACTION FAILED. CHECK SYSTEM SETTINGS.' });
    } finally {
      setLoading(false);
    }
  };

  return (
    <Layout>
      <h2 style={{ fontSize: '2.5rem', borderBottom: '5px solid black', paddingBottom: '1rem', marginBottom: '2rem', display: 'flex', alignItems: 'center', gap: '1rem' }}>
        <DollarSign size={40} /> PAYMENT PROCESSING TERMINAL
      </h2>

      <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '2rem', minHeight: '70vh' }}>
        {/* Shipments List */}
        <Card style={{ borderLeft: '10px solid var(--primary-color)' }}>
          <h3 style={{ fontSize: '1.5rem', marginBottom: '1rem', borderBottom: '3px solid black', paddingBottom: '0.5rem' }}>
            ACTIVE SHIPMENTS
          </h3>
          
          {loadingShipments ? (
            <p>LOADING SHIPMENTS...</p>
          ) : shipments.length === 0 ? (
            <p>NO SHIPMENTS AVAILABLE FOR PAYMENT.</p>
          ) : (
            <div style={{ display: 'flex', flexDirection: 'column', gap: '0.8rem', maxHeight: '600px', overflowY: 'auto' }}>
              {shipments.map((shipment: any) => (
                <button
                  key={shipment.shipment_id}
                  onClick={() => {
                    setFormData({ ...formData, shipment_id: shipment.shipment_id.toString() });
                  }}
                  style={{
                    padding: '1rem',
                    border: formData.shipment_id === shipment.shipment_id.toString() ? '4px solid var(--primary-color)' : '2px solid #ccc',
                    backgroundColor: formData.shipment_id === shipment.shipment_id.toString() ? 'var(--primary-color)' : 'white',
                    color: formData.shipment_id === shipment.shipment_id.toString() ? 'white' : 'black',
                    cursor: 'pointer',
                    textAlign: 'left',
                    fontWeight: 'bold',
                    fontSize: '0.95rem',
                    transition: 'all 0.2s'
                  }}
                >
                  <div>#{shipment.shipment_id} → {shipment.receiver_name}</div>
                  <div style={{ fontSize: '0.85rem', marginTop: '0.3rem', opacity: 0.8 }}>
                    {shipment.destination_city} | {shipment.weight}kg | {shipment.status}
                  </div>
                </button>
              ))}
            </div>
          )}
        </Card>

        {/* Payment Form */}
        <Card style={{ borderRight: '10px solid var(--accent-color)', display: 'flex', flexDirection: 'column' }}>
          <h3 style={{ fontSize: '1.5rem', marginBottom: '1rem', borderBottom: '3px solid black', paddingBottom: '0.5rem', display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
            <AlertCircle size={24} /> PAYMENT DETAILS
          </h3>

          {status && (
            <div className="brutal-border brutal-shadow" style={{ 
              padding: '1rem', 
              backgroundColor: status.type === 'success' ? '#043e33' : '#b00020',
              color: 'white', 
              marginBottom: '1.5rem', 
              fontWeight: 800,
              textAlign: 'center'
            }}>
              {status.message}
            </div>
          )}

          <form onSubmit={handleProcess} style={{ display: 'flex', flexDirection: 'column', gap: '1rem', flex: 1 }}>
            <div style={{ backgroundColor: '#f5f5f5', padding: '1rem', border: '2px solid #ccc', borderRadius: '4px' }}>
              <p style={{ margin: '0 0 0.5rem 0', fontWeight: 'bold', fontSize: '0.9rem', color: '#666' }}>SELECTED SHIPMENT</p>
              {selectedShipment ? (
                <>
                  <p style={{ margin: '0', fontSize: '1.1rem', fontWeight: 'bold' }}>#{selectedShipment.shipment_id}</p>
                  <p style={{ margin: '0.3rem 0 0 0', fontSize: '0.95rem' }}>TO: {selectedShipment.receiver_name}</p>
                  <p style={{ margin: '0', fontSize: '0.95rem' }}>SUGGESTED AMOUNT: ${suggestedAmount}</p>
                </>
              ) : (
                <p style={{ margin: 0, color: '#999' }}>SELECT A SHIPMENT FROM THE LIST</p>
              )}
            </div>

            {userRole === 'ADMIN' && (
              <SelectField 
                label="Payer Type"
                options={[
                  { label: 'ADMIN', value: 'ADMIN' },
                  { label: 'CUSTOMER', value: 'CUSTOMER' }
                ]}
                value={formData.payer_type}
                onChange={(e) => setFormData({...formData, payer_type: e.target.value})}
              />
            )}

            <InputField 
              label="Transaction Amount ($)" 
              type="number" 
              step="0.01" 
              value={formData.amount} 
              onChange={(e) => setFormData({...formData, amount: e.target.value})} 
              placeholder={suggestedAmount}
              required 
            />

            <SelectField 
              label="Payment Mode" 
              options={[
                { label: 'CARD', value: 'CARD' },
                { label: 'CASH', value: 'CASH' },
                { label: 'CHEQUE', value: 'CHEQUE' },
                { label: 'ONLINE TRANSFER', value: 'ONLINE_TRANSFER' },
                { label: 'WALLET', value: 'WALLET' }
              ]}
              value={formData.mode}
              onChange={(e) => setFormData({...formData, mode: e.target.value})}
            />

            <Button 
              type="submit" 
              variant="primary" 
              style={{ marginTop: 'auto', padding: '1rem', fontSize: '1.1rem' }}
              disabled={loading || !selectedShipment}
            >
              {loading ? 'PROCESSING...' : 'AUTHORIZE TRANSACTION'}
            </Button>
          </form>
        </Card>
      </div>
    </Layout>
  );
};
