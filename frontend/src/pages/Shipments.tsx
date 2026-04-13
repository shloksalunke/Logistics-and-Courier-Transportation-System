import React, { useState, useEffect } from 'react';
import { Layout } from '../components/Layout';
import { Card } from '../components/Card';
import { Button } from '../components/Button';
import { InputField } from '../components/InputField';
import { shipmentsApi } from '../api/client';
import { Search } from 'lucide-react';

export const Shipments: React.FC = () => {
  const [shipments, setShipments] = useState([]);
  const [searchQuery, setSearchQuery] = useState('');
  const [loading, setLoading] = useState(false);
  const [showCreateForm, setShowCreateForm] = useState(false);
  const [formData, setFormData] = useState({
    receiver_name: '', destination_city: '', weight: '', dimensions: '', fragile_flag: false
  });

  // Actually, we need customer ID. Let's mock or take from user info if available. 
  // Let's hardcode customer_id: 1 for simplicity of this demo, since API expects it.

  const fetchShipments = async (q = '') => {
    setLoading(true);
    try {
      const resp = await shipmentsApi.search(q);
      setShipments(resp.data);
    } catch (e) {
      console.error(e);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchShipments();
  }, []);

  const handleSearch = (e: React.FormEvent) => {
    e.preventDefault();
    fetchShipments(searchQuery);
  };

  const handleCreate = async (e: React.FormEvent) => {
    e.preventDefault();
    try {
      const parsedWeight = parseFloat(formData.weight);
      if (isNaN(parsedWeight)) {
        alert('Invalid weight specified.');
        return;
      }
      const customerId = localStorage.getItem('userId') ? parseInt(localStorage.getItem('userId') as string) : 1;
      await shipmentsApi.create({ ...formData, customer_id: customerId, weight: parsedWeight });
      setShowCreateForm(false);
      fetchShipments(); // Refresh list
    } catch (e) {
      console.error(e);
      alert('Failed to create shipment');
    }
  };

  return (
    <Layout>
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', borderBottom: '5px solid black', paddingBottom: '1rem', marginBottom: '2rem' }}>
        <h2 style={{ fontSize: '2.5rem', margin: 0 }}>SHIPMENT LOGISTICS</h2>
        <Button onClick={() => setShowCreateForm(!showCreateForm)} variant="secondary">
          {showCreateForm ? 'CANCEL SUBMISSION' : 'INITIATE SHIPMENT'}
        </Button>
      </div>

      {showCreateForm && (
        <Card style={{ marginBottom: '2rem', borderTop: '10px solid var(--secondary-color)' }}>
          <h3 style={{ fontSize: '1.5rem', marginBottom: '1.5rem' }}>NEW PACKAGE MANIFEST</h3>
          <form onSubmit={handleCreate} style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '0 1rem' }}>
            <InputField label="Receiver Name" value={formData.receiver_name} onChange={e => setFormData({ ...formData, receiver_name: e.target.value })} required />
            <InputField label="Destination City" value={formData.destination_city} onChange={e => setFormData({ ...formData, destination_city: e.target.value })} required />
            <InputField label="Weight (kg)" type="number" step="0.1" value={formData.weight} onChange={e => setFormData({ ...formData, weight: e.target.value })} required />
            <InputField label="Dimensions (LxWxH)" placeholder="10x10x10" value={formData.dimensions} onChange={e => setFormData({ ...formData, dimensions: e.target.value })} required />

            <div style={{ display: 'flex', alignItems: 'center', gap: '1rem', marginBottom: '1rem', fontWeight: 'bold' }}>
              <input type="checkbox" className="brutal-border" style={{ width: '24px', height: '24px' }} checked={formData.fragile_flag} onChange={e => setFormData({ ...formData, fragile_flag: e.target.checked })} />
              <label>FRAGILE CARGO</label>
            </div>

            <div style={{ gridColumn: '1 / -1', marginTop: '1rem' }}>
              <Button type="submit" variant="primary" style={{ width: '100%' }}>SUBMIT MANIFEST</Button>
            </div>
          </form>
        </Card>
      )}

      <form onSubmit={handleSearch} style={{ display: 'flex', gap: '1rem', marginBottom: '2rem' }}>
        <input
          className="brutal-border brutal-shadow"
          style={{ flex: 1, padding: '1rem', fontSize: '1.2rem', outline: 'none' }}
          placeholder="ENTER DESTINATION CITY TO OVERRIDE SEARCH..."
          value={searchQuery}
          onChange={(e) => setSearchQuery(e.target.value)}
        />
        <Button type="submit" variant="primary" style={{ display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
          <Search /> EXECUTE QUERY
        </Button>
      </form>

      {loading ? (
        <h3>SCANNING DATABASES...</h3>
      ) : (
        <div style={{ display: 'flex', flexDirection: 'column', gap: '1rem' }}>
          {shipments.map((shipment: any) => (
            <Card key={shipment.shipment_id} style={{ borderLeft: '8px solid var(--secondary-color)' }}>
              <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '1.5rem', alignItems: 'start' }}>
                <div>
                  <h4 style={{ fontSize: '1.4rem', margin: '0 0 0.5rem 0', fontWeight: 'bold' }}>
                    SHIPMENT #{shipment.shipment_id}
                  </h4>
                  <div style={{ display: 'grid', gap: '0.8rem', fontSize: '0.95rem', fontWeight: '600' }}>
                    <p style={{ margin: 0 }}><strong>RECIPIENT:</strong> {shipment.receiver_name}</p>
                    <p style={{ margin: 0 }}><strong>DESTINATION:</strong> {shipment.destination_city}</p>
                    <p style={{ margin: 0 }}><strong>WEIGHT:</strong> {shipment.weight} kg</p>
                    <p style={{ margin: 0 }}><strong>BOOKED:</strong> {new Date(shipment.booking_date).toLocaleDateString()}</p>
                    {shipment.delivery_date && (
                      <p style={{ margin: 0 }}><strong>DELIVERED:</strong> {new Date(shipment.delivery_date).toLocaleDateString()}</p>
                    )}
                    {shipment.dimensions && (
                      <p style={{ margin: 0 }}><strong>DIMENSIONS:</strong> {shipment.dimensions}</p>
                    )}
                    {shipment.fragile_flag && (
                      <p style={{ margin: 0, color: 'red', fontWeight: 'bold' }}>⚠️ FRAGILE CARGO - HANDLE WITH CARE</p>
                    )}
                  </div>
                </div>

                <div style={{ display: 'flex', flexDirection: 'column', gap: '1rem', justifyContent: 'center' }}>
                  <div style={{ 
                    padding: '1.2rem', 
                    border: '4px solid black', 
                    backgroundColor: shipment.status === 'DELIVERED' ? '#043e33' : shipment.status === 'IN_TRANSIT' ? '#b08e00' : '#666',
                    color: 'white',
                    textAlign: 'center',
                    fontWeight: 'bold',
                    fontSize: '1.2rem'
                  }}>
                    {shipment.status}
                  </div>

                  {localStorage.getItem('userRole') === 'DELIVERY_AGENT' && shipment.status !== 'DELIVERED' && (
                    <div>
                      <label style={{ fontWeight: 'bold', display: 'block', marginBottom: '0.5rem' }}>UPDATE STATUS:</label>
                      <select 
                        className="brutal-border"
                        style={{ padding: '0.8rem', fontWeight: 'bold', width: '100%', cursor: 'pointer' }}
                        defaultValue=""
                        onChange={async (e) => {
                          if (!e.target.value) return;
                          try {
                             await shipmentsApi.updateStatus(shipment.shipment_id, { 
                               new_status: e.target.value, 
                               location: 'Courier Route', 
                               remarks: 'Updated by Delivery Agent' 
                             });
                             fetchShipments(searchQuery); // Refresh
                             e.target.value = '';
                          } catch (err) {
                             alert('Failed to update status');
                             e.target.value = '';
                          }
                        }}
                      >
                        <option value="" disabled>SELECT NEW STATUS...</option>
                        {shipment.status === 'PENDING' && <option value="IN_TRANSIT">MARK: IN_TRANSIT</option>}
                        {(shipment.status === 'IN_TRANSIT' || shipment.status === 'PENDING') && <option value="DELIVERED">MARK: DELIVERED</option>}
                        <option value="CANCELLED">MARK: CANCELLED</option>
                      </select>
                    </div>
                  )}
                </div>
              </div>
            </Card>
          ))}
          {shipments.length === 0 && (
            <div style={{ padding: '3rem', textAlign: 'center', border: '3px dashed black', fontWeight: 'bold', backgroundColor: '#f5f5f5' }}>
              NO RECORDS FOUND FOR CURRENT PARAMETERS.
            </div>
          )}
        </div>
      )}
    </Layout>
  );
};
