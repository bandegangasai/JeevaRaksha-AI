import React, { useState, useEffect } from 'react';
import { AlertTriangle, X, ShieldAlert, CheckCircle2, PhoneCall, Radio, HeartPulse } from 'lucide-react';
import { api } from '../services/api';

interface EmergencySOSModalProps {
  isOpen: boolean;
  onClose: () => void;
  onSOSTriggered?: () => void;
}

export const EmergencySOSModal: React.FC<EmergencySOSModalProps> = ({
  isOpen,
  onClose,
  onSOSTriggered,
}) => {
  const [countdown, setCountdown] = useState(10);
  const [isDispatched, setIsDispatched] = useState(false);
  const [isCancelled, setIsCancelled] = useState(false);
  const [incidentId, setIncidentId] = useState<string | null>(null);
  const [medicalNotes, setMedicalNotes] = useState('');
  const [bloodGroup, setBloodGroup] = useState('O+');

  useEffect(() => {
    let timer: any = null;
    if (isOpen && countdown > 0 && !isDispatched && !isCancelled) {
      timer = setInterval(() => {
        setCountdown((prev) => prev - 1);
      }, 1000);
    } else if (countdown === 0 && !isDispatched && !isCancelled) {
      handleFinalizeSOS();
    }
    return () => clearInterval(timer);
  }, [isOpen, countdown, isDispatched, isCancelled]);

  const handleFinalizeSOS = async () => {
    try {
      const res = await api.triggerSOS({
        latitude: 12.9716,
        longitude: 77.5946,
        address: 'Live Location — MG Road / Brigade Road, Bengaluru',
        medical_notes: medicalNotes,
        blood_group: bloodGroup,
      });
      setIncidentId(res.incident_id);
      setIsDispatched(true);
      onSOSTriggered?.();
    } catch (e: any) {
      alert(e.response?.data?.detail || 'SOS failed. Please call 112 directly.');
    }
  };

  const handleCancelSOS = async () => {
    if (incidentId) {
      try {
        await api.cancelSOS(incidentId, 'Citizen pressed cancel button on mobile interface.');
      } catch (e) {
        console.error(e);
      }
    }
    setIsCancelled(true);
    setTimeout(() => {
      onClose();
      // Reset
      setCountdown(10);
      setIsDispatched(false);
      setIsCancelled(false);
      setIncidentId(null);
    }, 1200);
  };

  if (!isOpen) return null;

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-black/85 backdrop-blur-md animate-fadeIn">
      <div className="relative w-full max-w-md bg-gray-900 border-2 border-red-600/80 rounded-3xl p-6 shadow-2xl text-center overflow-hidden">
        {/* Pulsing Alert Ring */}
        <div className="absolute -top-24 -left-24 w-48 h-48 rounded-full bg-red-600/20 animate-ping"></div>

        {!isDispatched && !isCancelled ? (
          <div>
            <div className="mx-auto w-16 h-16 rounded-2xl bg-red-950 border border-red-700 flex items-center justify-center text-red-500 mb-4 shadow-lg shadow-red-600/40 animate-pulse">
              <AlertTriangle className="w-9 h-9" />
            </div>

            <h2 className="text-xl font-black uppercase text-white tracking-wide">
              Emergency SOS Activation
            </h2>
            <p className="text-xs text-gray-300 mt-1">
              Dispatching nearest trauma units & alerting emergency contacts in:
            </p>

            {/* Countdown Display */}
            <div className="my-6">
              <span className="text-6xl font-black font-mono text-red-500 tracking-tighter">
                {countdown}s
              </span>
              <p className="text-[11px] text-gray-400 mt-1 uppercase tracking-widest font-mono">
                Auto-Dispatch Countdown
              </p>
            </div>

            {/* Medical Info Preview */}
            <div className="p-3 rounded-xl bg-gray-950 border border-gray-800 text-left mb-6 text-xs space-y-2">
              <div className="flex items-center justify-between text-gray-300">
                <span className="flex items-center gap-1.5 text-gray-400">
                  <HeartPulse className="w-3.5 h-3.5 text-rose-400" /> Blood Group
                </span>
                <select
                  value={bloodGroup}
                  onChange={(e) => setBloodGroup(e.target.value)}
                  className="bg-gray-800 border border-gray-700 rounded px-2 py-0.5 text-xs text-white"
                >
                  <option>O+</option>
                  <option>O-</option>
                  <option>A+</option>
                  <option>A-</option>
                  <option>B+</option>
                  <option>B-</option>
                  <option>AB+</option>
                  <option>AB-</option>
                </select>
              </div>
              <div className="text-gray-400">
                <span>GPS Location: </span>
                <span className="text-gray-200 font-mono">12.9716° N, 77.5946° E</span>
              </div>
            </div>

            {/* Actions */}
            <div className="space-y-2">
              <button
                onClick={handleFinalizeSOS}
                className="w-full py-3 rounded-xl bg-gradient-to-r from-red-600 to-rose-600 hover:from-red-500 hover:to-rose-500 text-white font-bold text-sm shadow-xl shadow-red-600/30 transition active:scale-95"
              >
                DISPATCH EMERGENCY NOW
              </button>
              <button
                onClick={handleCancelSOS}
                className="w-full py-2.5 rounded-xl bg-gray-800 hover:bg-gray-700 text-gray-300 font-semibold text-xs border border-gray-700 transition"
              >
                Cancel / False Alarm
              </button>
            </div>
          </div>
        ) : isDispatched ? (
          <div className="py-6">
            <div className="mx-auto w-16 h-16 rounded-2xl bg-emerald-950 border border-emerald-600 flex items-center justify-center text-emerald-400 mb-4 shadow-lg shadow-emerald-600/30">
              <CheckCircle2 className="w-9 h-9" />
            </div>
            <h3 className="text-lg font-bold text-white">Emergency Units Dispatched</h3>
            <p className="text-xs text-gray-300 mt-2 leading-relaxed">
              Your GPS coordinates and emergency profile have been transmitted to the nearest Trauma Center (Victoria Hospital) and your registered emergency contacts have been notified via SMS.
            </p>
            <div className="my-4 p-3 rounded-xl bg-gray-950 border border-gray-800 text-xs text-emerald-400 font-mono">
              Emergency Reference: #{incidentId?.slice(0, 8)}
            </div>
            <div className="flex gap-2">
              <button
                onClick={handleCancelSOS}
                className="flex-1 py-2 rounded-lg bg-gray-800 hover:bg-gray-700 text-gray-300 text-xs font-semibold"
              >
                Cancel SOS
              </button>
              <button
                onClick={onClose}
                className="flex-1 py-2 rounded-lg bg-emerald-600 hover:bg-emerald-500 text-white text-xs font-bold"
              >
                Done
              </button>
            </div>
          </div>
        ) : (
          <div className="py-6">
            <h3 className="text-base font-bold text-gray-200">SOS Cancelled</h3>
            <p className="text-xs text-gray-400 mt-1">Stand-down event logged to audit trail.</p>
          </div>
        )}
      </div>
    </div>
  );
};
