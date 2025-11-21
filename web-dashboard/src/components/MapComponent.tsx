import React, { useEffect, useRef } from 'react';
import { MapContainer, TileLayer, Marker, Popup } from 'react-leaflet';
import L from 'leaflet';
import { Issue } from '../types';

interface MapComponentProps {
  issues: Issue[];
  selectedIssue: Issue | null;
  onIssueSelect: (issue: Issue) => void;
}

// Fix for default markers in react-leaflet
delete (L.Icon.Default.prototype as any)._getIconUrl;
L.Icon.Default.mergeOptions({
  iconRetinaUrl: 'https://cdnjs.cloudflare.com/ajax/libs/leaflet/1.7.1/images/marker-icon-2x.png',
  iconUrl: 'https://cdnjs.cloudflare.com/ajax/libs/leaflet/1.7.1/images/marker-icon.png',
  shadowUrl: 'https://cdnjs.cloudflare.com/ajax/libs/leaflet/1.7.1/images/marker-shadow.png',
});

const MapComponent: React.FC<MapComponentProps> = ({
  issues,
  selectedIssue,
  onIssueSelect,
}) => {
  const mapRef = useRef<L.Map>(null);

  // Create custom markers for different issue types
  const createCustomIcon = (issueType: string) => {
    const colors = {
      pothole: '#FF5722',
      broken_streetlight: '#FFC107',
      damaged_sidewalk: '#9C27B0',
      other: '#607D8B',
    };

    return L.divIcon({
      className: 'issue-marker',
      html: `<div style="
        background-color: ${colors[issueType as keyof typeof colors] || colors.other};
        width: 20px;
        height: 20px;
        border-radius: 50%;
        border: 2px solid white;
        box-shadow: 0 2px 4px rgba(0,0,0,0.3);
      "></div>`,
      iconSize: [20, 20],
      iconAnchor: [10, 10],
    });
  };

  const getStatusColor = (status: string) => {
    switch (status) {
      case 'pending':
        return '#FF9800';
      case 'verified':
        return '#2196F3';
      case 'in_progress':
        return '#9C27B0';
      case 'resolved':
        return '#4CAF50';
      default:
        return '#666';
    }
  };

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

  // Center map on selected issue
  useEffect(() => {
    if (selectedIssue && mapRef.current) {
      mapRef.current.setView([selectedIssue.latitude, selectedIssue.longitude], 16);
    }
  }, [selectedIssue]);

  // Chicago center coordinates
  const defaultCenter: [number, number] = [41.8781, -87.6298]; // Chicago, IL
  const defaultZoom = 11;

  return (
    <MapContainer
      center={defaultCenter}
      zoom={defaultZoom}
      style={{ height: '100%', width: '100%' }}
      ref={mapRef}
    >
      <TileLayer
        attribution='&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors'
        url="https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png"
      />
      
      {issues.map((issue) => (
        <Marker
          key={issue.id}
          position={[issue.latitude, issue.longitude]}
          icon={createCustomIcon(issue.issue_type)}
          eventHandlers={{
            click: () => onIssueSelect(issue),
          }}
        >
          <Popup>
            <div style={{ minWidth: '200px' }}>
              <div style={{ display: 'flex', alignItems: 'center', marginBottom: '8px' }}>
                <span style={{ fontSize: '20px', marginRight: '8px' }}>
                  {getIssueTypeIcon(issue.issue_type)}
                </span>
                <div>
                  <div style={{ fontWeight: 'bold', textTransform: 'capitalize' }}>
                    {issue.issue_type.replace('_', ' ')}
                  </div>
                  <div
                    className={`status-badge ${issue.status}`}
                    style={{ marginTop: '4px' }}
                  >
                    {issue.status}
                  </div>
                </div>
              </div>
              
              {issue.description && (
                <div style={{ marginBottom: '8px', fontSize: '14px' }}>
                  {issue.description}
                </div>
              )}
              
              <div style={{ fontSize: '12px', color: '#666' }}>
                <div>Reported: {new Date(issue.created_at).toLocaleDateString()}</div>
                <div>By: {issue.user.email}</div>
                {issue.confidence_score && (
                  <div>Confidence: {(issue.confidence_score * 100).toFixed(0)}%</div>
                )}
              </div>
            </div>
          </Popup>
        </Marker>
      ))}
    </MapContainer>
  );
};

export default MapComponent;
