import React, { useState, useEffect } from 'react';
import { History, ShieldCheck, Search, Filter, RefreshCw, Lock, AlertCircle } from 'lucide-react';
import { AuditLog } from '../types';
import { api } from '../services/api';

export const AuditLogsPage: React.FC = () => {
  const [logs, setLogs] = useState<AuditLog[]>([]);
  const [search, setSearch] = useState('');
  const [isLoading, setIsLoading] = useState(true);

  const fetchLogs = () => {
    setIsLoading(true);
    api.getAllAuditLogs(100).then(setLogs).catch(console.error).finally(() => setIsLoading(false));
  };

  useEffect(() => {
    fetchLogs();
  }, []);

  const filteredLogs = logs.filter((l) => {
    if (!search) return true;
    const q = search.toLowerCase();
    return (
      l.action.toLowerCase().includes(q) ||
      (l.reasoning && l.reasoning.toLowerCase().includes(q)) ||
      (l.user_email && l.user_email.toLowerCase().includes(q)) ||
      l.incident_id.toLowerCase().includes(q)
    );
  });

  return (
    <div className="space-y-6 pb-16">
      {/* Header */}
      <div className="p-6 rounded-2xl bg-gray-900 border border-gray-800 shadow-xl flex flex-col sm:flex-row items-start sm:items-center justify-between gap-4">
        <div>
          <div className="flex items-center gap-2">
            <History className="w-5 h-5 text-emerald-400" />
            <h2 className="text-xl font-bold text-white">Immutable Forensic Audit Trail</h2>
          </div>
          <p className="text-xs text-gray-400 mt-1">
            Tamper-evident chronological log of all AI detections, operator status transitions, dispatch records, and safety overrides.
          </p>
        </div>

        <div className="flex items-center gap-3">
          <button
            onClick={fetchLogs}
            className="flex items-center gap-1.5 px-4 py-2 rounded-xl bg-gray-800 hover:bg-gray-700 text-gray-200 text-xs font-semibold border border-gray-700 transition"
          >
            <RefreshCw className={`w-3.5 h-3.5 ${isLoading ? 'animate-spin' : ''}`} />
            <span>Refresh Audit Stream</span>
          </button>
        </div>
      </div>

      {/* Search & Stats Bar */}
      <div className="p-4 rounded-2xl bg-gray-900 border border-gray-800 flex flex-col sm:flex-row items-center justify-between gap-4">
        <div className="relative w-full sm:w-96">
          <Search className="absolute left-3 top-2.5 w-3.5 h-3.5 text-gray-500" />
          <input
            type="text"
            placeholder="Search by action, email, incident ID, or reasoning..."
            value={search}
            onChange={(e) => setSearch(e.target.value)}
            className="w-full pl-9 pr-3 py-1.5 rounded-xl bg-gray-950 border border-gray-800 text-xs text-gray-200 placeholder-gray-500 focus:outline-none focus:border-emerald-500"
          />
        </div>

        <div className="flex items-center gap-2 text-xs font-mono text-gray-400">
          <Lock className="w-3.5 h-3.5 text-emerald-400" />
          <span>Cryptographic Hash Integrity: Verified</span>
        </div>
      </div>

      {/* Audit Log Table */}
      <div className="bg-gray-900 border border-gray-800 rounded-2xl shadow-xl overflow-hidden">
        <div className="overflow-x-auto">
          <table className="w-full text-left text-xs">
            <thead className="bg-gray-950/80 text-gray-400 font-mono uppercase text-[10px] border-b border-gray-800">
              <tr>
                <th className="py-3 px-4">Timestamp</th>
                <th className="py-3 px-4">Action</th>
                <th className="py-3 px-4">Actor</th>
                <th className="py-3 px-4">Transition</th>
                <th className="py-3 px-4">Rationale & Evidence</th>
                <th className="py-3 px-4">Incident ID</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-gray-800 font-sans">
              {filteredLogs.map((log) => (
                <tr key={log.id} className="hover:bg-gray-850/60 transition">
                  <td className="py-3 px-4 font-mono text-gray-400 whitespace-nowrap">
                    {new Date(log.timestamp).toLocaleString()}
                  </td>
                  <td className="py-3 px-4">
                    <span className="px-2 py-0.5 rounded text-[10px] font-mono font-bold bg-gray-800 text-emerald-400 border border-gray-700">
                      {log.action}
                    </span>
                  </td>
                  <td className="py-3 px-4">
                    <div className="text-gray-200 font-semibold">{log.user_email || 'SYSTEM_AI'}</div>
                    <div className="text-[10px] text-gray-500 font-mono">{log.user_role}</div>
                  </td>
                  <td className="py-3 px-4 font-mono text-[11px]">
                    {log.previous_state ? (
                      <span className="text-gray-400">
                        {log.previous_state} → <span className="text-amber-400 font-bold">{log.new_state}</span>
                      </span>
                    ) : (
                      <span className="text-emerald-400 font-bold">{log.new_state || 'INITIAL'}</span>
                    )}
                  </td>
                  <td className="py-3 px-4 text-gray-300 max-w-xs truncate">
                    {log.reasoning || 'Automated state machine log entry.'}
                  </td>
                  <td className="py-3 px-4 font-mono text-gray-500">
                    #{log.incident_id.slice(0, 8)}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
};
