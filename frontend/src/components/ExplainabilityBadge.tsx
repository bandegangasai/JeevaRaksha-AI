import React from 'react';
import { ExplainabilitySignal } from '../types';
import { ShieldCheck, Zap, Crosshair, Radio, AlertOctagon } from 'lucide-react';

interface ExplainabilityBadgeProps {
  signals?: ExplainabilitySignal[];
  summary?: string;
  confidencePercent?: number;
}

export const ExplainabilityBadge: React.FC<ExplainabilityBadgeProps> = ({
  signals = [],
  summary,
  confidencePercent = 85,
}) => {
  const getCategoryIcon = (category: string) => {
    switch (category) {
      case 'GEOMETRY':
        return <Crosshair className="w-3.5 h-3.5 text-blue-400" />;
      case 'KINEMATICS':
        return <Zap className="w-3.5 h-3.5 text-amber-400" />;
      case 'SENSOR':
        return <Radio className="w-3.5 h-3.5 text-purple-400" />;
      default:
        return <ShieldCheck className="w-3.5 h-3.5 text-emerald-400" />;
    }
  };

  return (
    <div className="bg-gray-900/90 rounded-xl border border-gray-800 p-4">
      <div className="flex items-center justify-between mb-3">
        <div className="flex items-center gap-2">
          <div className="p-1.5 rounded-lg bg-emerald-950 border border-emerald-800 text-emerald-400">
            <ShieldCheck className="w-4 h-4" />
          </div>
          <div>
            <h4 className="text-xs font-bold uppercase tracking-wider text-gray-200">AI Explainability & Reasoning</h4>
            <p className="text-[11px] text-gray-400">Deterministic physics & kinematic signals</p>
          </div>
        </div>
        <div className="text-right">
          <span className="text-xs font-mono font-bold text-emerald-400">{confidencePercent}%</span>
          <span className="block text-[10px] text-gray-400 uppercase">Confidence</span>
        </div>
      </div>

      {summary && (
        <p className="text-xs text-gray-300 bg-gray-800/60 p-2.5 rounded-lg border border-gray-700/60 mb-3 leading-relaxed">
          {summary}
        </p>
      )}

      <div className="space-y-2">
        {signals.map((sig, idx) => (
          <div
            key={idx}
            className="flex items-start justify-between gap-3 p-2 rounded-lg bg-gray-950/60 border border-gray-800/80 text-xs"
          >
            <div className="flex items-start gap-2">
              <div className="mt-0.5">{getCategoryIcon(sig.category)}</div>
              <div>
                <span className="font-semibold text-gray-200">{sig.title}</span>
                <p className="text-[11px] text-gray-400 mt-0.5">{sig.description}</p>
              </div>
            </div>
            <div className="text-right whitespace-nowrap">
              <span className="px-1.5 py-0.5 rounded text-[10px] font-mono font-medium bg-gray-800 text-gray-300 border border-gray-700">
                {sig.value}
              </span>
              <span className={`block text-[9px] font-bold mt-1 ${
                sig.impact_weight === 'HIGH' ? 'text-red-400' : 'text-amber-400'
              }`}>
                {sig.impact_weight} WEIGHT
              </span>
            </div>
          </div>
        ))}
      </div>
    </div>
  );
};
