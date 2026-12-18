import React, { useEffect, useState } from 'react';
import { ShieldCheck, RefreshCw, AlertTriangle } from 'lucide-react';
import { apiClient } from '../api/client';
import { useAuth } from '../context/AuthContext';
import { PuppetNodeRecord } from '../types/api';

export const PuppetPage: React.FC = () => {
  const { user } = useAuth();
  const canMutate = user?.role === 'ADMIN' || user?.role === 'DEVOPS';

  const [nodes, setNodes] = useState<PuppetNodeRecord[]>([]);
  const [configured, setConfigured] = useState(false);
  const [message, setMessage] = useState<string | null>(null);

  const loadNodes = async () => {
    try {
      const res = await apiClient.get<{ puppet_configured: boolean; results: PuppetNodeRecord[] }>('/puppet/nodes/');
      setConfigured(res.data.puppet_configured);
      setNodes(res.data.results || []);
    } catch {
      setMessage('Failed to load Puppet nodes.');
    }
  };

  useEffect(() => {
    loadNodes();
  }, []);

  const handleSync = async () => {
    setMessage(null);
    try {
      const res = await apiClient.post<{ synced_count: number }>('/puppet/sync/');
      setMessage(`Synced ${res.data.synced_count} node(s) from PuppetDB.`);
      await loadNodes();
    } catch (err: any) {
      setMessage(err.response?.data?.error || 'PuppetDB sync failed.');
    }
  };

  return (
    <div className="space-y-6">
      <div className="p-5 rounded-xl bg-[#111726] border border-[#1e293b] flex flex-wrap items-center justify-between gap-4">
        <div className="flex items-center gap-3">
          <ShieldCheck className="w-5 h-5 text-amber-400" />
          <div>
            <h2 className="text-sm font-semibold text-white">Puppet Desired-State Enforcement</h2>
            <p className="text-xs text-slate-400 font-mono">
              PuppetDB Connection: {configured ? 'Configured' : 'Not Configured (set PUPPETDB_URL)'}
            </p>
          </div>
        </div>

        {canMutate && (
          <button
            onClick={handleSync}
            className="px-4 py-2 rounded-lg bg-indigo-600 hover:bg-indigo-500 text-white text-xs font-semibold flex items-center gap-1.5"
          >
            <RefreshCw className="w-3.5 h-3.5" />
            <span>Sync PuppetDB</span>
          </button>
        )}
      </div>

      {message && (
        <div className="p-3 rounded-lg bg-amber-500/10 border border-amber-500/30 text-amber-300 text-xs flex items-center gap-2">
          <AlertTriangle className="w-4 h-4 shrink-0" />
          <span>{message}</span>
        </div>
      )}

      <div className="p-5 rounded-xl bg-[#111726] border border-[#1e293b]">
        {nodes.length === 0 ? (
          <p className="text-xs text-slate-400 font-mono">
            No Puppet managed nodes recorded yet. Configure local Puppet Server/PuppetDB (see docs/PHASE_3_ANSIBLE_PUPPET.md) and sync.
          </p>
        ) : (
          <div className="overflow-x-auto">
            <table className="w-full text-left text-xs font-mono">
              <thead>
                <tr className="border-b border-[#1e293b] text-slate-400 uppercase text-[10px]">
                  <th className="py-2 px-3">Certname</th>
                  <th className="py-2 px-3">Environment</th>
                  <th className="py-2 px-3">Status</th>
                  <th className="py-2 px-3">Failed Resources</th>
                  <th className="py-2 px-3">Agent Connected</th>
                  <th className="py-2 px-3">Last Run</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-[#1e293b] text-slate-300">
                {nodes.map((n) => (
                  <tr key={n.id}>
                    <td className="py-2.5 px-3 text-white">{n.certname}</td>
                    <td className="py-2.5 px-3">{n.environment}</td>
                    <td className="py-2.5 px-3">{n.status}</td>
                    <td className="py-2.5 px-3">{n.failed_resources}</td>
                    <td className="py-2.5 px-3">{n.is_connected ? 'Yes' : 'No'}</td>
                    <td className="py-2.5 px-3 text-slate-400">
                      {n.last_run_at ? new Date(n.last_run_at).toLocaleString() : '-'}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </div>
    </div>
  );
};
