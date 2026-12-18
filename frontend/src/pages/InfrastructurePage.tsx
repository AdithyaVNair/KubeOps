import React, { useEffect, useState } from 'react';
import { Cloud, RefreshCw, AlertTriangle } from 'lucide-react';
import { apiClient } from '../api/client';
import { useAuth } from '../context/AuthContext';
import { CloudInstance } from '../types/api';

export const InfrastructurePage: React.FC = () => {
  const { user } = useAuth();
  const [instances, setInstances] = useState<CloudInstance[]>([]);
  const [awsConfigured, setAwsConfigured] = useState<boolean>(false);
  const [region, setRegion] = useState<string>('us-east-1');
  const [loading, setLoading] = useState<boolean>(true);
  const [syncing, setSyncing] = useState<boolean>(false);
  const [message, setMessage] = useState<{ type: 'error' | 'info'; text: string } | null>(null);

  const canMutate = user?.role === 'ADMIN' || user?.role === 'DEVOPS';

  const fetchInstances = async () => {
    setLoading(true);
    try {
      const res = await apiClient.get<{
        aws_configured: boolean;
        region: string;
        results: CloudInstance[];
      }>('/infrastructure/instances/');
      setInstances(res.data.results);
      setAwsConfigured(res.data.aws_configured);
      setRegion(res.data.region);
    } catch {
      setMessage({ type: 'error', text: 'Failed to load EC2 inventory from backend.' });
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchInstances();
  }, []);

  const handleSync = async () => {
    setSyncing(true);
    setMessage(null);
    try {
      const res = await apiClient.post<{ synced_count: number; region: string }>('/infrastructure/sync/', { region });
      setMessage({
        type: 'info',
        text: `Synced ${res.data.synced_count} EC2 instance(s) from AWS (${res.data.region}).`,
      });
      await fetchInstances();
    } catch (err: any) {
      setMessage({
        type: 'error',
        text: err.response?.data?.error || err.response?.data?.detail || 'EC2 sync failed.',
      });
    } finally {
      setSyncing(false);
    }
  };

  return (
    <div className="space-y-6">
      <div className="p-5 rounded-xl bg-[#111726] border border-[#1e293b] flex flex-wrap items-center justify-between gap-4">
        <div className="flex items-center gap-3">
          <Cloud className="w-5 h-5 text-indigo-400" />
          <div>
            <h2 className="text-sm font-semibold text-white">AWS EC2 Inventory ({region})</h2>
            <p className="text-xs text-slate-400 font-mono">
              AWS Credentials: {awsConfigured ? 'Configured' : 'Not Configured'}
            </p>
          </div>
        </div>

        {canMutate && (
          <button
            onClick={handleSync}
            disabled={syncing}
            className="px-4 py-2 rounded-lg bg-indigo-600 hover:bg-indigo-500 text-white text-xs font-semibold flex items-center gap-2 transition disabled:opacity-50"
          >
            <RefreshCw className={`w-3.5 h-3.5 ${syncing ? 'animate-spin' : ''}`} />
            <span>{syncing ? 'Syncing AWS...' : 'Sync from AWS EC2'}</span>
          </button>
        )}
      </div>

      {message && (
        <div
          className={`p-3 rounded-lg border text-xs flex items-center gap-2 ${
            message.type === 'error'
              ? 'bg-rose-500/10 border-rose-500/30 text-rose-300'
              : 'bg-emerald-500/10 border-emerald-500/30 text-emerald-300'
          }`}
        >
          <AlertTriangle className="w-4 h-4 shrink-0" />
          <span>{message.text}</span>
        </div>
      )}

      <div className="p-5 rounded-xl bg-[#111726] border border-[#1e293b]">
        {loading ? (
          <p className="text-xs text-slate-400 font-mono">Loading inventory...</p>
        ) : instances.length === 0 ? (
          <p className="text-xs text-slate-400 font-mono">
            No EC2 instances recorded in MySQL. Provision via Terraform or click "Sync from AWS EC2".
          </p>
        ) : (
          <div className="overflow-x-auto">
            <table className="w-full text-left text-xs font-mono">
              <thead>
                <tr className="border-b border-[#1e293b] text-slate-400 uppercase text-[10px]">
                  <th className="py-2 px-3">Instance ID</th>
                  <th className="py-2 px-3">Name</th>
                  <th className="py-2 px-3">Type</th>
                  <th className="py-2 px-3">State</th>
                  <th className="py-2 px-3">Public IP</th>
                  <th className="py-2 px-3">Private IP</th>
                  <th className="py-2 px-3">AZ</th>
                  <th className="py-2 px-3">Est. $/hr</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-[#1e293b] text-slate-300">
                {instances.map((inst) => (
                  <tr key={inst.id}>
                    <td className="py-2.5 px-3 text-white">{inst.instance_id}</td>
                    <td className="py-2.5 px-3">{inst.name}</td>
                    <td className="py-2.5 px-3 text-indigo-300">{inst.instance_type}</td>
                    <td className="py-2.5 px-3">
                      <span
                        className={`px-2 py-0.5 rounded text-[10px] uppercase border ${
                          inst.state === 'running'
                            ? 'bg-emerald-500/15 text-emerald-300 border-emerald-500/30'
                            : inst.state === 'stopped'
                            ? 'bg-amber-500/15 text-amber-300 border-amber-500/30'
                            : 'bg-slate-800 text-slate-400 border-slate-700'
                        }`}
                      >
                        {inst.state}
                      </span>
                    </td>
                    <td className="py-2.5 px-3">{inst.public_ip || '-'}</td>
                    <td className="py-2.5 px-3">{inst.private_ip || '-'}</td>
                    <td className="py-2.5 px-3 text-slate-400">{inst.availability_zone || '-'}</td>
                    <td className="py-2.5 px-3 text-slate-400">
                      {inst.estimated_hourly_usd ? `$${inst.estimated_hourly_usd}` : '-'}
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
