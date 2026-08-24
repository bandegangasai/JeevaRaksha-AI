import React, { useState, useEffect } from 'react';
import { Sliders, Save, CheckCircle2, ShieldAlert, Cpu, Database, Bell } from 'lucide-react';
import { SystemThresholdConfig, User } from '../types';
import { api } from '../services/api';

interface SettingsPageProps {
  currentUser: User | null;
}

export const SettingsPage: React.FC<SettingsPageProps> = ({ currentUser }) => {
  const [config, setConfig] = useState<SystemThresholdConfig | null>(null);
  const [lowCutoff, setLowCutoff] = useState(0.40);
  const [medCutoff, setMedCutoff] = useState(0.65);
  const [highCutoff, setHighCutoff] = useState(0.85);
  const [temporalFrames, setTemporalFrames] = useState(6);
  const [autoDispatch, setAutoDispatch] = useState(true);
  const [retentionDays, setRetentionDays] = useState(30);
  const [isSaving, setIsSaving] = useState(false);
  const [savedSuccess, setSavedSuccess] = useState(false);

  useEffect(() => {
    api.getThresholdConfig().then((cfg) => {
      setConfig(cfg);
      setLowCutoff(cfg.confidence_threshold_low);
      setMedCutoff(cfg.confidence_threshold_medium);
      setHighCutoff(cfg.confidence_threshold_high);
      setTemporalFrames(cfg.temporal_verification_frames);
      setAutoDispatch(cfg.auto_dispatch_enabled);
      setRetentionDays(cfg.video_retention_days);
    }).catch(console.error);
  }, []);

  const handleSave = async () => {
    setIsSaving(true);
    try {
      const updated = await api.updateThresholdConfig({
        confidence_threshold_low: lowCutoff,
        confidence_threshold_medium: medCutoff,
        confidence_threshold_high: highCutoff,
        temporal_verification_frames: temporalFrames,
        auto_dispatch_enabled: autoDispatch,
        video_retention_days: retentionDays,
      });
      setConfig(updated);
      setSavedSuccess(true);
      setTimeout(() => setSavedSuccess(false), 3000);
    } catch (err: any) {
      alert(err.response?.data?.detail || 'Failed to update system configuration (Admin authorization required)');
    } finally {
      setIsSaving(false);
    }
  };

  return (
    <div className="space-y-6 pb-16 max-w-4xl mx-auto">
      <div className="p-6 rounded-2xl bg-gray-900 border border-gray-800 shadow-xl flex items-center justify-between">
        <div>
          <div className="flex items-center gap-2">
            <Sliders className="w-5 h-5 text-emerald-400" />
            <h2 className="text-xl font-bold text-white">System Confidence Thresholds & Policies</h2>
          </div>
          <p className="text-xs text-gray-400 mt-1">
            Configure dynamic AI detection confidence cutoffs, multi-frame temporal windows, and retention rules.
          </p>
        </div>

        {savedSuccess && (
          <span className="text-xs font-semibold text-emerald-400 flex items-center gap-1">
            <CheckCircle2 className="w-4 h-4" /> Updated
          </span>
        )}
      </div>

      <div className="p-6 rounded-2xl bg-gray-900 border border-gray-800 shadow-xl space-y-6">
        <h3 className="text-xs font-bold uppercase tracking-wider text-gray-300 flex items-center gap-2">
          <Cpu className="w-4 h-4 text-emerald-400" /> AI Detection Decision Boundaries
        </h3>

        <div className="space-y-4 text-xs">
          {/* High Confidence Threshold */}
          <div className="space-y-1">
            <div className="flex items-center justify-between font-semibold text-gray-200">
              <span>High Confidence (Auto-Initiate Emergency Dispatch)</span>
              <span className="font-mono text-emerald-400">{(highCutoff * 100).toFixed(0)}%</span>
            </div>
            <input
              type="range"
              min="0.50"
              max="0.99"
              step="0.01"
              value={highCutoff}
              onChange={(e) => setHighCutoff(parseFloat(e.target.value))}
              className="w-full h-2 bg-gray-950 rounded-lg appearance-none cursor-pointer accent-emerald-500"
            />
            <p className="text-[11px] text-gray-500">Events above this threshold automatically broadcast alerts to trauma centers.</p>
          </div>

          {/* Medium Confidence Threshold */}
          <div className="space-y-1">
            <div className="flex items-center justify-between font-semibold text-gray-200">
              <span>Medium Confidence (Request Urgent Operator Verification)</span>
              <span className="font-mono text-amber-400">{(medCutoff * 100).toFixed(0)}%</span>
            </div>
            <input
              type="range"
              min="0.30"
              max="0.80"
              step="0.01"
              value={medCutoff}
              onChange={(e) => setMedCutoff(parseFloat(e.target.value))}
              className="w-full h-2 bg-gray-950 rounded-lg appearance-none cursor-pointer accent-amber-500"
            />
          </div>

          {/* Low Confidence Threshold */}
          <div className="space-y-1">
            <div className="flex items-center justify-between font-semibold text-gray-200">
              <span>Low Confidence (Passive Stream Monitoring)</span>
              <span className="font-mono text-blue-400">{(lowCutoff * 100).toFixed(0)}%</span>
            </div>
            <input
              type="range"
              min="0.10"
              max="0.60"
              step="0.01"
              value={lowCutoff}
              onChange={(e) => setLowCutoff(parseFloat(e.target.value))}
              className="w-full h-2 bg-gray-950 rounded-lg appearance-none cursor-pointer accent-blue-500"
            />
          </div>

          {/* Temporal Verification Frames */}
          <div className="space-y-1 pt-4 border-t border-gray-800">
            <div className="flex items-center justify-between font-semibold text-gray-200">
              <span>Minimum Temporal Verification Window (Consecutive Frames)</span>
              <span className="font-mono text-cyan-400">{temporalFrames} Frames</span>
            </div>
            <input
              type="range"
              min="2"
              max="15"
              step="1"
              value={temporalFrames}
              onChange={(e) => setTemporalFrames(parseInt(e.target.value))}
              className="w-full h-2 bg-gray-950 rounded-lg appearance-none cursor-pointer accent-cyan-500"
            />
            <p className="text-[11px] text-gray-500">Requires anomaly to persist for N frames to eliminate transient optical occlusions.</p>
          </div>

          {/* Auto Dispatch Toggle */}
          <div className="flex items-center justify-between pt-4 border-t border-gray-800">
            <div>
              <span className="font-semibold text-gray-200">Simulated Emergency Dispatch Webhook</span>
              <p className="text-[11px] text-gray-500">Automatically dispatches simulated payloads to connected trauma centers.</p>
            </div>
            <input
              type="checkbox"
              checked={autoDispatch}
              onChange={(e) => setAutoDispatch(e.target.checked)}
              className="w-4 h-4 rounded bg-gray-950 border-gray-800 text-emerald-600 focus:ring-emerald-500 cursor-pointer"
            />
          </div>
        </div>

        <button
          onClick={handleSave}
          disabled={isSaving}
          className="flex items-center gap-2 px-6 py-2.5 rounded-xl bg-emerald-600 hover:bg-emerald-500 text-white font-bold text-xs shadow-lg transition active:scale-95 disabled:opacity-50"
        >
          <Save className="w-4 h-4" />
          <span>{isSaving ? 'Saving Configuration...' : 'Save Configuration (Admin)'}</span>
        </button>
      </div>
    </div>
  );
};
