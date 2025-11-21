import React from 'react';
import { Issue } from '../types';

interface StatsPanelProps {
  issues: Issue[];
}

const StatsPanel: React.FC<StatsPanelProps> = ({ issues }) => {
  const stats = {
    total: issues.length,
    pending: issues.filter(i => i.status === 'pending').length,
    verified: issues.filter(i => i.status === 'verified').length,
    in_progress: issues.filter(i => i.status === 'in_progress').length,
    resolved: issues.filter(i => i.status === 'resolved').length,
  };

  const issueTypeStats = {
    pothole: issues.filter(i => i.issue_type === 'pothole').length,
    broken_streetlight: issues.filter(i => i.issue_type === 'broken_streetlight').length,
    damaged_sidewalk: issues.filter(i => i.issue_type === 'damaged_sidewalk').length,
    other: issues.filter(i => i.issue_type === 'other').length,
  };

  return (
    <div>
      <h3 style={{ marginBottom: '15px', color: '#333' }}>Statistics</h3>
      
      <div className="stats">
        <div className="stat-card">
          <div className="stat-number">{stats.total}</div>
          <div className="stat-label">Total Issues</div>
        </div>
        
        <div className="stat-card">
          <div className="stat-number">{stats.pending}</div>
          <div className="stat-label">Pending</div>
        </div>
        
        <div className="stat-card">
          <div className="stat-number">{stats.resolved}</div>
          <div className="stat-label">Resolved</div>
        </div>
      </div>

      <div style={{ marginTop: '20px' }}>
        <h4 style={{ marginBottom: '10px', color: '#333', fontSize: '14px' }}>
          By Issue Type
        </h4>
        
        <div style={{ display: 'flex', flexDirection: 'column', gap: '8px' }}>
          <div style={{ display: 'flex', justifyContent: 'space-between', fontSize: '12px' }}>
            <span>🕳️ Potholes</span>
            <span style={{ fontWeight: 'bold' }}>{issueTypeStats.pothole}</span>
          </div>
          
          <div style={{ display: 'flex', justifyContent: 'space-between', fontSize: '12px' }}>
            <span>💡 Streetlights</span>
            <span style={{ fontWeight: 'bold' }}>{issueTypeStats.broken_streetlight}</span>
          </div>
          
          <div style={{ display: 'flex', justifyContent: 'space-between', fontSize: '12px' }}>
            <span>🚶 Sidewalks</span>
            <span style={{ fontWeight: 'bold' }}>{issueTypeStats.damaged_sidewalk}</span>
          </div>
          
          <div style={{ display: 'flex', justifyContent: 'space-between', fontSize: '12px' }}>
            <span>⚠️ Other</span>
            <span style={{ fontWeight: 'bold' }}>{issueTypeStats.other}</span>
          </div>
        </div>
      </div>

      <div style={{ marginTop: '20px' }}>
        <h4 style={{ marginBottom: '10px', color: '#333', fontSize: '14px' }}>
          Status Breakdown
        </h4>
        
        <div style={{ display: 'flex', flexDirection: 'column', gap: '8px' }}>
          <div style={{ display: 'flex', justifyContent: 'space-between', fontSize: '12px' }}>
            <span style={{ color: '#FF9800' }}>● Pending</span>
            <span style={{ fontWeight: 'bold' }}>{stats.pending}</span>
          </div>
          
          <div style={{ display: 'flex', justifyContent: 'space-between', fontSize: '12px' }}>
            <span style={{ color: '#2196F3' }}>● Verified</span>
            <span style={{ fontWeight: 'bold' }}>{stats.verified}</span>
          </div>
          
          <div style={{ display: 'flex', justifyContent: 'space-between', fontSize: '12px' }}>
            <span style={{ color: '#9C27B0' }}>● In Progress</span>
            <span style={{ fontWeight: 'bold' }}>{stats.in_progress}</span>
          </div>
          
          <div style={{ display: 'flex', justifyContent: 'space-between', fontSize: '12px' }}>
            <span style={{ color: '#4CAF50' }}>● Resolved</span>
            <span style={{ fontWeight: 'bold' }}>{stats.resolved}</span>
          </div>
        </div>
      </div>
    </div>
  );
};

export default StatsPanel;

