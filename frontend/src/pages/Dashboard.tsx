import React, { useEffect, useState } from 'react';
import { Layout } from '../components/Layout';
import { Card } from '../components/Card';
import { dashboardApi } from '../api/client';
import { Truck, PackageCheck, AlertTriangle, Users, BarChart3, DollarSign } from 'lucide-react';

export const Dashboard: React.FC = () => {
  const [stats, setStats] = useState<any>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');
  const userRole = localStorage.getItem('userRole');
  const isAdmin = userRole === 'ADMIN';

  useEffect(() => {
    const fetchDashboard = async () => {
      try {
        const endpoint = isAdmin ? dashboardApi.getAdminSummary() : dashboardApi.getSummary();
        const response = await endpoint;
        setStats(response.data);
      } catch (err: any) {
        setError('Failed to load dashboard statistics.');
        console.error(err);
      } finally {
        setLoading(false);
      }
    };
    fetchDashboard();
  }, [isAdmin]);

  const StatBox = ({ title, value, icon: Icon, color }: any) => (
    <Card style={{ borderLeft: `10px solid ${color}`, display: 'flex', alignItems: 'center', gap: '1.5rem', padding: '1.5rem' }}>
      <div style={{ backgroundColor: color, color: 'white', padding: '1rem', border: '3px solid black' }} className="brutal-shadow">
        <Icon size={40} />
      </div>
      <div>
        <h3 style={{ fontSize: '1rem', color: '#555', margin: 0 }}>{title}</h3>
        <p style={{ fontSize: '3rem', fontWeight: 800, margin: 0 }}>{value}</p>
      </div>
    </Card>
  );

  return (
    <Layout>
      <h2 style={{ fontSize: '2.5rem', borderBottom: '5px solid black', paddingBottom: '1rem', marginBottom: '2rem' }}>
        {isAdmin ? 'ADMIN DASHBOARD' : 'SYSTEM DASHBOARD'}
      </h2>

      {error ? (
        <div className="brutal-border" style={{ padding: '1rem', backgroundColor: 'var(--danger-color)', color: 'white', fontWeight: 'bold' }}>
          ERROR: {error}
        </div>
      ) : loading ? (
        <h3 style={{ textAlign: 'center' }}>FETCHING CONSTRUCTS...</h3>
      ) : (
        <>
          {/* Customer Dashboard Stats */}
          {!isAdmin && (
            <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(300px, 1fr))', gap: '2rem', marginBottom: '3rem' }}>
              <StatBox title="TOTAL SHIPMENTS" value={stats?.total_shipments || 0} icon={PackageCheck} color="var(--primary-color)" />
              <StatBox title="PENDING DELIVERY" value={stats?.pending_shipments || 0} icon={Truck} color="var(--accent-color)" />
              <StatBox title="ACTIVE COURIERS" value={stats?.active_couriers || 0} icon={Users} color="var(--secondary-color)" />
              <StatBox title="TOTAL REVENUE" value={`$${stats?.total_revenue || '0.00'}`} icon={AlertTriangle} color="#000" />
            </div>
          )}

          {/* Admin Dashboard Stats */}
          {isAdmin && (
            <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(300px, 1fr))', gap: '2rem', marginBottom: '3rem' }}>
              <StatBox title="TOTAL SHIPMENTS" value={stats?.total_shipments || 0} icon={PackageCheck} color="var(--primary-color)" />
              <StatBox title="DELIVERED" value={stats?.delivered_shipments || 0} icon={Truck} color="var(--secondary-color)" />
              <StatBox title="IN TRANSIT" value={stats?.in_transit_shipments || 0} icon={BarChart3} color="var(--accent-color)" />
              <StatBox title="ACTIVE AGENTS" value={stats?.active_agents || 0} icon={Users} color="#0066cc" />
              <StatBox title="TOTAL REVENUE" value={`$${stats?.total_revenue || '0.00'}`} icon={DollarSign} color="#00aa00" />
              <StatBox title="PENDING PAYMENTS" value={stats?.pending_payments || 0} icon={AlertTriangle} color="#cc6600" />
            </div>
          )}

          <Card style={{ marginTop: '3rem' }}>
            <h3 style={{ fontSize: '1.8rem', marginBottom: '1rem' }}>SYSTEM INTELLIGENCE LOG</h3>
            <div style={{ border: '3px solid black', backgroundColor: '#f0f0f0', padding: '1rem', fontFamily: 'Courier Prime, monospace', height: '200px', overflowY: 'auto' }}>
              {isAdmin ? (
                <>
                  <p>&gt; [ADMIN] Dashboard loaded with management view.</p>
                  <p>&gt; [SYSTEM] Revenue tracking: Active</p>
                  <p>&gt; [SYSTEM] Agent performance monitoring: Active</p>
                  <p>&gt; [SYSTEM] Payment processing queue: {stats?.pending_payments || 0} pending</p>
                  <p>&gt; [SYSTEM] Awaiting further commands...</p>
                </>
              ) : (
                <>
                  <p>&gt; [SYSTEM] Dashboard loaded successfully.</p>
                  <p>&gt; [SYSTEM] Awaiting further commands...</p>
                  <p>&gt; [WARNING] {stats?.pending_shipments || 0} shipments awaiting delivery.</p>
                  <p>&gt; [INFO] Your account is active and verified.</p>
                </>
              )}
            </div>
          </Card>
        </>
      )}
    </Layout>
  );
};
