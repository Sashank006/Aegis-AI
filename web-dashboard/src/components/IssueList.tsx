import React from 'react';
import { Issue } from '../types';

interface IssueListProps {
  issues: Issue[];
  selectedIssue: Issue | null;
  onIssueSelect: (issue: Issue) => void;
  onIssueUpdate: (issueId: number, updates: any) => void;
  isLoading: boolean;
}

const IssueList: React.FC<IssueListProps> = ({
  issues,
  selectedIssue,
  onIssueSelect,
  onIssueUpdate,
  isLoading,
}) => {
  const getIssueTypeIcon = (type: string) => {
    switch (type) {
      case 'pothole':
        return '🕳️';
      case 'broken_streetlight':
        return '💡';
      case 'damaged_sidewalk':
        return '🚶';
      default:
        return '⚠️';
    }
  };

  const handleStatusChange = (issueId: number, newStatus: string) => {
    onIssueUpdate(issueId, { status: newStatus });
  };

  if (isLoading) {
    return (
      <div className="issue-list">
        <div style={{ textAlign: 'center', padding: '20px' }}>
          Loading issues...
        </div>
      </div>
    );
  }

  if (issues.length === 0) {
    return (
      <div className="issue-list">
        <div style={{ textAlign: 'center', padding: '20px' }}>
          <div style={{ fontSize: '48px', marginBottom: '16px' }}>📋</div>
          <div style={{ fontSize: '18px', fontWeight: 'bold', marginBottom: '8px' }}>
            No Issues Found
          </div>
          <div style={{ color: '#666' }}>
            No issues match your current filters.
          </div>
        </div>
      </div>
    );
  }

  return (
    <div className="issue-list">
      <h3 style={{ marginBottom: '15px', color: '#333' }}>
        Issues ({issues.length})
      </h3>
      
      {issues.map((issue) => (
        <div
          key={issue.id}
          className={`issue-card ${selectedIssue?.id === issue.id ? 'selected' : ''}`}
          onClick={() => onIssueSelect(issue)}
        >
          <div className="issue-header">
            <div className="issue-type">
              {getIssueTypeIcon(issue.issue_type)} {issue.issue_type.replace('_', ' ')}
            </div>
            <div className={`status-badge ${issue.status}`}>
              {issue.status}
            </div>
          </div>
          
          {issue.description && (
            <div className="issue-description">
              {issue.description}
            </div>
          )}
          
          <div className="issue-meta">
            <div>
              {new Date(issue.created_at).toLocaleDateString()}
            </div>
            <div>
              by {issue.user.email}
            </div>
          </div>

          {/* Status update dropdown for city workers */}
          <div style={{ marginTop: '10px' }}>
            <select
              value={issue.status}
              onChange={(e) => handleStatusChange(issue.id, e.target.value)}
              onClick={(e) => e.stopPropagation()}
              style={{
                width: '100%',
                padding: '4px 8px',
                fontSize: '12px',
                border: '1px solid #ddd',
                borderRadius: '4px',
                backgroundColor: '#fff',
              }}
            >
              <option value="pending">Pending</option>
              <option value="verified">Verified</option>
              <option value="in_progress">In Progress</option>
              <option value="resolved">Resolved</option>
            </select>
          </div>
        </div>
      ))}
    </div>
  );
};

export default IssueList;

