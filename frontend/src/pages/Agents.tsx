import React, { useEffect, useState } from 'react';
import { Layout } from '../components/Layout';
import { Card } from '../components/Card';
import { adminApi } from '../api/client';
import { Users, Bike, Truck, Copy, Check } from 'lucide-react';

export const Agents: React.FC = () => {
  const [agents, setAgents] = useState<any[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');
  const [copiedEmail, setCopiedEmail] = useState<string | null>(null);

  useEffect(() => {
    fetchAgents();
  }, []);

  const fetchAgents = async () => {
    try {
      const response = await adminApi.getAgents();
      setAgents(response.data);
      setLoading(false);
    } catch (err: any) {
      setError('Failed to load agents');
      console.error(err);
      setLoading(false);
    }
  };

  const copyToClipboard = (text: string, email: string) => {
    navigator.clipboard.writeText(text).then(() => {
      setCopiedEmail(email);
      setTimeout(() => setCopiedEmail(null), 2000);
    });
  };

  const defaultCredentials = {
    password: 'Agent123'
  };

  const AgentCard = ({ agent }: any) => (
    <Card style={{
      marginBottom: '1.5rem',
      padding: '1.5rem',
      borderLeft: `5px solid ${agent.agent_type === 'BIKE' ? '#FF6B6B' : '#4ECDC4'}`,
      display: 'grid',
      gridTemplateColumns: '1fr 1fr',
      gap: '2rem'
    }}>
      <div>
        <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem', marginBottom: '1rem' }}>
          {agent.agent_type === 'BIKE' ? <Bike size={24} /> : <Truck size={24} />}
          <h3 style={{ fontSize: '1.5rem', fontWeight: 800, margin: 0 }}>{agent.name}</h3>
        </div>
        
        <div style={{ marginBottom: '1rem' }}>
          <p style={{ fontSize: '0.9rem', color: '#666', margin: '0.5rem 0' }}>
            <strong>Type:</strong> {agent.agent_type === 'BIKE' ? 'BIKE DELIVERY' : 'TRUCK DELIVERY'}
          </p>
          <p style={{ fontSize: '0.9rem', color: '#666', margin: '0.5rem 0' }}>
            <strong>License:</strong> {agent.license_no}
          </p>
          <p style={{ fontSize: '0.9rem', color: '#666', margin: '0.5rem 0' }}>
            <strong>Capacity:</strong> {agent.capacity} {agent.agent_type === 'BIKE' ? 'kg' : 'kg'}
          </p>
          <p style={{ fontSize: '0.9rem', color: '#666', margin: '0.5rem 0' }}>
            <strong>Status:</strong> 
            <span style={{
              backgroundColor: agent.status === 'AVAILABLE' ? '#90EE90' : '#FFB6C6',
              padding: '0.25rem 0.75rem',
              marginLeft: '0.5rem',
              fontWeight: 'bold',
              borderRadius: '3px'
            }}>
              {agent.status}
            </span>
          </p>
        </div>

        <div style={{ marginTop: '1rem' }}>
          <p style={{ fontSize: '0.85rem', color: '#666', margin: '0.25rem 0' }}>
            <strong>Deliveries:</strong> {agent.total_deliveries}
          </p>
          <p style={{ fontSize: '0.85rem', color: '#666', margin: '0.25rem 0' }}>
            <strong>Rating:</strong> ⭐ {parseFloat(agent.rating).toFixed(2)}/5.00
          </p>
        </div>
      </div>

      <div style={{
        backgroundColor: '#f9f9f9',
        padding: '1rem',
        border: '2px solid black',
        display: 'flex',
        flexDirection: 'column',
        justifyContent: 'space-between'
      }}>
        <div>
          <h4 style={{ margin: '0 0 1rem 0', fontSize: '1rem' }}>LOGIN CREDENTIALS</h4>
          
          <div style={{ marginBottom: '1rem' }}>
            <p style={{ fontSize: '0.8rem', color: '#666', margin: '0 0 0.25rem 0' }}>Email:</p>
            <div style={{ display: 'flex', gap: '0.5rem', alignItems: 'center' }}>
              <code style={{
                backgroundColor: 'white',
                padding: '0.5rem',
                border: '1px solid black',
                flex: 1,
                fontWeight: 'bold',
                wordBreak: 'break-all'
              }}>
                {agent.email}
              </code>
              <button
                onClick={() => copyToClipboard(agent.email, agent.email)}
                style={{
                  padding: '0.5rem',
                  backgroundColor: copiedEmail === agent.email ? '#90EE90' : 'white',
                  border: '2px solid black',
                  cursor: 'pointer',
                  fontWeight: 'bold',
                  display: 'flex',
                  alignItems: 'center',
                  gap: '0.25rem'
                }}
              >
                {copiedEmail === agent.email ? <Check size={16} /> : <Copy size={16} />}
              </button>
            </div>
          </div>

          <div>
            <p style={{ fontSize: '0.8rem', color: '#666', margin: '0 0 0.25rem 0' }}>Password:</p>
            <div style={{ display: 'flex', gap: '0.5rem', alignItems: 'center' }}>
              <code style={{
                backgroundColor: 'white',
                padding: '0.5rem',
                border: '1px solid black',
                flex: 1,
                fontWeight: 'bold',
                letterSpacing: '0.15em'
              }}>
                {defaultCredentials.password}
              </code>
              <button
                onClick={() => copyToClipboard(defaultCredentials.password, `pwd-${agent.email}`)}
                style={{
                  padding: '0.5rem',
                  backgroundColor: copiedEmail === `pwd-${agent.email}` ? '#90EE90' : 'white',
                  border: '2px solid black',
                  cursor: 'pointer',
                  fontWeight: 'bold',
                  display: 'flex',
                  alignItems: 'center',
                  gap: '0.25rem'
                }}
              >
                {copiedEmail === `pwd-${agent.email}` ? <Check size={16} /> : <Copy size={16} />}
              </button>
            </div>
          </div>
        </div>

        <div style={{
          backgroundColor: '#FFFACD',
          padding: '0.75rem',
          border: '2px solid black',
          marginTop: '1rem',
          fontSize: '0.75rem',
          textAlign: 'center',
          fontWeight: 'bold'
        }}>
          📞 Contact: {agent.phone}
        </div>
      </div>
    </Card>
  );

  return (
    <Layout>
      <h2 style={{
        fontSize: '2.5rem',
        borderBottom: '5px solid black',
        paddingBottom: '1rem',
        marginBottom: '2rem',
        display: 'flex',
        alignItems: 'center',
        gap: '0.75rem'
      }}>
        <Users size={40} /> DELIVERY AGENTS SYSTEM
      </h2>

      {error && (
        <div className="brutal-border" style={{
          padding: '1rem',
          backgroundColor: 'var(--danger-color)',
          color: 'white',
          fontWeight: 'bold',
          marginBottom: '2rem'
        }}>
          ⚠️ ERROR: {error}
        </div>
      )}

      {loading ? (
        <h3 style={{ textAlign: 'center', fontSize: '1.3rem' }}>🔄 LOADING AGENTS...</h3>
      ) : agents.length === 0 ? (
        <div className="brutal-border" style={{
          padding: '2rem',
          textAlign: 'center',
          backgroundColor: '#fff3cd'
        }}>
          <h3>No agents available</h3>
          <p>Please contact system administrator</p>
        </div>
      ) : (
        <>
          <div style={{
            backgroundColor: '#E8F5E9',
            padding: '1rem',
            marginBottom: '2rem',
            border: '3px solid black',
            fontWeight: 'bold'
          }}>
            ✓ {agents.length} Active Delivery Agent{agents.length !== 1 ? 's' : ''} Ready for Deployment
          </div>

          {agents.map((agent, index) => (
            <AgentCard key={agent.agent_id} agent={agent} />
          ))}
        </>
      )}
    </Layout>
  );
};
