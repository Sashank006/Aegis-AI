export interface User {
  id: number;
  email: string;
  role: 'resident' | 'city_worker';
  created_at: string;
}

export interface Issue {
  id: number;
  user_id: number;
  issue_type: 'pothole' | 'broken_streetlight' | 'damaged_sidewalk' | 'other';
  description?: string;
  image_url?: string;
  latitude: number;
  longitude: number;
  status: 'pending' | 'verified' | 'in_progress' | 'resolved';
  confidence_score?: number;
  created_at: string;
  updated_at: string;
  user: User;
}

export interface IssueUpdate {
  status?: 'pending' | 'verified' | 'in_progress' | 'resolved';
  description?: string;
}

export interface AuthResponse {
  access_token: string;
  token_type: string;
}

