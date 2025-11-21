import React, { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import { useQuery } from 'react-query';
import { authAPI, issuesAPI } from '../services/api';
import { Issue, User } from '../types';
import MapComponent from '../components/MapComponent';
import IssueList from '../components/IssueList';
import StatsPanel from '../components/StatsPanel';

const DashboardPage: React.FC = () => {
  const [user, setUser] = useState<User | null>(null);
  const [selectedIssue, setSelectedIssue] = useState<Issue | null>(null);
  const [filters, setFilters] = useState({
    status: '',
    issue_type: '',
  });
  const navigate = useNavigate();

  // Check authentication
  useEffect(() => {
    const token = localStorage.getItem('access_token');
    if (!token) {
      navigate('/login');
      return;
    }

    // Load user data
    authAPI.getCurrentUser()
      .then(setUser)
      .catch(() => {
        localStorage.removeItem('access_token');
        navigate('/login');
      });
  }, [navigate]);

  // Fetch issues
  const { data: issues = [], isLoading, refetch } = useQuery(
    ['issues', filters],
    () => issuesAPI.getIssues(0, 100, filters),
    {
      enabled: !!user,
      refetchInterval: 30000, // Refetch every 30 seconds
    }
  );

  const handleLogout = () => {
    localStorage.removeItem('access_token');
    navigate('/login');
  };

  const handleFilterChange = (key: string, value: string) => {
    setFilters(prev => ({ ...prev, [key]: value }));
  };

  const handleIssueSelect = (issue: Issue) => {
    setSelectedIssue(issue);
  };

  const handleIssueUpdate = async (issueId: number, updates: any) => {
    try {
      await issuesAPI.updateIssue(issueId, updates);
      refetch();
      setSelectedIssue(null);
    } catch (error) {
      console.error('Failed to update issue:', error);
    }
  };

  if (!user) {
    return <div>Loading...</div>;
  }

  return (
    <div className="dashboard-container">
      <div className="sidebar">
        <div className="stats">
          <StatsPanel issues={issues} />
        </div>
        
        <div className="filters">
          <div className="filter-group">
            <label>Status</label>
            <select
              value={filters.status}
              onChange={(e) => handleFilterChange('status', e.target.value)}
            >
              <option value="">All Statuses</option>
              <option value="pending">Pending</option>
              <option value="verified">Verified</option>
              <option value="in_progress">In Progress</option>
              <option value="resolved">Resolved</option>
            </select>
          </div>
          
          <div className="filter-group">
            <label>Type</label>
            <select
              value={filters.issue_type}
              onChange={(e) => handleFilterChange('issue_type', e.target.value)}
            >
              <option value="">All Types</option>
              <option value="pothole">Pothole</option>
              <option value="broken_streetlight">Broken Streetlight</option>
              <option value="damaged_sidewalk">Damaged Sidewalk</option>
              <option value="other">Other</option>
            </select>
          </div>
        </div>

        <IssueList
          issues={issues}
          selectedIssue={selectedIssue}
          onIssueSelect={handleIssueSelect}
          onIssueUpdate={handleIssueUpdate}
          isLoading={isLoading}
        />
      </div>

      <div className="main-content">
        <div className="header">
          <h1>Aegis AI Dashboard</h1>
          <div className="user-info">
            <span>Welcome, {user.email}</span>
            <button className="logout-button" onClick={handleLogout}>
              Logout
            </button>
          </div>
        </div>
        
        <div className="map-container">
          <MapComponent
            issues={issues}
            selectedIssue={selectedIssue}
            onIssueSelect={handleIssueSelect}
          />
        </div>
      </div>
    </div>
  );
};

export default DashboardPage;

