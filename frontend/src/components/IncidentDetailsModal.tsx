import React, { useState, useEffect } from 'react';
import { 
  X, 
  MapPin, 
  Clock, 
  Camera, 
  Activity, 
  ShieldCheck, 
  Send, 
  CheckCircle, 
  AlertTriangle, 
  Hospital, 
  Shield, 
  History, 
  Truck,
  FileText
} from 'lucide-react';
import { Incident, AuditLog, ExplainabilitySignal } from '../types';
import { ExplainabilityBadge } from './ExplainabilityBadge';
import { api } from '../services/api';

interface IncidentDetailsModalProps {
  incident: Incident | null;
  onClose: () => void;
  onStatusUpdated: () => void;
}

export const IncidentDetailsModal: React.FC<IncidentDetailsModalProps> = ({
  incident,
  onClose,
  onStatusUpdated,
}) => {
  const [auditLogs, setAuditLogs] = useState<AuditLog[]>([]);
  const [isUpdating, setIsUpdating] = useState(false);
  const [reasoningInput, setReasoningInput] = useState('');
  const [selectedStatus, setSelectedStatus] = useState<string>('RESPONDING');

  useEffect(() => {
    if (incident) {
      api.getIncidentAudit(incident.id).then(setAuditLogs).catch(console.error);
      setReasoningInput('');
    }
  }, [incident?.id]);

  if (!incident) return null;

  let parsedSignals: ExplainabilitySignal[] = [];
  try {
    if (incident.explainability_signals) {
      parsedSignals = JSON.parse(incident.explainability_signals);
    }
  } catch (e) {
    parsedSignals = [];
  }

  const handleUpdateStatus = async (statusToSet: string) => {
    setIsUpdating(true);
    try {
      await api.updateIncidentStatus(
        incident.id,
        statusToSet,
        reasoningInput || `Status updated to ${statusToSet} via Emergency Operations Command Center.`
      );
      // Refresh audit logs
      const updatedLogs = await api.getIncidentAudit(incident.id);
      setAuditLogs(updatedLogs);
      setReasoningInput('');
      onStatusUpdated();
    } catch (err: any) {
      alert(err.response?.data?.detail || 'Failed to update status');
    } finally {
      setIsUpdating(false);
    }
  };

  const getSeverityBadgeClass = (severity: string) => {
    if (severity.includes('Critical') || severity.includes('Level 4')) return 'bg-red-950 text-red-400 border-red-800';
    if (severity.includes('Severe') || severity.includes('Level 3')) return 'bg-orange-950 text-orange-400 border-orange-800';
    if (severity.includes('Moderate') || severity.includes('Level 2')) return 'bg-amber-950 text-amber-400 border-amber-800';
    return 'bg-blue-950 text-blue-400 border-blue-800';
  };

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center p-4 sm:p-6 bg-black/80 backdrop-blur-sm animate-fadeIn">
      <div className="relative w-full max-w-4xl max-h-[90vh] bg-gray-900 border border-gray-800 rounded-2xl shadow-2xl flex flex-col overflow-hidden">
        {/* Modal Header */}
        <div className="flex items-center justify-between px-6 py-4 bg-gray-950/90 border-b border-gray-800">
          <div className="flex items-center gap-3">
            <div className="p-2 rounded-xl bg-red-950/60 border border-red-800 text-red-400">
              <AlertTriangle className="w-5 h-5 animate-pulse" />
            </div>
            <div>
              <div className="flex items-center gap-2">
                <h3 className="text-base font-bold text-gray-100">{incident.title}</h3>
                <span className={`px-2 py-0.5 rounded-full text-[10px] font-bold uppercase border ${getSeverityBadgeClass(incident.severity)}`}>
                  {incident.severity}
                </span>
                <span className="px-2 py-0.5 rounded text-[10px] font-mono bg-gray-800 text-gray-300 border border-gray-700">
                  {incident.status}
                </span>
              </div>
              <p className="text-xs text-gray-400 font-mono mt-0.5">Incident Reference: #{incident.id}</p>
            </div>
          </div>

          <button
            onClick={onClose}
            className="p-1.5 rounded-lg text-gray-400 hover:text-gray-200 hover:bg-gray-800 transition"
          >
            <X className="w-5 h-5" />
          </button>
        </div>

        {/* Modal Body */}
        <div className="flex-1 overflow-y-auto p-6 space-y-6">
          {/* Top Key Metadata Grid */}
          <div className="grid grid-cols-2 sm:grid-cols-4 gap-3">
            <div className="p-3 rounded-xl bg-gray-950/60 border border-gray-800">
              <span className="text-[11px] text-gray-400 flex items-center gap-1">
                <MapPin className="w-3 h-3 text-emerald-400" /> Location
              </span>
              <p className="text-xs font-semibold text-gray-200 mt-1 line-clamp-1">{incident.address}</p>
            </div>
            <div className="p-3 rounded-xl bg-gray-950/60 border border-gray-800">
              <span className="text-[11px] text-gray-400 flex items-center gap-1">
                <Clock className="w-3 h-3 text-blue-400" /> Timestamp
              </span>
              <p className="text-xs font-semibold text-gray-200 mt-1">
                {new Date(incident.timestamp).toLocaleTimeString()}
              </p>
            </div>
            <div className="p-3 rounded-xl bg-gray-950/60 border border-gray-800">
              <span className="text-[11px] text-gray-400 flex items-center gap-1">
                <Camera className="w-3 h-3 text-amber-400" /> Source Stream
              </span>
              <p className="text-xs font-semibold text-gray-200 mt-1">{incident.camera_id || 'CCTV-STREAM'}</p>
            </div>
            <div className="p-3 rounded-xl bg-gray-950/60 border border-gray-800">
              <span className="text-[11px] text-gray-400 flex items-center gap-1">
                <Activity className="w-3 h-3 text-purple-400" /> AI Confidence
              </span>
              <p className="text-xs font-semibold text-emerald-400 font-mono mt-1">
                {(incident.confidence_score * 100).toFixed(1)}%
              </p>
            </div>
          </div>

          {/* Explainability Section */}
          <ExplainabilityBadge
            signals={parsedSignals}
            summary={incident.explainability_summary}
            confidencePercent={Math.round(incident.confidence_score * 100)}
          />

          {/* Emergency Response & Dispatch Allocation */}
          <div className="p-4 rounded-xl bg-gray-950/80 border border-gray-800">
            <h4 className="text-xs font-bold uppercase tracking-wider text-gray-200 mb-3 flex items-center gap-2">
              <Hospital className="w-4 h-4 text-emerald-400" />
              Emergency Response & First Responder Routing
            </h4>

            <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
              <div className="p-3 rounded-lg bg-gray-900 border border-gray-800 flex items-start gap-3">
                <div className="p-2 rounded-lg bg-emerald-950 border border-emerald-800 text-emerald-400">
                  <Hospital className="w-5 h-5" />
                </div>
                <div>
                  <span className="text-[11px] font-bold text-gray-400 uppercase">Assigned Trauma Center</span>
                  <p className="text-xs font-semibold text-gray-200 mt-0.5">{incident.assigned_hospital || 'Victoria Hospital Trauma Wing'}</p>
                  <span className="inline-block mt-1 text-[10px] font-mono text-emerald-400">ETA: {incident.response_eta_minutes || 6} mins</span>
                </div>
              </div>

              <div className="p-3 rounded-lg bg-gray-900 border border-gray-800 flex items-start gap-3">
                <div className="p-2 rounded-lg bg-blue-950 border border-blue-800 text-blue-400">
                  <Shield className="w-5 h-5" />
                </div>
                <div>
                  <span className="text-[11px] font-bold text-gray-400 uppercase">Assigned Traffic Police Unit</span>
                  <p className="text-xs font-semibold text-gray-200 mt-0.5">{incident.assigned_police_unit || 'BTP Interceptor Command'}</p>
                  <span className="inline-block mt-1 text-[10px] font-mono text-blue-400">Status: En Route / Siren Active</span>
                </div>
              </div>
            </div>
          </div>

          {/* Operator Action Workbench */}
          <div className="p-4 rounded-xl bg-gray-950/80 border border-gray-800">
            <h4 className="text-xs font-bold uppercase tracking-wider text-gray-200 mb-3 flex items-center gap-2">
              <CheckCircle className="w-4 h-4 text-emerald-400" />
              Operator Lifecycle Controls
            </h4>

            <div className="space-y-3">
              <div className="flex flex-wrap gap-2">
                {['CONFIRMED', 'RESPONDING', 'RESOLVED', 'FALSE_ALARM'].map((st) => (
                  <button
                    key={st}
                    onClick={() => handleUpdateStatus(st)}
                    disabled={isUpdating || incident.status === st}
                    className={`px-3 py-1.5 rounded-lg text-xs font-bold transition ${
                      incident.status === st
                        ? 'bg-gray-800 text-gray-500 cursor-not-allowed border border-gray-700'
                        : st === 'CONFIRMED'
                        ? 'bg-red-600 hover:bg-red-500 text-white'
                        : st === 'RESPONDING'
                        ? 'bg-amber-600 hover:bg-amber-500 text-white'
                        : st === 'RESOLVED'
                        ? 'bg-emerald-600 hover:bg-emerald-500 text-white'
                        : 'bg-gray-800 hover:bg-gray-700 text-gray-300 border border-gray-700'
                    }`}
                  >
                    Transition to {st}
                  </button>
                ))}
              </div>

              <div className="flex gap-2">
                <input
                  type="text"
                  placeholder="Enter operator rationale or dispatch notes (e.g. Ambulance unit 04 on scene)..."
                  value={reasoningInput}
                  onChange={(e) => setReasoningInput(e.target.value)}
                  className="flex-1 px-3 py-2 rounded-lg bg-gray-900 border border-gray-700 text-xs text-gray-100 placeholder-gray-500 focus:outline-none focus:border-emerald-500"
                />
              </div>
            </div>
          </div>

          {/* Immutable Audit Timeline */}
          <div className="p-4 rounded-xl bg-gray-950/80 border border-gray-800">
            <h4 className="text-xs font-bold uppercase tracking-wider text-gray-200 mb-3 flex items-center gap-2">
              <History className="w-4 h-4 text-gray-400" />
              Forensic Audit Trail ({auditLogs.length} Events Logged)
            </h4>

            <div className="space-y-3">
              {auditLogs.map((log) => (
                <div key={log.id} className="relative pl-6 pb-2 border-l border-gray-800 last:border-l-0 text-xs">
                  <span className="absolute -left-1.5 top-0.5 w-3 h-3 rounded-full bg-emerald-500/20 border border-emerald-500"></span>
                  <div className="flex items-center justify-between">
                    <span className="font-bold text-gray-200">{log.action}</span>
                    <span className="font-mono text-[10px] text-gray-500">
                      {new Date(log.timestamp).toLocaleTimeString()}
                    </span>
                  </div>
                  <p className="text-gray-400 mt-0.5">{log.reasoning || 'State updated.'}</p>
                  <span className="text-[10px] text-gray-500 font-mono">By: {log.user_email} ({log.user_role})</span>
                </div>
              ))}
            </div>
          </div>
        </div>

        {/* Modal Footer */}
        <div className="px-6 py-3 bg-gray-950 border-t border-gray-800 flex items-center justify-between text-xs text-gray-500">
          <span>JeevaRaksha AI Safety Compliance Record</span>
          <button
            onClick={onClose}
            className="px-4 py-1.5 rounded-lg bg-gray-800 hover:bg-gray-700 text-gray-200 text-xs font-semibold"
          >
            Close
          </button>
        </div>
      </div>
    </div>
  );
};
