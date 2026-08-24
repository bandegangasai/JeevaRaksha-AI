import React from 'react';
import { Incident, NearbyFacility } from '../types';
import { MapPin, Navigation, Hospital, Shield, Flame, AlertCircle } from 'lucide-react';

interface LiveIncidentMapProps {
  incidents: Incident[];
  selectedIncident: Incident | null;
  onSelectIncident: (incident: Incident) => void;
  facilities?: NearbyFacility[];
}

export const LiveIncidentMap: React.FC<LiveIncidentMapProps> = ({
  incidents,
  selectedIncident,
  onSelectIncident,
  facilities = [],
}) => {
  // Center map around Bangalore/incident coordinates
  const centerLat = selectedIncident?.latitude || (incidents[0]?.latitude || 12.9716);
  const centerLng = selectedIncident?.longitude || (incidents[0]?.longitude || 77.5946);

  const getSeverityBadgeColor = (severity: string) => {
    if (severity.includes('Critical') || severity.includes('Level 4')) return 'bg-red-500 border-red-400 text-white';
    if (severity.includes('Severe') || severity.includes('Level 3')) return 'bg-orange-500 border-orange-400 text-white';
    if (severity.includes('Moderate') || severity.includes('Level 2')) return 'bg-amber-500 border-amber-400 text-black';
    return 'bg-blue-500 border-blue-400 text-white';
  };

  const getStatusBadge = (status: string) => {
    switch (status) {
      case 'CONFIRMED':
        return 'bg-red-950 text-red-400 border-red-800';
      case 'RESPONDING':
        return 'bg-amber-950 text-amber-400 border-amber-800 animate-pulse';
      case 'VERIFYING':
        return 'bg-blue-950 text-blue-400 border-blue-800';
      case 'RESOLVED':
        return 'bg-emerald-950 text-emerald-400 border-emerald-800';
      default:
        return 'bg-gray-800 text-gray-300 border-gray-700';
    }
  };

  return (
    <div className="relative w-full h-full min-h-[460px] bg-[#0d131f] rounded-2xl border border-gray-800 overflow-hidden flex flex-col">
      {/* Map Header Bar */}
      <div className="absolute top-3 left-3 right-3 z-10 flex items-center justify-between pointer-events-none">
        <div className="flex items-center gap-2 px-3 py-1.5 rounded-xl bg-gray-950/90 backdrop-blur border border-gray-800 shadow-xl pointer-events-auto">
          <Navigation className="w-4 h-4 text-emerald-400 animate-spin" style={{ animationDuration: '8s' }} />
          <span className="text-xs font-mono font-bold text-gray-200 uppercase">Live Emergency Geo-Radar</span>
          <span className="text-[10px] px-1.5 py-0.2 rounded bg-emerald-950 text-emerald-400 border border-emerald-800">
            {incidents.length} Active Nodes
          </span>
        </div>

        {/* Legend */}
        <div className="hidden sm:flex items-center gap-2 px-3 py-1.5 rounded-xl bg-gray-950/90 backdrop-blur border border-gray-800 shadow-xl text-[11px] font-mono pointer-events-auto">
          <span className="flex items-center gap-1"><span className="w-2 h-2 rounded-full bg-red-500"></span> Critical</span>
          <span className="flex items-center gap-1"><span className="w-2 h-2 rounded-full bg-orange-500"></span> Severe</span>
          <span className="flex items-center gap-1"><span className="w-2 h-2 rounded-full bg-amber-500"></span> Moderate</span>
          <span className="flex items-center gap-1"><span className="w-2 h-2 rounded-full bg-blue-500"></span> Minor</span>
        </div>
      </div>

      {/* Map Visualization Grid / Vector Canvas */}
      <div className="relative flex-1 w-full bg-[#0a0e17] overflow-hidden flex items-center justify-center">
        {/* Ambient Map Grid Background */}
        <div className="absolute inset-0 opacity-20 bg-[radial-gradient(#374151_1px,transparent_1px)] [background-size:24px_24px]"></div>
        
        {/* Concentric Radar Circles */}
        <div className="absolute w-[500px] h-[500px] rounded-full border border-emerald-500/10 pointer-events-none"></div>
        <div className="absolute w-[340px] h-[340px] rounded-full border border-emerald-500/15 pointer-events-none"></div>
        <div className="absolute w-[180px] h-[180px] rounded-full border border-emerald-500/20 pointer-events-none"></div>
        
        {/* Rotating Radar Line */}
        <div className="absolute inset-0 flex items-center justify-center pointer-events-none opacity-40">
          <div className="w-[450px] h-[450px] rounded-full radar-sweep"></div>
        </div>

        {/* Plot Incidents on Coordinates Plane */}
        <div className="relative w-full h-full p-8 flex items-center justify-center">
          {incidents.map((inc, index) => {
            const isSelected = selectedIncident?.id === inc.id;
            // Generate layout spread
            const angle = (index * (360 / Math.max(incidents.length, 1))) * (Math.PI / 180);
            const radius = 110 + (index % 3) * 45;
            const posX = Math.cos(angle) * radius;
            const posY = Math.sin(angle) * radius;

            return (
              <div
                key={inc.id}
                style={{
                  transform: `translate(${posX}px, ${posY}px)`,
                }}
                onClick={() => onSelectIncident(inc)}
                className={`absolute cursor-pointer transition-all duration-300 transform -translate-x-1/2 -translate-y-1/2 group z-20`}
              >
                {/* Pulsing ring for active critical/severe */}
                {inc.severity_code >= 3 && (
                  <span className="absolute -inset-2 rounded-full animate-ping opacity-75 bg-red-500/40"></span>
                )}

                <div
                  className={`relative flex items-center gap-1.5 px-3 py-1.5 rounded-full border shadow-2xl transition-all ${
                    isSelected
                      ? 'scale-110 ring-4 ring-emerald-500/40 border-white ' + getSeverityBadgeColor(inc.severity)
                      : 'hover:scale-105 ' + getSeverityBadgeColor(inc.severity)
                  }`}
                >
                  <MapPin className="w-3.5 h-3.5" />
                  <span className="text-[11px] font-bold tracking-tight whitespace-nowrap">
                    {inc.accident_type.split(' ')[0]} ({Math.round(inc.confidence_score * 100)}%)
                  </span>
                </div>

                {/* Tooltip Card on Hover */}
                <div className="absolute bottom-full left-1/2 -translate-x-1/2 mb-2 w-60 p-3 rounded-xl bg-gray-900/95 backdrop-blur border border-gray-700 shadow-2xl opacity-0 group-hover:opacity-100 transition-opacity pointer-events-none z-30">
                  <div className="flex items-center justify-between gap-2 mb-1.5">
                    <span className={`px-2 py-0.5 rounded text-[9px] font-bold uppercase border ${getStatusBadge(inc.status)}`}>
                      {inc.status}
                    </span>
                    <span className="text-[10px] font-mono text-gray-400">
                      ETA: {inc.response_eta_minutes || 8}m
                    </span>
                  </div>
                  <h4 className="text-xs font-bold text-gray-100 line-clamp-1">{inc.title}</h4>
                  <p className="text-[11px] text-gray-400 mt-1 line-clamp-2">{inc.address}</p>
                  <div className="mt-2 pt-2 border-t border-gray-800 flex items-center justify-between text-[10px] font-mono text-emerald-400">
                    <span>{inc.assigned_hospital?.split('(')[0] || 'Hospital Dispatched'}</span>
                  </div>
                </div>
              </div>
            );
          })}

          {/* Plot Nearby Emergency Facilities */}
          {facilities.slice(0, 4).map((fac, idx) => {
            const angle = (idx * 90 + 45) * (Math.PI / 180);
            const radius = 190;
            const posX = Math.cos(angle) * radius;
            const posY = Math.sin(angle) * radius;

            return (
              <div
                key={fac.id}
                style={{ transform: `translate(${posX}px, ${posY}px)` }}
                className="absolute flex items-center gap-1.5 px-2 py-1 rounded-lg bg-gray-900/80 border border-gray-700 text-[10px] text-gray-300 shadow-lg pointer-events-none"
              >
                {fac.facility_type === 'HOSPITAL' && <Hospital className="w-3 h-3 text-emerald-400" />}
                {fac.facility_type === 'POLICE' && <Shield className="w-3 h-3 text-blue-400" />}
                {fac.facility_type === 'FIRE_STATION' && <Flame className="w-3 h-3 text-amber-400" />}
                <span className="font-medium whitespace-nowrap">{fac.name.split(' ')[0]}</span>
              </div>
            );
          })}
        </div>
      </div>

      {/* Map Bottom Status Bar */}
      <div className="px-4 py-2 bg-gray-950/90 border-t border-gray-800 flex items-center justify-between text-xs text-gray-400 font-mono">
        <div className="flex items-center gap-3">
          <span>LAT: {centerLat.toFixed(4)}° N</span>
          <span>LON: {centerLng.toFixed(4)}° E</span>
        </div>
        <div className="flex items-center gap-2 text-emerald-400">
          <span className="w-2 h-2 rounded-full bg-emerald-500 animate-pulse"></span>
          <span>Connected to Indian Highway Traffic Telemetry</span>
        </div>
      </div>
    </div>
  );
};
