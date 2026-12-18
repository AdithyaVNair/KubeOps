import React, { useEffect, useState } from 'react';
import { HeartPulse, Play, RefreshCw, Search, AlertTriangle } from 'lucide-react';
import { apiClient } from '../api/client';
import { useAuth } from '../context/AuthContext';
import { IncidentItem, RecoveryPolicyInfo } from '../types/api';

export const RecoveryPage: React.FC = () => {
  const { user } = useAuth();
  const canMutate = user?.role === 'ADMIN' || user?.role === 'DEVOPS';

  const [policies, setPolicies] = useState<RecoveryPolicyInfo[]>([]);
  const [incidents, setIncidents] = useState<IncidentItem[]>([]);
  const [selectedPolicy, setSelectedPolicy] = useState<Record<number, string>>({});
  const [message, setMessage] = useState<string | null>(null);

  const loadData = async () => {
    try {
      const res = await apiClient.get<{ policies: RecoveryPolicyInfo[]; results: IncidentItem[] }>(
        '/recovery/incidents/'
      );
      setPolicies(res.data.policies || []);
      setIncidents(res.data.results || []);
    } catch {
      setMessage('Failed to load incidents and recovery policies.');
    }
  };

  useEffect(() => {
    loadData();
  }, []);

  const handleScanK8s = async () => {
    setMessage(null);
    try {
      const res = await apiClient.post<{ incidents_created: number }>('/recovery/scan-k8s/');
      setMessage(`K3s scan complete. Created ${res.data.incidents_created} new incident(s).`);
      await loadData();
    } catch (err: any) {
      setMessage(err.response?.data?.error || 'K3s scan failed.');
    }
  };

  const handleExecuteRecovery = async (incidentId: number) => {
    setMessage(null);
    const policyName = selectedPolicy[incidentId] || policies[0]?.key || 'recreate_failed_pods';
    try {
      const res = await apiClient.post<{ status: string; result_details: string }>('/recovery/execute/', {
        incident_id: incidentId,
        policy_name: policyName,
        namespace: 'kubeops-apps',
      });
      setMessage(`Recovery (${res.data.status}): ${res.data.result_details}`);
      await loadData();
    } catch (err: any) {
      setMessage(err.response?.data?.detail || 'Recovery execution failed.');
    }
  };

  return (
    <div className="space-y-6">
      <div className="p-5 rounded-xl bg-[#111726] border border-[#1e293b] flex flex-wrap items-center justify-between gap-4">
        <div className="flex items-center gap-3">
          <HeartPulse className="w-5 h-5 text-emerald-400" />
          <div>
            <h2 className="text-sm font-semibold text-white">Incidents &amp; Policy-Based Self-Healing</h2>
            <p className="text-xs text-slate-400 font-mono">
              Predefined, authorized recovery policies for Kubernetes workloads (never restarts entire EC2 host for app issues)
            </p>
          </div>
        </div>

        <div className="flex items-center gap-2">
          {canMutate && (
            <button
              onClick={handleScanK8s}
              className="px-3 py-1.5 rounded-lg bg-indigo-600 hover:bg-indigo-500 text-white text-xs font-semibold flex items-center gap-1.5"
            >
              <Search className="w-3.5 h-3.5" />
              <span>Scan K3s Health</span>
            </button>
          )}
          <button
            onClick={loadData}
            className="px-3 py-1.5 rounded-lg bg-[#0a0d14] hover:bg-slate-800 border border-[#1e293b] text-xs text-slate-300 flex items-center gap-1.5"
          >
            <RefreshCw className="w-3.5 h-3.5" />
            <span>Refresh</span>
          </button>
        </div>
      </div>

      {message && (
        <div className="p-3 rounded-lg bg-amber-500/10 border border-amber-500/30 text-amber-300 text-xs flex items-center gap-2">
          <AlertTriangle className="w-4 h-4 shrink-0" />
          <span>{message}</span>
        </div>
      )}

      {/* Predefined Policies */}
      <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
        {policies.map((p) => (
          <div key={p.key} className="p-4 rounded-xl bg-[#111726] border border-[#1e293b]">
            <div className="text-xs font-bold text-indigo-300 font-mono">{p.name}</div>
            <p className="text-xs text-slate-400 mt-1">{p.description}</p>
          </div>
        ))}
      </div>

      {/* Incidents List */}
      <div className="p-5 rounded-xl bg-[#111726] border border-[#1e293b] space-y-4">
        <h3 className="text-sm font-semibold text-white">Recorded Incidents ({incidents.length})</h3>
        {incidents.length === 0 ? (
          <p className="text-xs text-slate-400 font-mono">No incidents recorded.</p>
        ) : (
          <div className="space-y-3">
            {incidents.map((inc) => (
              <div key={inc.id} className="p-4 rounded-lg bg-[#0a0d14] border border-[#1e293b] space-y-3">
                <div className="flex flex-wrap items-center justify-between gap-3">
                  <div>
                    <div className="flex items-center gap-2">
                      <span
                        className={`px-2 py-0.5 rounded text-[10px] font-mono border ${
                          inc.status === 'RESOLVED'
                            ? 'bg-emerald-500/15 text-emerald-300 border-emerald-500/30'
                            : 'bg-rose-500/15 text-rose-300 border-rose-500/30'
                        }`}
                      >
                        {inc.status}
                      </span>
                      <span className="text-sm font-semibold text-white">{inc.title}</span>
                    </div>
                    <p className="text-xs text-slate-400 font-mono mt-1">
                      Source: {inc.source} • Target: {inc.target_resource} • Detected:{' '}
                      {new Date(inc.detected_at).toLocaleString()}
                    </p>
                  </div>

                  {canMutate && inc.status !== 'RESOLVED' && (
                    <div className="flex items-center gap-2">
                      <select
                        value={selectedPolicy[inc.id] || policies[0]?.key || 'recreate_failed_pods'}
                        onChange={(e) =>
                          setSelectedPolicy((prev) => ({ ...prev, [inc.id]: e.target.value }))
                        }
                        className="bg-[#111726] border border-[#1e293b] rounded-lg px-2.5 py-1.5 text-xs text-white font-mono"
                      >
                        {policies.map((p) => (
                          <option key={p.key} value={p.key}>
                            {p.name}
                          </option>
                        ))}
                      </select>
                      <button
                        onClick={() => handleExecuteRecovery(inc.id)}
                        className="px-3 py-1.5 rounded-lg bg-emerald-600 hover:bg-emerald-500 text-white text-xs font-semibold flex items-center gap-1"
                      >
                        <Play className="w-3.5 h-3.5" />
                        <span>Recover</span>
                      </button>
                    </div>
                  )}
                </div>

                {inc.recovery_actions.length > 0 && (
                  <div className="pt-2 border-t border-[#1e293b] space-y-1 text-xs font-mono">
                    {inc.recovery_actions.map((act) => (
                      <div key={act.id} className="text-slate-300">
                        [{act.status}] <span className="text-indigo-300">{act.policy_name}</span> by{' '}
                        {act.initiated_by_username}: {act.result_details}
                      </div>
                    ))}
                  </div>
                )}
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  );
};
