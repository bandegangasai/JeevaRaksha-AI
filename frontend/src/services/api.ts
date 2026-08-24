import axios from 'axios';
import { 
  Incident, 
  IncidentKPIs, 
  BenchmarkScenario, 
  NearbyFacility, 
  AuditLog, 
  AnalyticsSummary, 
  SystemThresholdConfig, 
  EmergencyContact, 
  User 
} from '../types';

const API_BASE_URL = (import.meta as any).env?.VITE_API_URL || 'http://127.0.0.1:8000/api';

export const apiClient = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

// Attach JWT token to requests if available
apiClient.interceptors.request.use((config) => {
  const token = localStorage.getItem('jeevaraksha_token');
  if (token) {
    config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
});

export const api = {
  // Auth
  login: async (email: string, password: string) => {
    const res = await apiClient.post('/auth/login', { email, password });
    return res.data;
  },
  register: async (data: any) => {
    const res = await apiClient.post('/auth/register', data);
    return res.data;
  },
  getProfile: async (): Promise<User> => {
    const res = await apiClient.get('/auth/me');
    return res.data;
  },
  updateProfile: async (data: any): Promise<User> => {
    const res = await apiClient.put('/auth/me', data);
    return res.data;
  },

  // Emergency Contacts
  getContacts: async (): Promise<EmergencyContact[]> => {
    const res = await apiClient.get('/auth/contacts');
    return res.data;
  },
  addContact: async (data: any): Promise<EmergencyContact> => {
    const res = await apiClient.post('/auth/contacts', data);
    return res.data;
  },
  deleteContact: async (contactId: string) => {
    await apiClient.delete(`/auth/contacts/${contactId}`);
  },

  // Incidents
  getIncidents: async (status?: string, severity?: string): Promise<Incident[]> => {
    const params: any = {};
    if (status) params.status = status;
    if (severity) params.severity = severity;
    const res = await apiClient.get('/incidents', { params });
    return res.data;
  },
  getIncidentById: async (id: string): Promise<Incident> => {
    const res = await apiClient.get(`/incidents/${id}`);
    return res.data;
  },
  getKPIs: async (): Promise<IncidentKPIs> => {
    const res = await apiClient.get('/incidents/summary/kpis');
    return res.data;
  },
  updateIncidentStatus: async (
    id: string, 
    status: string, 
    reasoning?: string,
    hospital?: string,
    police?: string
  ): Promise<Incident> => {
    const res = await apiClient.patch(`/incidents/${id}/status`, {
      status,
      reasoning,
      assigned_hospital: hospital,
      assigned_police_unit: police,
    });
    return res.data;
  },

  // AI & Detection
  getBenchmarkScenarios: async (): Promise<BenchmarkScenario[]> => {
    const res = await apiClient.get('/detection/benchmark-scenarios');
    return res.data;
  },
  analyzeBenchmarkScenario: async (scenarioId: string, autoCreateIncident = true) => {
    const res = await apiClient.post(
      `/detection/analyze-benchmark/${scenarioId}?create_incident_record=${autoCreateIncident}`
    );
    return res.data;
  },

  // IoT Sensors
  sendTelemetry: async (data: any) => {
    const res = await apiClient.post('/sensors/telemetry', data);
    return res.data;
  },
  simulateSensorCrash: async (preset: string, lat = 12.9716, lng = 77.5946, loc = 'Bangalore') => {
    const res = await apiClient.post('/sensors/simulate-crash', {
      preset,
      latitude: lat,
      longitude: lng,
      location_name: loc,
    });
    return res.data;
  },
  getRecentTelemetry: async () => {
    const res = await apiClient.get('/sensors/recent');
    return res.data;
  },

  // SOS
  triggerSOS: async (data: { latitude: number; longitude: number; address?: string; medical_notes?: string; blood_group?: string }) => {
    const res = await apiClient.post('/sos/trigger', data);
    return res.data;
  },
  cancelSOS: async (incidentId: string, reason: string) => {
    const res = await apiClient.post('/sos/cancel', {
      sos_incident_id: incidentId,
      cancel_reason: reason,
    });
    return res.data;
  },

  // Facilities
  getNearbyFacilities: async (lat: number, lng: number, radiusKm = 30): Promise<NearbyFacility[]> => {
    const res = await apiClient.get('/facilities/nearby', {
      params: { latitude: lat, longitude: lng, radius_km: radiusKm },
    });
    return res.data;
  },

  // Analytics
  getAnalytics: async (): Promise<AnalyticsSummary> => {
    const res = await apiClient.get('/analytics/summary');
    return res.data;
  },

  // Audit
  getIncidentAudit: async (incidentId: string): Promise<AuditLog[]> => {
    const res = await apiClient.get(`/audit/incident/${incidentId}`);
    return res.data;
  },
  getAllAuditLogs: async (limit = 50): Promise<AuditLog[]> => {
    const res = await apiClient.get('/audit/logs', { params: { limit } });
    return res.data;
  },

  // Config
  getThresholdConfig: async (): Promise<SystemThresholdConfig> => {
    const res = await apiClient.get('/config/thresholds');
    return res.data;
  },
  updateThresholdConfig: async (data: any): Promise<SystemThresholdConfig> => {
    const res = await apiClient.put('/config/thresholds', data);
    return res.data;
  },
};
