export type UserRole = 'CITIZEN' | 'OPERATOR' | 'ADMIN';

export type IncidentStatus = 
  | 'DETECTED'
  | 'VERIFYING'
  | 'CONFIRMED'
  | 'ALERT_SENT'
  | 'RESPONDING'
  | 'RESOLVED'
  | 'ARCHIVED'
  | 'FALSE_ALARM';

export type SeverityLevel = 
  | 'Level 1 — Minor'
  | 'Level 2 — Moderate'
  | 'Level 3 — Severe'
  | 'Level 4 — Critical';

export interface User {
  id: string;
  email: string;
  full_name: string;
  role: UserRole;
  phone_number?: string;
  blood_group?: string;
  emergency_notes?: string;
  is_active: boolean;
  created_at: string;
}

export interface EmergencyContact {
  id: string;
  user_id: string;
  name: string;
  relationship_type: string;
  phone_number: string;
  email?: string;
  is_primary: boolean;
  notify_sms: boolean;
  notify_email: boolean;
  created_at: string;
}

export interface ExplainabilitySignal {
  category: string;
  title: string;
  description: string;
  impact_weight: string;
  value: string;
}

export interface Incident {
  id: string;
  title: string;
  timestamp: string;
  status: IncidentStatus;
  severity: SeverityLevel;
  severity_code: number;
  confidence_score: number;
  accident_type: string;
  latitude: number;
  longitude: number;
  address: string;
  landmark?: string;
  camera_id?: string;
  vehicles_involved: number;
  evidence_media_url?: string;
  explainability_summary?: string;
  explainability_signals?: string; // JSON string
  is_simulated: boolean;
  reporter_id?: string;
  assigned_hospital?: string;
  assigned_police_unit?: string;
  response_eta_minutes?: number;
  created_at: string;
  updated_at: string;
}

export interface IncidentKPIs {
  total_incidents: number;
  active_incidents: number;
  confirmed_incidents: number;
  responding_incidents: number;
  resolved_incidents: number;
  false_alarms_suppressed: number;
  average_response_time_minutes: number;
  overall_detection_accuracy: number;
}

export interface ScenarioFrameData {
  frame_idx: number;
  timestamp_s: number;
  boxes: Array<{
    x: number;
    y: number;
    w: number;
    h: number;
    class_name: string;
    track_id?: number;
  }>;
}

export interface BenchmarkScenario {
  scenario_id: string;
  title: string;
  category: string;
  expected_accident: boolean;
  expected_severity: string;
  expected_type: string;
  description: string;
  location_name: string;
  latitude: number;
  longitude: number;
  frame_count: number;
  frames?: ScenarioFrameData[];
}

export interface NearbyFacility {
  id: string;
  name: string;
  facility_type: 'HOSPITAL' | 'POLICE' | 'FIRE_STATION' | 'AMBULANCE_BASE';
  latitude: number;
  longitude: number;
  address: string;
  phone: string;
  available_units: number;
  trauma_care_level?: string;
  distance_km?: number;
  estimated_eta_minutes?: number;
}

export interface AuditLog {
  id: string;
  incident_id: string;
  user_id?: string;
  user_email?: string;
  user_role?: string;
  action: string;
  previous_state?: string;
  new_state?: string;
  reasoning?: string;
  ip_address?: string;
  timestamp: string;
}

export interface HotspotCluster {
  id: string;
  location_name: string;
  latitude: number;
  longitude: number;
  incident_count: number;
  severity_index: number;
  primary_risk_factor: string;
  road_type: string;
}

export interface AnalyticsSummary {
  total_incidents_logged: number;
  active_critical_emergencies: number;
  average_response_sla_mins: number;
  hotspots: HotspotCluster[];
  hourly_distribution: { hour_of_day: number; incident_count: number; peak_severity: string }[];
  daily_distribution: Record<string, number>;
  severity_distribution: { level: string; count: number; percentage: number }[];
  vehicle_distribution: Record<string, number>;
  road_type_distribution: Record<string, number>;
  false_alarm_reduction_rate: number;
}

export interface SystemThresholdConfig {
  id: string;
  config_name: string;
  confidence_threshold_low: number;
  confidence_threshold_medium: number;
  confidence_threshold_high: number;
  temporal_verification_frames: number;
  auto_dispatch_enabled: boolean;
  video_retention_days: number;
  updated_at: string;
}
