import React, { useState, useEffect } from 'react';
import { Layout } from '../components/Layout';
import { adminApi, shipmentsApi } from '../api/client';
import { Settings, CheckCircle, TrendingUp } from 'lucide-react';

export const AdminPanel = () => {
  const [agents, setAgents] = useState([]);
  const [vehicles, setVehicles] = useState([]);
  const [routes, setRoutes] = useState([]);
  const [shipments, setShipments] = useState([]);
  const [revenueData, setRevenueData] = useState<any[]>([]);
  const [activeTab, setActiveTab] = useState('assignment'); // assignment, jobs, revenue
  
  const [assignmentData, setAssignmentData] = useState({
    shipment_id: '',
    agent_id: '',
    vehicle_id: '',
    route_id: ''
  });
  
  const [revenueFilters, setRevenueFilters] = useState({
    year: new Date().getFullYear(),
    month: new Date().getMonth() + 1
  });
  
  const [status, setStatus] = useState<{type: 'success'|'error', message: string} | null>(null);

  useEffect(() => {
    fetchDropdownData();
  }, []);

  const fetchDropdownData = async () => {
    try {
      const [agRes, vehRes, rtsRes, shipRes] = await Promise.all([
        adminApi.getAgents(),
        adminApi.getVehicles(),
        adminApi.getRoutes(),
        shipmentsApi.search('')
      ]);
      setAgents(agRes.data);
      setVehicles(vehRes.data);
      setRoutes(rtsRes.data);
      // Only show PENDING shipments for assignment
      setShipments(shipRes.data.filter((s: any) => s.status === 'PENDING'));
      console.log('Dropdown data fetched successfully');
    } catch (e: any) {
      console.error('Failed to fetch dropdown data:', e);
      setStatus({ type: 'error', message: 'Failed to load form data. Please refresh the page.' });
    }
  };

  const handleAssignSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    
    // Validate selections first
    if (!assignmentData.shipment_id || !assignmentData.agent_id || !assignmentData.vehicle_id || !assignmentData.route_id) {
      setStatus({ type: 'error', message: 'Please select all fields before dispatching' });
      return;
    }
    
    try {
      const payload = {
        shipment_id: parseInt(assignmentData.shipment_id),
        agent_id: parseInt(assignmentData.agent_id),
        vehicle_id: parseInt(assignmentData.vehicle_id),
        route_id: parseInt(assignmentData.route_id),
      };
      
      console.log('Sending assignment payload:', payload);
      const res = await adminApi.assignAgent(payload);
      console.log('Assignment response:', res.data);
      
      setStatus({ type: 'success', message: res.data.message || 'Agent assigned successfully!' });
      
      // Clear form
      setAssignmentData({
        shipment_id: '',
        agent_id: '',
        vehicle_id: '',
        route_id: ''
      });
      
      // Refresh shipments after a short delay
      setTimeout(() => {
        fetchDropdownData();
      }, 500);
    } catch (err: any) {
      console.error('Assignment error:', err);
      const errorMsg = err.response?.data?.detail || err.message || 'Assignment Failed';
      setStatus({ type: 'error', message: errorMsg });
    }
  };

  const handleBackgroundJob = async (jobName: string, action: () => Promise<any>) => {
    try {
      const res = await action();
      setStatus({ type: 'success', message: `${jobName}: ${res.data.message}` });
    } catch (err: any) {
      setStatus({ type: 'error', message: err.response?.data?.detail || `${jobName} Failed` });
    }
  };

  const fetchRevenueReport = async () => {
    try {
      const res = await adminApi.getRevenue(revenueFilters.year, revenueFilters.month);
      setRevenueData(res.data);
    } catch (err: any) {
      setStatus({ type: 'error', message: err.response?.data?.detail || 'Failed to fetch revenue report' });
    }
  };

  return (
    <Layout>
      <div style={{ padding: '2rem' }} className="brutal-border brutal-shadow">
        <h2 style={{ display: 'flex', alignItems: 'center', gap: '0.5rem', marginBottom: '2rem' }}>
          <Settings size={32} /> ADMIN CONTROL PANEL
        </h2>
        
        {status && (
          <div style={{
            padding: '1rem',
            marginBottom: '2rem',
            backgroundColor: status.type === 'error' ? 'var(--danger-color)' : 'var(--secondary-color)',
            color: 'white',
            fontWeight: 'bold',
            display: 'flex',
            alignItems: 'center',
            gap: '0.5rem'
          }}>
            <CheckCircle size={20} /> {status.message}
          </div>
        )}

        {/* Tab Navigation */}
        <div style={{ display: 'flex', gap: '1rem', marginBottom: '2rem', borderBottom: '3px solid black', paddingBottom: '1rem' }}>
          {(['assignment', 'jobs', 'revenue'] as const).map(tab => (
            <button
              key={tab}
              onClick={() => setActiveTab(tab)}
              style={{
                padding: '0.75rem 1.5rem',
                border: '3px solid' + (activeTab === tab ? ' black' : ' #ccc'),
                backgroundColor: activeTab === tab ? 'black' : 'white',
                color: activeTab === tab ? 'white' : 'black',
                fontWeight: 'bold',
                textTransform: 'uppercase',
                cursor: 'pointer',
                fontSize: '0.95rem'
              }}
            >
              {tab === 'assignment' && 'DISPATCH ASSIGNMENT'}
              {tab === 'jobs' && 'SYSTEM JOBS'}
              {tab === 'revenue' && 'REVENUE REPORTS'}
            </button>
          ))}
        </div>

        {/* Assignment Tab */}
        {activeTab === 'assignment' && (
          <div className="brutal-border" style={{ padding: '2rem', backgroundColor: 'white' }}>
            <h3 style={{ marginTop: 0 }}>DISPATCH ASSIGNMENT</h3>
            <p style={{ marginBottom: '1rem' }}>Manually assign PENDING shipments to active drivers.</p>
            
            <form onSubmit={handleAssignSubmit} style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '1rem 2rem' }}>
              <div>
                <label style={{ fontWeight: 'bold', display: 'block', marginBottom: '0.5rem' }}>SELECT SHIPMENT:</label>
                <select 
                  className="brutal-border" 
                  style={{ padding: '0.8rem', fontWeight: 'bold', width: '100%' }}
                  value={assignmentData.shipment_id}
                  onChange={e => setAssignmentData({...assignmentData, shipment_id: e.target.value})}
                  required
                >
                  <option value="">CHOOSE SHIPMENT...</option>
                  {shipments.map((s: any) => (
                    <option key={s.shipment_id} value={s.shipment_id}>#{s.shipment_id} → {s.destination_city}</option>
                  ))}
                </select>
              </div>

              <div>
                <label style={{ fontWeight: 'bold', display: 'block', marginBottom: '0.5rem' }}>SELECT AGENT:</label>
                <select 
                  className="brutal-border" 
                  style={{ padding: '0.8rem', fontWeight: 'bold', width: '100%' }}
                  value={assignmentData.agent_id}
                  onChange={e => setAssignmentData({...assignmentData, agent_id: e.target.value})}
                  required
                >
                  <option value="">CHOOSE AGENT...</option>
                  {agents.map((a: any) => (
                    <option key={a.agent_id} value={a.agent_id}>{a.name} - Agent {a.agent_id} ({a.status || 'AVAILABLE'})</option>
                  ))}
                </select>
              </div>

              <div>
                <label style={{ fontWeight: 'bold', display: 'block', marginBottom: '0.5rem' }}>SELECT VEHICLE:</label>
                <select 
                  className="brutal-border" 
                  style={{ padding: '0.8rem', fontWeight: 'bold', width: '100%' }}
                  value={assignmentData.vehicle_id}
                  onChange={e => setAssignmentData({...assignmentData, vehicle_id: e.target.value})}
                  required
                >
                  <option value="">CHOOSE VEHICLE...</option>
                  {vehicles.map((v: any) => (
                    <option key={v.id} value={v.id}>{v.registration_no} ({v.type})</option>
                  ))}
                </select>
              </div>

              <div>
                <label style={{ fontWeight: 'bold', display: 'block', marginBottom: '0.5rem' }}>SELECT ROUTE:</label>
                <select 
                  className="brutal-border" 
                  style={{ padding: '0.8rem', fontWeight: 'bold', width: '100%' }}
                  value={assignmentData.route_id}
                  onChange={e => setAssignmentData({...assignmentData, route_id: e.target.value})}
                  required
                >
                  <option value="">CHOOSE ROUTE...</option>
                  {routes.map((r: any) => (
                    <option key={r.id} value={r.id}>Route {r.id}: {r.origin} → {r.destination}</option>
                  ))}
                </select>
              </div>

              <button type="submit" className="brutal-border brutal-shadow-interactive" style={{
                padding: '1rem',
                backgroundColor: 'var(--primary-color)',
                color: 'white',
                fontWeight: 'bold',
                gridColumn: '1 / -1'
              }}>
                DISPATCH NOW
              </button>
            </form>
          </div>
        )}

        {/* System Jobs Tab */}
        {activeTab === 'jobs' && (
          <div className="brutal-border" style={{ padding: '2rem', backgroundColor: 'var(--bg-color)' }}>
            <h3 style={{ marginTop: 0 }}>SYSTEM BATCH JOBS</h3>
            <p style={{ marginBottom: '2rem' }}>Trigger database operations manually. These run synchronously.</p>
            
            <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(300px, 1fr))', gap: '1rem' }}>
              <button 
                onClick={() => handleBackgroundJob('Ratings Sync', adminApi.calculateRatings)}
                className="brutal-border brutal-shadow-interactive"
                style={{ padding: '1.5rem', backgroundColor: 'white', fontWeight: 'bold', textAlign: 'left' }}
              >
                <div style={{ fontSize: '1rem' }}>CALCULATE AGENT RATINGS</div>
                <div style={{ fontSize: '0.8rem', marginTop: '0.5rem', color: '#666' }}>Updates delivery ratings from historical data</div>
              </button>
              
              <button 
                onClick={() => handleBackgroundJob('Payment Sweeper', adminApi.processPayments)}
                className="brutal-border brutal-shadow-interactive"
                style={{ padding: '1.5rem', backgroundColor: 'white', fontWeight: 'bold', textAlign: 'left' }}
              >
                <div style={{ fontSize: '1rem' }}>PROCESS PENDING PAYMENTS</div>
                <div style={{ fontSize: '0.8rem', marginTop: '0.5rem', color: '#666' }}>Processes all pending payment transactions</div>
              </button>
              
              <button 
                onClick={() => handleBackgroundJob('Archiver (6 Months)', () => adminApi.archiveShipments(6))}
                className="brutal-border brutal-shadow-interactive"
                style={{ padding: '1.5rem', backgroundColor: 'white', fontWeight: 'bold', textAlign: 'left' }}
              >
                <div style={{ fontSize: '1rem' }}>ARCHIVE OLD SHIPMENTS</div>
                <div style={{ fontSize: '0.8rem', marginTop: '0.5rem', color: '#666' }}>Archives shipments older than 6 months</div>
              </button>
            </div>
          </div>
        )}

        {/* Revenue Reports Tab */}
        {activeTab === 'revenue' && (
          <div className="brutal-border" style={{ padding: '2rem', backgroundColor: 'var(--bg-color)' }}>
            <h3 style={{ display: 'flex', alignItems: 'center', gap: '0.5rem', marginTop: 0 }}>
              <TrendingUp size={24} /> REVENUE REPORTS
            </h3>
            <p style={{ marginBottom: '1.5rem' }}>Generate monthly revenue breakdown by payment mode and payer.</p>
            
            <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr auto', gap: '1rem', marginBottom: '2rem', alignItems: 'flex-end' }}>
              <div>
                <label style={{ fontWeight: 'bold', display: 'block', marginBottom: '0.5rem' }}>YEAR:</label>
                <input 
                  type="number" 
                  className="brutal-border"
                  style={{ padding: '0.8rem', width: '100%', fontWeight: 'bold' }}
                  value={revenueFilters.year}
                  onChange={e => setRevenueFilters({...revenueFilters, year: parseInt(e.target.value)})}
                  min="2020"
                  max={new Date().getFullYear()}
                />
              </div>
              <div>
                <label style={{ fontWeight: 'bold', display: 'block', marginBottom: '0.5rem' }}>MONTH:</label>
                <select 
                  className="brutal-border"
                  style={{ padding: '0.8rem', width: '100%', fontWeight: 'bold' }}
                  value={revenueFilters.month}
                  onChange={e => setRevenueFilters({...revenueFilters, month: parseInt(e.target.value)})}
                >
                  {Array.from({length: 12}, (_, i) => (
                    <option key={i+1} value={i+1}>{String(i+1).padStart(2, '0')}</option>
                  ))}
                </select>
              </div>
              <button
                onClick={fetchRevenueReport}
                className="brutal-border brutal-shadow-interactive"
                style={{ padding: '0.8rem 1.5rem', backgroundColor: 'var(--primary-color)', color: 'white', fontWeight: 'bold', whiteSpace: 'nowrap' }}
              >
                GENERATE REPORT
              </button>
            </div>

            {revenueData.length > 0 && (
              <div style={{ overflowX: 'auto' }}>
                <table style={{ width: '100%', borderCollapse: 'collapse' }}>
                  <thead>
                    <tr style={{ backgroundColor: 'black', color: 'white' }}>
                      <th style={{ padding: '0.8rem', textAlign: 'left', border: '2px solid black', fontWeight: 'bold' }}>METRIC</th>
                      <th style={{ padding: '0.8rem', textAlign: 'right', border: '2px solid black', fontWeight: 'bold' }}>VALUE</th>
                    </tr>
                  </thead>
                  <tbody>
                    {revenueData.map((row: any, idx: number) => (
                      <tr key={idx} style={{ backgroundColor: idx % 2 === 0 ? 'white' : '#f5f5f5' }}>
                        <td style={{ padding: '0.8rem', textAlign: 'left', border: '1px solid #ccc', fontWeight: 'bold' }}>
                          {Object.keys(row)[0]}
                        </td>
                        <td style={{ padding: '0.8rem', textAlign: 'right', border: '1px solid #ccc' }}>
                          {typeof row[Object.keys(row)[0]] === 'number' 
                            ? `$${row[Object.keys(row)[0]].toFixed(2)}` 
                            : row[Object.keys(row)[0]]}
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            )}
          </div>
        )}
      </div>
    </Layout>
  );
};
