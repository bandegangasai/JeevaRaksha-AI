import React, { useState, useEffect } from 'react';
import { 
  Activity, 
  AlertTriangle, 
  CheckCircle2, 
  Clock, 
  MapPin, 
  Search, 
  Filter, 
  RefreshCw, 
  ShieldCheck, 
  Sliders, 
  Radio, 
  PhoneCall, 
  Eye,
  Hospital
} from 'lucide-react';
import { Incident, IncidentKPIs, NearbyFacility } from '../types';
import { LiveIncidentMap } from '../components/LiveIncidentMap';
import { IncidentDetailsModal } from '../components/IncidentDetailsModal';
import { api } from '../services/api';

interface DashboardPageProps {
  onNavigateToStudio: () => void;
  onOpenSOS: () => void;
}

export const DashboardPage: React.FC<DashboardPageProps> = ({
  onNavigateToStudio,
  onOpenSOS,
}) => {
  const [incidents, setIncidents] = useState<Incident[]>([]);
  const [kpis, setKpis] = useState<IncidentKPIs | null>(null);
  const [facilities, setFacilities] = useState<NearbyFacility[]>([]);
  const [selectedIncident, setSelectedIncident] = useState<Incident | null>(null);
  const [statusFilter, setStatusFilter] = useState<string>('');
  const [severityFilter, setSeverityFilter] = useState<string>('');
  const [searchQuery, setSearchQuery] = useState<string>('');
  const [isLoading, setIsLoading] = useState<boolean>(true);

  const fetchDashboardData = async () => {
    setIsLoading(true);
    try {
      const [incData, kpiData, facData] = await Promise.all([
        api.getIncidents(statusFilter || undefined, severityFilter || undefined),
        api.getKPIs(),
        api.getNearbyFacilities(12.9716, 77.5946, 30),
      ]);
      setIncidents(incData);
      setKpis(kpiData);
      setFacilities(facData);
    } catch (err) {
      console.error('Error loading dashboard data:', err);
    } finally {
      setIsLoading(false);
    }
  };

  useEffect(() => {
    fetchDashboardData();
    const interval = setInterval(fetchDashboardData, 8000); // Polling every 8s
    return () => clearInterval(interval);
  }, [statusFilter, severityFilter]);

  const filteredIncidents = incidents.filter((inc) => {
    if (!searchQuery) return true;
    const q = searchQuery.toLowerCase();
    return (
      inc.title.toLowerCase().includes(q) ||
      inc.address.toLowerCase().includes(q) ||
      inc.accident_type.toLowerCase().includes(q) ||
      inc.id.toLowerCase().includes(q)
    );
  });

  const getSeverityBadgeClass = (severity: string) => {
    if (severity.includes('Critical') || severity.includes('Level 4')) return 'bg-red-950 text-red-400 border-red-800';
    if (severity.includes('Severe') || severity.includes('Level 3')) return 'bg-orange-950 text-orange-400 border-orange-800';
    if (severity.includes('Moderate') || severity.includes('Level 2')) return 'bg-amber-950 text-amber-400 border-amber-800';
    return 'bg-blue-950 text-blue-400 border-blue-800';
  };

  const getStatusBadgeClass = (status: string) => {
    switch (status) {
      case 'CONFIRMED':
        return 'bg-red-950 text-red-300 border-red-700 font-bold animate-pulse';
      case 'RESPONDING':
        return 'bg-amber-950 text-amber-300 border-amber-700 font-bold';
      case 'VERIFYING':
        return 'bg-blue-950 text-blue-300 border-blue-700';
      case 'RESOLVED':
        return 'bg-emerald-950 text-emerald-300 border-emerald-700';
      case 'FALSE_ALARM':
        return 'bg-gray-800 text-gray-400 border-gray-700';
      default:
        return 'bg-gray-800 text-gray-300 border-gray-700';
    }
  };

  return (
    <div className="space-y-6 pb-16">
      {/* TOP COMMAND KPI CARDS */}
      <div className="grid grid-cols-2 lg:grid-cols-4 gap-4">
        <div className="p-4 rounded-2xl bg-gray-900/90 border border-gray-800 shadow-xl flex items-center justify-between">
          <div>
            <span className="text-[11px] font-mono text-gray-400 uppercase tracking-wider">Active Emergencies</span>
            <div className="flex items-baseline gap-2 mt-1">
              <span className="text-2xl sm:text-3xl font-black font-mono text-red-500">
                {kpis?.active_incidents || 0}
              </span>
              <span className="text-[10px] text-red-400 font-bold uppercase animate-pulse">Live</span>
            </div>
          </div>
          <div className="p-3 rounded-xl bg-red-950/60 border border-red-800 text-red-400">
            <AlertTriangle className="w-5 h-5" />
          </div>
        </div>

        <div className="p-4 rounded-2xl bg-gray-900/90 border border-gray-800 shadow-xl flex items-center justify-between">
          <div>
            <span className="text-[11px] font-mono text-gray-400 uppercase tracking-wider">Confirmed Incidents</span>
            <div className="flex items-baseline gap-2 mt-1">
              <span className="text-2xl sm:text-3xl font-black font-mono text-amber-400">
                {kpis?.confirmed_incidents || 0}
              </span>
              <span className="text-[10px] text-gray-400">Dispatch Queue</span>
            </div>
          </div>
          <div className="p-3 rounded-xl bg-amber-950/60 border border-amber-800 text-amber-400">
            <Clock className="w-5 h-5" />
          </div>
        </div>

        <div className="p-4 rounded-2xl bg-gray-900/90 border border-gray-800 shadow-xl flex items-center justify-between">
          <div>
            <span className="text-[11px] font-mono text-gray-400 uppercase tracking-wider">Avg Response SLA</span>
            <div className="flex items-baseline gap-2 mt-1">
              <span className="text-2xl sm:text-3xl font-black font-mono text-emerald-400">
                {kpis?.average_response_time_minutes || 6.4}m
              </span>
              <span className="text-[10px] text-emerald-400 font-medium">Under SLA</span>
            </div>
          </div>
          <div className="p-3 rounded-xl bg-emerald-950/60 border border-emerald-800 text-emerald-400">
            <Hospital className="w-5 h-5" />
          </div>
        </div>

        <div className="p-4 rounded-2xl bg-gray-900/90 border border-gray-800 shadow-xl flex items-center justify-between">
          <div>
            <span className="text-[11px] font-mono text-gray-400 uppercase tracking-wider">False Alarms Filtered</span>
            <div className="flex items-baseline gap-2 mt-1">
              <span className="text-2xl sm:text-3xl font-black font-mono text-cyan-400">
                {kpis?.false_alarms_suppressed || 0}
              </span>
              <span className="text-[10px] text-cyan-400 font-medium">94.2% Rate</span>
            </div>
          </div>
          <div className="p-3 rounded-xl bg-cyan-950/60 border border-cyan-800 text-cyan-400">
            <ShieldCheck className="w-5 h-5" />
          </div>
        </div>
      </div>

      {/* MAIN COMMAND SECTION (Map + Incident Live Feed) */}
      <div className="grid grid-cols-1 lg:grid-cols-12 gap-6">
        {/* Left Column: Live Radar Map */}
        <div className="lg:col-span-7 h-[540px] flex flex-col">
          <LiveIncidentMap
            incidents={incidents}
            selectedIncident={selectedIncident}
            onSelectIncident={(inc) => setSelectedIncident(inc)}
            facilities={facilities}
          />
        </div>

        {/* Right Column: Active Incident Triage Feed */}
        <div className="lg:col-span-5 flex flex-col bg-gray-900/90 border border-gray-800 rounded-2xl p-4 shadow-xl h-[540px]">
          {/* Controls Bar */}
          <div className="space-y-3 pb-3 border-b border-gray-800">
            <div className="flex items-center justify-between">
              <div className="flex items-center gap-2">
                <Activity className="w-4 h-4 text-emerald-400" />
                <h3 className="text-sm font-bold text-gray-100 uppercase tracking-wider">Live Incident Feed</h3>
              </div>
              <button
                onClick={fetchDashboardData}
                className="p-1 rounded-lg text-gray-400 hover:text-gray-200 hover:bg-gray-800 transition"
                title="Refresh Feed"
              >
                <RefreshCw className={`w-4 h-4 ${isLoading ? 'animate-spin' : ''}`} />
              </button>
            </div>

            {/* Search Input */}
            <div className="relative">
              <Search className="absolute left-3 top-2.5 w-3.5 h-3.5 text-gray-500" />
              <input
                type="text"
                placeholder="Search by address, vehicle type or ID..."
                value={searchQuery}
                onChange={(e) => setSearchQuery(e.target.value)}
                className="w-full pl-9 pr-3 py-1.5 rounded-xl bg-gray-950 border border-gray-800 text-xs text-gray-200 placeholder-gray-500 focus:outline-none focus:border-emerald-500"
              />
            </div>

            {/* Filter Pills */}
            <div className="flex items-center gap-2 overflow-x-auto no-scrollbar text-[11px]">
              <span className="text-gray-500 flex items-center gap-1"><Filter className="w-3 h-3" /> Status:</span>
              {['', 'CONFIRMED', 'RESPONDING', 'VERIFYING', 'RESOLVED'].map((st) => (
                <button
                  key={st}
                  onClick={() => setStatusFilter(st)}
                  className={`px-2 py-0.5 rounded-lg whitespace-nowrap transition ${
                    statusFilter === st
                      ? 'bg-emerald-950 text-emerald-300 border border-emerald-700 font-semibold'
                      : 'bg-gray-800 text-gray-400 hover:bg-gray-700'
                  }`}
                >
                  {st || 'All'}
                </button>
              ))}
            </div>
          </div>

          {/* Incident Scroll List */}
          <div className="flex-1 overflow-y-auto space-y-2.5 pt-3 pr-1">
            {filteredIncidents.length === 0 ? (
              <div className="h-full flex flex-col items-center justify-center text-center p-6 text-gray-500">
                <CheckCircle2 className="w-8 h-8 text-gray-600 mb-2" />
                <p className="text-xs font-semibold text-gray-400">No active incidents matching criteria</p>
                <p className="text-[11px] text-gray-600 mt-1">Run an AI benchmark scenario to inject test events.</p>
                <button
                  onClick={onNavigateToStudio}
                  className="mt-3 px-3 py-1.5 rounded-lg bg-gray-800 hover:bg-gray-700 text-emerald-400 text-xs font-medium border border-gray-700"
                >
                  Launch Video Studio
                </button>
              </div>
            ) : (
              filteredIncidents.map((inc) => (
                <div
                  key={inc.id}
                  onClick={() => setSelectedIncident(inc)}
                  className={`p-3 rounded-xl border transition-all cursor-pointer ${
                    selectedIncident?.id === inc.id
                      ? 'bg-gray-800 border-emerald-500 shadow-lg'
                      : 'bg-gray-950/70 border-gray-800 hover:border-gray-700 hover:bg-gray-950'
                  }`}
                >
                  <div className="flex items-center justify-between gap-2">
                    <span className={`px-2 py-0.5 rounded text-[10px] uppercase font-bold border ${getSeverityBadgeClass(inc.severity)}`}>
                      {inc.severity.split('—')[0]}
                    </span>
                    <span className={`px-2 py-0.5 rounded text-[10px] uppercase font-mono border ${getStatusBadgeClass(inc.status)}`}>
                      {inc.status}
                    </span>
                    <span className="text-[10px] font-mono text-gray-500 ml-auto">
                      {new Date(inc.timestamp).toLocaleTimeString()}
                    </span>
                  </div>

                  <h4 className="text-xs font-bold text-gray-200 mt-2 line-clamp-1">{inc.title}</h4>
                  <p className="text-[11px] text-gray-400 mt-0.5 flex items-center gap-1 line-clamp-1">
                    <MapPin className="w-3 h-3 text-emerald-400 shrink-0" />
                    {inc.address}
                  </p>

                  <div className="mt-2 pt-2 border-t border-gray-800/80 flex items-center justify-between text-[10px] font-mono">
                    <span className="text-gray-400">Confidence: <span className="text-emerald-400 font-bold">{(inc.confidence_score * 100).toFixed(0)}%</span></span>
                    <span className="text-gray-400">ETA: <span className="text-gray-200">{inc.response_eta_minutes || 8}m</span></span>
                  </div>
                </div>
              ))
            )}
          </div>
        </div>
      </div>

      {/* Incident Details Drawer/Modal */}
      {selectedIncident && (
        <IncidentDetailsModal
          incident={selectedIncident}
          onClose={() => setSelectedIncident(null)}
          onStatusUpdated={() => {
            fetchDashboardData();
          }}
        />
      )}
    </div>
  );
};
