import React, { useState, useEffect } from 'react';
import { 
  BarChart3, 
  MapPin, 
  TrendingUp, 
  AlertTriangle, 
  ShieldCheck, 
  Clock, 
  Car, 
  Compass,
  ArrowUpRight
} from 'lucide-react';
import { AnalyticsSummary } from '../types';
import { api } from '../services/api';

export const AnalyticsPage: React.FC = () => {
  const [analytics, setAnalytics] = useState<AnalyticsSummary | null>(null);
  const [isLoading, setIsLoading] = useState(true);

  useEffect(() => {
    api.getAnalytics().then(setAnalytics).catch(console.error).finally(() => setIsLoading(false));
  }, []);

  return (
    <div className="space-y-8 pb-16">
      {/* Analytics Header */}
      <div className="p-6 rounded-2xl bg-gray-900 border border-gray-800 shadow-xl flex flex-col md:flex-row items-start md:items-center justify-between gap-4">
        <div>
          <div className="flex items-center gap-2">
            <BarChart3 className="w-5 h-5 text-emerald-400" />
            <h2 className="text-xl font-bold text-white">Accident Hotspots & Public Safety Analytics</h2>
          </div>
          <p className="text-xs text-gray-400 mt-1">
            Data-driven spatial clustering, temporal collision patterns, and Indian road vehicle vulnerability indices.
          </p>
        </div>

        <div className="flex items-center gap-4 text-xs font-mono">
          <div className="p-2.5 rounded-xl bg-gray-950 border border-gray-800 text-center">
            <span className="block text-gray-500 text-[10px]">TOTAL LOGGED</span>
            <span className="text-base font-bold text-white">{analytics?.total_incidents_logged || 52}</span>
          </div>
          <div className="p-2.5 rounded-xl bg-gray-950 border border-gray-800 text-center">
            <span className="block text-gray-500 text-[10px]">FALSE ALARM SUPPRESSION</span>
            <span className="text-base font-bold text-emerald-400">{analytics?.false_alarm_reduction_rate || 94.2}%</span>
          </div>
        </div>
      </div>

      {/* TOP HOTSPOT CLUSTERS ON INDIAN ROADS */}
      <div className="p-6 rounded-2xl bg-gray-900 border border-gray-800 shadow-xl space-y-4">
        <div className="flex items-center justify-between pb-3 border-b border-gray-800">
          <div className="flex items-center gap-2">
            <MapPin className="w-5 h-5 text-rose-400" />
            <h3 className="text-sm font-bold text-white uppercase tracking-wider">Identified High-Risk Accident Hotspots</h3>
          </div>
          <span className="text-xs text-gray-400 font-mono">Ranked by Severity Index</span>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
          {analytics?.hotspots.map((hs) => (
            <div
              key={hs.id}
              className="p-4 rounded-xl bg-gray-950 border border-gray-800 hover:border-gray-700 transition space-y-3"
            >
              <div className="flex items-start justify-between gap-2">
                <span className="text-xs font-bold text-gray-200 line-clamp-1">{hs.location_name}</span>
                <span className="px-2 py-0.5 rounded text-[10px] font-mono font-bold bg-red-950 text-red-400 border border-red-800">
                  Risk {hs.severity_index}/10
                </span>
              </div>

              <div className="space-y-1 text-xs">
                <div className="flex items-center justify-between text-gray-400">
                  <span>Incident Frequency:</span>
                  <span className="font-bold text-white font-mono">{hs.incident_count} Incidents</span>
                </div>
                <div className="flex items-center justify-between text-gray-400">
                  <span>Road Classification:</span>
                  <span className="text-gray-300 font-mono">{hs.road_type}</span>
                </div>
              </div>

              <div className="p-2 rounded-lg bg-gray-900 border border-gray-800 text-[11px] text-gray-400">
                <span className="font-semibold text-amber-400 block mb-0.5">Primary Risk Factor:</span>
                {hs.primary_risk_factor}
              </div>
            </div>
          ))}
        </div>
      </div>

      {/* TEMPORAL & VEHICLE BREAKDOWN GRIDS */}
      <div className="grid grid-cols-1 lg:grid-cols-12 gap-6">
        {/* Left: Hourly Trend Bars */}
        <div className="lg:col-span-7 p-6 rounded-2xl bg-gray-900 border border-gray-800 shadow-xl space-y-4">
          <div className="flex items-center justify-between pb-3 border-b border-gray-800">
            <div className="flex items-center gap-2">
              <Clock className="w-5 h-5 text-emerald-400" />
              <h3 className="text-sm font-bold text-white uppercase tracking-wider">Incidents by Time of Day (24-Hour Cycle)</h3>
            </div>
            <span className="text-xs text-amber-400 font-mono">Evening Peak: 18:00 - 22:00</span>
          </div>

          <div className="space-y-2 pt-2">
            {analytics?.hourly_distribution.map((h) => {
              const maxCount = 22;
              const barWidth = Math.round((h.incident_count / maxCount) * 100);
              return (
                <div key={h.hour_of_day} className="flex items-center gap-3 text-xs font-mono">
                  <span className="w-16 text-gray-400">{h.hour_of_day.toString().padStart(2, '0')}:00 hrs</span>
                  <div className="flex-1 h-4 bg-gray-950 rounded-full overflow-hidden p-0.5">
                    <div
                      style={{ width: `${barWidth}%` }}
                      className={`h-full rounded-full transition-all duration-500 ${
                        h.incident_count > 15 ? 'bg-gradient-to-r from-red-600 to-rose-500' :
                        h.incident_count > 8 ? 'bg-gradient-to-r from-amber-500 to-yellow-400' :
                        'bg-gradient-to-r from-emerald-500 to-teal-400'
                      }`}
                    ></div>
                  </div>
                  <span className="w-8 text-right font-bold text-gray-300">{h.incident_count}</span>
                </div>
              );
            })}
          </div>
        </div>

        {/* Right: Indian Vehicle Vulnerability Breakdown */}
        <div className="lg:col-span-5 p-6 rounded-2xl bg-gray-900 border border-gray-800 shadow-xl space-y-4">
          <div className="flex items-center justify-between pb-3 border-b border-gray-800">
            <div className="flex items-center gap-2">
              <Car className="w-5 h-5 text-purple-400" />
              <h3 className="text-sm font-bold text-white uppercase tracking-wider">Vehicle Class Distribution</h3>
            </div>
          </div>

          <div className="space-y-4 pt-2">
            {analytics?.vehicle_distribution && Object.entries(analytics.vehicle_distribution).map(([vClass, count]) => {
              const total = 116;
              const pct = Math.round((count / total) * 100);
              return (
                <div key={vClass} className="space-y-1">
                  <div className="flex items-center justify-between text-xs">
                    <span className="font-semibold text-gray-200">{vClass}</span>
                    <span className="font-mono font-bold text-purple-400">{pct}% ({count})</span>
                  </div>
                  <div className="h-2 w-full bg-gray-950 rounded-full overflow-hidden">
                    <div
                      style={{ width: `${pct}%` }}
                      className="h-full bg-purple-500 rounded-full"
                    ></div>
                  </div>
                </div>
              );
            })}
          </div>
        </div>
      </div>
    </div>
  );
};
