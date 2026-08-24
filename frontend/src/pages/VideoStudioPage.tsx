import React, { useState, useEffect } from 'react';
import { 
  Video, 
  Play, 
  Sparkles, 
  CheckCircle2, 
  AlertTriangle, 
  ShieldCheck, 
  Cpu, 
  Sliders, 
  Upload, 
  FileText,
  Activity
} from 'lucide-react';
import { BenchmarkScenario } from '../types';
import { VideoPlayerWithOverlay } from '../components/VideoPlayerWithOverlay';
import { ExplainabilityBadge } from '../components/ExplainabilityBadge';
import { api } from '../services/api';

interface VideoStudioPageProps {
  onIncidentCreated: () => void;
}

export const VideoStudioPage: React.FC<VideoStudioPageProps> = ({ onIncidentCreated }) => {
  const [scenarios, setScenarios] = useState<BenchmarkScenario[]>([]);
  const [selectedScenario, setSelectedScenario] = useState<BenchmarkScenario | null>(null);
  const [inferenceResult, setInferenceResult] = useState<any>(null);
  const [isAnalyzing, setIsAnalyzing] = useState(false);
  const [liveConfidence, setLiveConfidence] = useState(0.15);

  useEffect(() => {
    api.getBenchmarkScenarios().then((data) => {
      setScenarios(data);
      if (data.length > 0) {
        setSelectedScenario(data[0]);
      }
    }).catch(console.error);
  }, []);

  const handleRunInference = async (autoCreate = true) => {
    if (!selectedScenario) return;
    setIsAnalyzing(true);
    try {
      const res = await api.analyzeBenchmarkScenario(selectedScenario.scenario_id, autoCreate);
      setInferenceResult(res);
      if (autoCreate && res.created_incident_id) {
        onIncidentCreated();
      }
    } catch (err: any) {
      alert(err.response?.data?.detail || 'Inference analysis failed');
    } finally {
      setIsAnalyzing(false);
    }
  };

  return (
    <div className="space-y-6 pb-16">
      {/* Studio Header */}
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4 p-6 rounded-2xl bg-gray-900 border border-gray-800 shadow-xl">
        <div>
          <div className="flex items-center gap-2">
            <Video className="w-5 h-5 text-emerald-400" />
            <h2 className="text-xl font-bold text-white">AI Video & Benchmark Testing Studio</h2>
          </div>
          <p className="text-xs text-gray-400 mt-1">
            Run multi-frame kinematic computer-vision models across benchmark road scenarios & false-alarm edge cases.
          </p>
        </div>

        <div className="flex items-center gap-3">
          <button
            onClick={() => handleRunInference(true)}
            disabled={isAnalyzing}
            className="flex items-center gap-2 px-5 py-2.5 rounded-xl bg-gradient-to-r from-emerald-600 to-teal-500 hover:from-emerald-500 hover:to-teal-400 text-white font-bold text-xs shadow-lg shadow-emerald-500/25 transition active:scale-95 disabled:opacity-50"
          >
            <Sparkles className={`w-4 h-4 ${isAnalyzing ? 'animate-spin' : ''}`} />
            <span>{isAnalyzing ? 'Running AI Engine...' : 'Run Detection & Create Incident'}</span>
          </button>
        </div>
      </div>

      {/* Main Studio Workspace */}
      <div className="grid grid-cols-1 lg:grid-cols-12 gap-6">
        {/* Left Column: Benchmark Scenarios Selector */}
        <div className="lg:col-span-4 space-y-4">
          <div className="p-4 rounded-2xl bg-gray-900 border border-gray-800">
            <h3 className="text-xs font-bold uppercase tracking-wider text-gray-300 mb-3 flex items-center gap-2">
              <Sliders className="w-4 h-4 text-emerald-400" />
              Select Benchmark Scenario
            </h3>

            <div className="space-y-2.5">
              {scenarios.map((sc) => {
                const isSelected = selectedScenario?.scenario_id === sc.scenario_id;
                return (
                  <div
                    key={sc.scenario_id}
                    onClick={() => {
                      setSelectedScenario(sc);
                      setInferenceResult(null);
                    }}
                    className={`p-3 rounded-xl border transition-all cursor-pointer ${
                      isSelected
                        ? 'bg-gray-800 border-emerald-500 shadow-md'
                        : 'bg-gray-950/70 border-gray-800 hover:border-gray-700'
                    }`}
                  >
                    <div className="flex items-center justify-between gap-2">
                      <span className={`px-2 py-0.5 rounded text-[9px] font-bold uppercase ${
                        sc.expected_accident ? 'bg-red-950 text-red-400 border border-red-800' : 'bg-emerald-950 text-emerald-400 border border-emerald-800'
                      }`}>
                        {sc.category}
                      </span>
                      <span className="text-[10px] font-mono text-gray-400">
                        {sc.expected_severity}
                      </span>
                    </div>

                    <h4 className="text-xs font-bold text-gray-200 mt-1.5">{sc.title}</h4>
                    <p className="text-[11px] text-gray-400 mt-1 line-clamp-2 leading-relaxed">{sc.description}</p>
                    <div className="mt-2 text-[10px] font-mono text-gray-500">{sc.location_name}</div>
                  </div>
                );
              })}
            </div>
          </div>
        </div>

        {/* Right Column: Interactive Video Player & Inference HUD */}
        <div className="lg:col-span-8 space-y-6">
          <VideoPlayerWithOverlay
            scenario={selectedScenario}
            onFrameUpdate={(fIdx, conf) => setLiveConfidence(conf)}
            onCrashDetected={() => {
              if (!inferenceResult) {
                handleRunInference(false);
              }
            }}
          />

          {/* Inference Output Cards */}
          {inferenceResult && (
            <div className="space-y-4 animate-fadeIn">
              <div className="grid grid-cols-1 sm:grid-cols-3 gap-4">
                <div className="p-4 rounded-xl bg-gray-900 border border-gray-800">
                  <span className="text-[11px] font-mono text-gray-400 uppercase">Detection Result</span>
                  <div className="flex items-center gap-2 mt-1">
                    <span className={`text-base font-bold ${
                      inferenceResult.accident_detected ? 'text-red-400' : 'text-emerald-400'
                    }`}>
                      {inferenceResult.accident_detected ? '🚨 ACCIDENT CONFIRMED' : '✅ NORMAL FLOW / SUPPRESSED'}
                    </span>
                  </div>
                  <p className="text-[11px] text-gray-400 mt-1">Type: {inferenceResult.accident_type}</p>
                </div>

                <div className="p-4 rounded-xl bg-gray-900 border border-gray-800">
                  <span className="text-[11px] font-mono text-gray-400 uppercase">Estimated Severity</span>
                  <p className="text-base font-bold text-amber-400 mt-1">{inferenceResult.severity.level}</p>
                  <p className="text-[11px] text-gray-400 mt-1">Velocity: ~{inferenceResult.severity.estimated_speed_kmh} km/h</p>
                </div>

                <div className="p-4 rounded-xl bg-gray-900 border border-gray-800">
                  <span className="text-[11px] font-mono text-gray-400 uppercase">Temporal Verification</span>
                  <p className="text-base font-bold text-cyan-400 mt-1">{inferenceResult.verification.stage}</p>
                  <p className="text-[11px] text-gray-400 mt-1">{inferenceResult.verification.matched_frames} Consecutive Frames</p>
                </div>
              </div>

              {/* Explainability Report */}
              <ExplainabilityBadge
                signals={inferenceResult.explainability.signals}
                summary={inferenceResult.explainability.summary}
                confidencePercent={Math.round(inferenceResult.confidence_score * 100)}
              />
            </div>
          )}
        </div>
      </div>
    </div>
  );
};
