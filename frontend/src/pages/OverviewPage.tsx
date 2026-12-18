import React, { useEffect, useState } from 'react';
import {
  Cloud,
  Server,
  Box,
  Layers,
  CheckCircle2,
  AlertTriangle,
  XCircle,
  RefreshCw,
} from 'lucide-react';
import { apiClient } from '../api/client';
import { DashboardOverviewResponse } from '../types/api';

const StatusPill: React.FC<{ status: string }> = ({ status }) => {
  const norm = status.toLowerCase();
  const styles =
    norm === 'connected' || norm === 'configured' || norm === 'available'
      ? 'bg-emerald-500/15 text-emerald-300 border-emerald-500/30'
      : norm === 'warning'
      ? 'bg-amber-500/15 text-amber-300 border-amber-500/30'
      : norm === 'critical'
      ? 'bg-rose-500/15 text-rose-300 border-rose-500/30'
      : 'bg-slate-800 text-slate-400 border-slate-700';

  return (
    <span className={`px-2 py-0.5 text-xs font-mono rounded border uppercase ${styles}`}>
      {status}
    </span>
  );
};

export const OverviewPage: React.FC = () => {
  const [data, setData] = useState<DashboardOverviewResponse | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  const fetchOverview = async () => {
    setLoading(true);
    setError(null);
    try {
      const res = await apiClient.get<DashboardOverviewResponse>('/dashboard/overview/');
      setData(res.data);
    } catch (err: any) {
      setError(err.response?.data?.detail || 'Failed to load dashboard overview from Django API.');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchOverview();
  }, []);

  if (loading) {
    return <div className="text-sm text-slate-400 font-mono">Loading overview from backend...</div>;
  }

  if (error || !data) {
    return (
      <div className="p-4 rounded-xl bg-rose-500/10 border border-rose-500/30 text-rose-300 text-sm">
        {error || 'No data returned.'}
      </div>
    );
  }

  const cards = [
    { label: 'Total EC2 Instances', value: data.overview_cards.total_ec2_instances, icon: Cloud },
    {
      label: 'Active K8s Nodes',
      value: data.overview_cards.active_kubernetes_nodes ?? 'Unavailable',
      icon: Server,
    },
    { label: 'Running Containers', value: data.overview_cards.running_containers, icon: Box },
    { label: 'Active Deployments', value: data.overview_cards.active_deployments, icon: Layers },
    { label: 'Healthy Services', value: data.overview_cards.healthy_services, icon: CheckCircle2 },
    { label: 'Critical Alerts', value: data.overview_cards.critical_alerts, icon: AlertTriangle },
    { label: 'Failed Automation Jobs', value: data.overview_cards.failed_automation_jobs, icon: XCircle },
  ];

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <p className="text-xs text-slate-400 font-mono">
          Live counts from MySQL &amp; configured integrations (unconfigured targets marked unavailable)
        </p>
        <button
          onClick={fetchOverview}
          className="px-3 py-1.5 rounded-lg bg-[#111726] hover:bg-slate-800 border border-[#1e293b] text-xs text-slate-300 flex items-center gap-1.5 transition"
        >
          <RefreshCw className="w-3.5 h-3.5" />
          <span>Refresh</span>
        </button>
      </div>

      {/* Overview Cards */}
      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
        {cards.map((c) => (
          <div key={c.label} className="p-4 rounded-xl bg-[#111726] border border-[#1e293b]">
            <div className="flex items-center justify-between mb-2">
              <span className="text-xs text-slate-400 uppercase font-medium">{c.label}</span>
              <c.icon className="w-4 h-4 text-indigo-400" />
            </div>
            <div className="text-2xl font-bold font-mono text-white">{c.value}</div>
          </div>
        ))}
      </div>

      {/* Integration Status & Infrastructure Telemetry */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <div className="p-5 rounded-xl bg-[#111726] border border-[#1e293b]">
          <h2 className="text-sm font-semibold text-white mb-4">Integration Connectivity</h2>
          <div className="space-y-3 text-xs font-mono">
            {Object.entries(data.integrations).map(([key, val]) => (
              <div key={key} className="flex items-center justify-between p-2.5 rounded-lg bg-[#0a0d14] border border-[#1e293b]">
                <span className="uppercase text-slate-300">{key}</span>
                <StatusPill status={val} />
              </div>
            ))}
          </div>
        </div>

        <div className="p-5 rounded-xl bg-[#111726] border border-[#1e293b]">
          <div className="flex items-center justify-between mb-4">
            <h2 className="text-sm font-semibold text-white">Infrastructure Telemetry</h2>
            <StatusPill status={data.infrastructure_telemetry.status} />
          </div>
          {data.infrastructure_telemetry.status === 'unavailable' ? (
            <div className="p-4 rounded-lg bg-[#0a0d14] border border-[#1e293b] text-xs text-slate-400">
              {data.infrastructure_telemetry.reason}
            </div>
          ) : (
            <div className="space-y-2 text-xs font-mono text-slate-300">
              <div>CPU: {data.infrastructure_telemetry.cpu_utilization_percent}%</div>
              <div>Memory: {data.infrastructure_telemetry.memory_utilization_percent}%</div>
              <div>Disk: {data.infrastructure_telemetry.disk_usage_percent}%</div>
            </div>
          )}
        </div>
      </div>

      {/* Recent Activity (Audit Logs) */}
      <div className="p-5 rounded-xl bg-[#111726] border border-[#1e293b]">
        <h2 className="text-sm font-semibold text-white mb-4">Recent Activity (Audit Trail)</h2>
        {data.recent_activity.length === 0 ? (
          <p className="text-xs text-slate-400 font-mono">No audit events recorded yet.</p>
        ) : (
          <div className="overflow-x-auto">
            <table className="w-full text-left text-xs font-mono">
              <thead>
                <tr className="border-b border-[#1e293b] text-slate-400 uppercase text-[10px]">
                  <th className="py-2 px-3">Timestamp</th>
                  <th className="py-2 px-3">Actor</th>
                  <th className="py-2 px-3">Action</th>
                  <th className="py-2 px-3">Resource</th>
                  <th className="py-2 px-3">Status</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-[#1e293b] text-slate-300">
                {data.recent_activity.map((ev) => (
                  <tr key={ev.id}>
                    <td className="py-2 px-3 text-slate-400">{new Date(ev.created_at).toLocaleString()}</td>
                    <td className="py-2 px-3 text-white">{ev.username}</td>
                    <td className="py-2 px-3 text-indigo-300">{ev.action}</td>
                    <td className="py-2 px-3">{ev.resource_type}</td>
                    <td className="py-2 px-3">
                      <StatusPill status={ev.status === 'SUCCESS' ? 'connected' : 'critical'} />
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
