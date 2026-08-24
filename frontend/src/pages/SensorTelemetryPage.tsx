import React, { useState, useEffect } from 'react';
import { 
  Radio, 
  Activity, 
  Zap, 
  Gauge, 
  Send, 
  AlertTriangle, 
  CheckCircle2, 
  Smartphone, 
  Car,
  Compass
} from 'lucide-react';
import { api } from '../services/api';

interface SensorTelemetryPageProps {
  onIncidentCreated?: () => void;
}

export const SensorTelemetryPage: React.FC<SensorTelemetryPageProps> = ({ onIncidentCreated }) => {
  const [deviceId, setDeviceId] = useState('OBD-IN-KA01-9921');
  const [preset, setPreset] = useState('HIGH_G_ROLLOVER');
  const [locationName, setLocationName] = useState('Mumbai-Pune Expressway (Bhor Ghat)');
  const [lat, setLat] = useState(18.7562);
  const [lng, setLng] = useState(73.3744);
  const [isSending, setIsSending] = useState(false);
  const [simulationResult, setSimulationResult] = useState<any>(null);
  const [recentLogs, setRecentLogs] = useState<any[]>([]);

  const fetchRecentLogs = () => {
    api.getRecentTelemetry().then(setRecentLogs).catch(console.error);
  };

  useEffect(() => {
    fetchRecentLogs();
  }, []);

  const handleSimulateCrash = async () => {
    setIsSending(true);
    try {
      const res = await api.simulateSensorCrash(preset, lat, lng, locationName);
      setSimulationResult(res);
      fetchRecentLogs();
      if (res.incident_triggered) {
        onIncidentCreated?.();
      }
    } catch (err: any) {
      alert(err.response?.data?.detail || 'Sensor simulation failed');
    } finally {
      setIsSending(false);
    }
  };

  return (
    <div className="space-y-6 pb-16">
      {/* Telemetry Header */}
      <div className="p-6 rounded-2xl bg-gray-900 border border-gray-800 shadow-xl flex flex-col md:flex-row items-start md:items-center justify-between gap-4">
        <div>
          <div className="flex items-center gap-2">
            <Radio className="w-5 h-5 text-emerald-400" />
            <h2 className="text-xl font-bold text-white">IoT Sensor & Telemetry Integration Console</h2>
          </div>
          <p className="text-xs text-gray-400 mt-1">
            Simulate vehicle OBD-II telematics, 3-axis accelerometer g-forces, gyroscope roll rates, and crash triggers.
          </p>
        </div>

        <button
          onClick={handleSimulateCrash}
          disabled={isSending}
          className="flex items-center gap-2 px-5 py-2.5 rounded-xl bg-gradient-to-r from-emerald-600 to-teal-500 hover:from-emerald-500 hover:to-teal-400 text-white text-xs font-bold shadow-lg shadow-emerald-500/25 transition active:scale-95 disabled:opacity-50"
        >
          <Send className={`w-4 h-4 ${isSending ? 'animate-spin' : ''}`} />
          <span>{isSending ? 'Injecting Stream...' : 'Broadcast Telemetry Payload'}</span>
        </button>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-12 gap-6">
        {/* Left Column: Preset Configuration */}
        <div className="lg:col-span-5 space-y-6">
          <div className="p-6 rounded-2xl bg-gray-900 border border-gray-800 shadow-xl space-y-4">
            <h3 className="text-xs font-bold uppercase tracking-wider text-gray-300 pb-2 border-b border-gray-800">
              Simulation Hardware Presets
            </h3>

            <div className="space-y-2">
              {[
                { id: 'HIGH_G_ROLLOVER', label: 'High-G Rollover & Airbag Deploy (~8.0g)', desc: 'Severe multi-axis impact, 210°/s roll rate, speed drop to 0 km/h', severity: 'Critical' },
                { id: 'MODERATE_IMPACT', label: 'Moderate Vehicle Collision (~3.9g)', desc: 'Side barrier impact, 30°/s angular yaw, speed drop from 50 to 8 km/h', severity: 'Severe' },
                { id: 'HARD_BRAKING', label: 'Hard Emergency Braking (~1.28g)', desc: 'Amber traffic light stop, stable gyroscope, zero impact switch', severity: 'Normal' },
                { id: 'NORMAL_CRUISING', label: 'Normal Highway Cruising (0.05g)', desc: 'Smooth cruising at 55 km/h, nominal telemetry baseline', severity: 'Normal' },
              ].map((p) => (
                <div
                  key={p.id}
                  onClick={() => setPreset(p.id)}
                  className={`p-3 rounded-xl border transition cursor-pointer ${
                    preset === p.id
                      ? 'bg-gray-800 border-emerald-500 shadow-md'
                      : 'bg-gray-950/70 border-gray-800 hover:border-gray-700'
                  }`}
                >
                  <div className="flex items-center justify-between">
                    <span className="text-xs font-bold text-gray-200">{p.label}</span>
                    <span className={`text-[9px] px-1.5 py-0.2 rounded font-bold uppercase ${
                      p.severity === 'Critical' ? 'bg-red-950 text-red-400 border border-red-800' :
                      p.severity === 'Severe' ? 'bg-orange-950 text-orange-400 border border-orange-800' :
                      'bg-emerald-950 text-emerald-400 border border-emerald-800'
                    }`}>
                      {p.severity}
                    </span>
                  </div>
                  <p className="text-[11px] text-gray-400 mt-1">{p.desc}</p>
                </div>
              ))}
            </div>

            {/* Custom Location Inputs */}
            <div className="pt-2 border-t border-gray-800 space-y-3">
              <div>
                <label className="block text-xs font-semibold text-gray-400 mb-1">Hardware Device ID</label>
                <input
                  type="text"
                  value={deviceId}
                  onChange={(e) => setDeviceId(e.target.value)}
                  className="w-full px-3 py-1.5 rounded-lg bg-gray-950 border border-gray-800 text-xs text-white"
                />
              </div>
              <div>
                <label className="block text-xs font-semibold text-gray-400 mb-1">Location Landmark</label>
                <input
                  type="text"
                  value={locationName}
                  onChange={(e) => setLocationName(e.target.value)}
                  className="w-full px-3 py-1.5 rounded-lg bg-gray-950 border border-gray-800 text-xs text-white"
                />
              </div>
            </div>
          </div>
        </div>

        {/* Right Column: Live Telemetry HUD & Result */}
        <div className="lg:col-span-7 space-y-6">
          {/* Simulated Gauge HUD */}
          <div className="grid grid-cols-1 sm:grid-cols-3 gap-4">
            <div className="p-4 rounded-2xl bg-gray-900 border border-gray-800 text-center">
              <span className="text-[11px] font-mono text-gray-400 uppercase">Impact G-Force</span>
              <div className="my-2">
                <span className="text-3xl font-black font-mono text-rose-400">
                  {preset === 'HIGH_G_ROLLOVER' ? '8.02g' : preset === 'MODERATE_IMPACT' ? '3.91g' : preset === 'HARD_BRAKING' ? '1.28g' : '0.05g'}
                </span>
              </div>
              <span className="text-[10px] text-gray-500 font-mono">3-Axis Resultant Force</span>
            </div>

            <div className="p-4 rounded-2xl bg-gray-900 border border-gray-800 text-center">
              <span className="text-[11px] font-mono text-gray-400 uppercase">Gyroscope Roll Rate</span>
              <div className="my-2">
                <span className="text-3xl font-black font-mono text-amber-400">
                  {preset === 'HIGH_G_ROLLOVER' ? '210°/s' : preset === 'MODERATE_IMPACT' ? '25°/s' : '0.0°/s'}
                </span>
              </div>
              <span className="text-[10px] text-gray-500 font-mono">Angular Inversion Rate</span>
            </div>

            <div className="p-4 rounded-2xl bg-gray-900 border border-gray-800 text-center">
              <span className="text-[11px] font-mono text-gray-400 uppercase">Airbag Switch</span>
              <div className="my-2">
                <span className={`text-xl font-bold font-mono ${
                  preset === 'HIGH_G_ROLLOVER' ? 'text-red-500 animate-pulse' : 'text-emerald-400'
                }`}>
                  {preset === 'HIGH_G_ROLLOVER' ? 'DEPLOYED' : 'ARMED / OK'}
                </span>
              </div>
              <span className="text-[10px] text-gray-500 font-mono">Hardware Pin Status</span>
            </div>
          </div>

          {/* Simulation Output Card */}
          {simulationResult && (
            <div className="p-4 rounded-2xl bg-gray-950 border border-emerald-500/60 shadow-xl space-y-2 animate-fadeIn">
              <div className="flex items-center justify-between">
                <span className="text-xs font-bold text-emerald-400 flex items-center gap-1.5">
                  <CheckCircle2 className="w-4 h-4" /> Telemetry Ingestion Acknowledged
                </span>
                <span className="text-[10px] font-mono text-gray-400">Status 201 Created</span>
              </div>
              <p className="text-xs text-gray-300">
                Peak G-Force: <span className="font-mono font-bold text-white">{simulationResult.g_force_magnitude}g</span> | Location: <span className="font-mono text-white">{simulationResult.location}</span>
              </p>
              {simulationResult.incident_triggered && (
                <div className="p-2.5 rounded-lg bg-red-950/80 border border-red-800 text-xs text-red-300 flex items-center justify-between">
                  <span>🚨 Emergency incident automatically triggered from telemetry!</span>
                  <span className="font-mono font-bold">#{simulationResult.incident_id?.slice(0, 8)}</span>
                </div>
              )}
            </div>
          )}

          {/* Recent Ingestion Table */}
          <div className="p-4 rounded-2xl bg-gray-900 border border-gray-800 space-y-3">
            <h4 className="text-xs font-bold uppercase tracking-wider text-gray-300">
              Recent Telemetry Logs ({recentLogs.length})
            </h4>

            <div className="space-y-2 max-h-52 overflow-y-auto pr-1 text-xs">
              {recentLogs.map((log) => (
                <div
                  key={log.id}
                  className="p-2.5 rounded-lg bg-gray-950 border border-gray-800 flex items-center justify-between font-mono text-[11px]"
                >
                  <div>
                    <span className="text-gray-300 font-bold">{log.device_id}</span>
                    <span className="text-gray-500 ml-2">{new Date(log.timestamp).toLocaleTimeString()}</span>
                  </div>
                  <div className="flex items-center gap-3">
                    <span className="text-rose-400 font-bold">{log.g_magnitude}g</span>
                    <span className={`px-1.5 py-0.2 rounded text-[9px] font-bold ${
                      log.incident_id ? 'bg-red-950 text-red-400 border border-red-800' : 'bg-gray-800 text-gray-400'
                    }`}>
                      {log.incident_id ? 'CRASH' : 'NORMAL'}
                    </span>
                  </div>
                </div>
              ))}
            </div>
          </div>
        </div>
      </div>
    </div>
  );
};
