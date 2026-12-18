import React, { useEffect, useState } from 'react';
import { Activity, RefreshCw, AlertTriangle } from 'lucide-react';
import { apiClient } from '../api/client';
import { useAuth } from '../context/AuthContext';
import { MonitoredHostItem, MonitoredServiceItem } from '../types/api';

const stateBadgeClass = (state: string) => {
  const s = state.toUpperCase();
  if (s === 'OK' || s === 'UP') return 'bg-emerald-500/15 text-emerald-300 border-emerald-500/30';
  if (s === 'WARNING') return 'bg-amber-500/15 text-amber-300 border-amber-500/30';
  if (s === 'CRITICAL' || s === 'DOWN') return 'bg-rose-500/15 text-rose-300 border-rose-500/30';
  return 'bg-slate-800 text-slate-400 border-slate-700';
};

export const MonitoringPage: React.FC = () => {
  const { user } = useAuth();
  const canMutate = user?.role === 'ADMIN' || user?.role === 'DEVOPS';

  const [configured, setConfigured] = useState(false);
  const [hosts, setHosts] = useState<MonitoredHostItem[]>([]);
  const [services, setServices] = useState<MonitoredServiceItem[]>([]);
  const [message, setMessage] = useState<string | null>(null);

  const loadMonitoring = async () => {
    try {
      const [hostsRes, svcsRes] = await Promise.all([
        apiClient.get<{ nagios_configured: boolean; results: MonitoredHostItem[] }>('/monitoring/hosts/'),
        apiClient.get<{ nagios_configured: boolean; results: MonitoredServiceItem[] }>('/monitoring/services/'),
      ]);
      setConfigured(hostsRes.data.nagios_configured);
      setHosts(hostsRes.data.results || []);
      setServices(svcsRes.data.results || []);
    } catch {
      setMessage('Failed to load Nagios monitoring data.');
    }
  };

  useEffect(() => {
    loadMonitoring();
  }, []);

  const handleSync = async () => {
    setMessage(null);
    try {
      const res = await apiClient.post<{
        hosts_synced: number;
        services_synced: number;
        incidents_created: number;
      }>('/monitoring/sync/');
      setMessage(
        `Synced ${res.data.hosts_synced} host(s), ${res.data.services_synced} service(s), created ${res.data.incidents_created} incident(s).`
      );
      await loadMonitoring();
    } catch (err: any) {
      setMessage(err.response?.data?.error || 'Nagios sync failed.');
    }
  };

  return (
    <div className="space-y-6">
      <div className="p-5 rounded-xl bg-[#111726] border border-[#1e293b] flex flex-wrap items-center justify-between gap-4">
        <div className="flex items-center gap-3">
          <Activity className="w-5 h-5 text-emerald-400" />
          <div>
            <h2 className="text-sm font-semibold text-white">Nagios Core Host &amp; Service Monitoring</h2>
            <p className="text-xs text-slate-400 font-mono">
              Nagios status.dat: {configured ? 'Configured' : 'Not Configured (set NAGIOS_STATUS_DAT_PATH)'}
            </p>
          </div>
        </div>

        {canMutate && (
          <button
            onClick={handleSync}
            className="px-4 py-2 rounded-lg bg-indigo-600 hover:bg-indigo-500 text-white text-xs font-semibold flex items-center gap-1.5"
          >
            <RefreshCw className="w-3.5 h-3.5" />
            <span>Sync Nagios Status</span>
          </button>
        )}
      </div>

      {message && (
        <div className="p-3 rounded-lg bg-amber-500/10 border border-amber-500/30 text-amber-300 text-xs flex items-center gap-2">
          <AlertTriangle className="w-4 h-4 shrink-0" />
          <span>{message}</span>
        </div>
      )}

      {/* Hosts */}
      <div className="p-5 rounded-xl bg-[#111726] border border-[#1e293b]">
        <h3 className="text-sm font-semibold text-white mb-3">Monitored Hosts ({hosts.length})</h3>
        {hosts.length === 0 ? (
          <p className="text-xs text-slate-400 font-mono">No monitored hosts synced yet.</p>
        ) : (
          <div className="overflow-x-auto">
            <table className="w-full text-left text-xs font-mono">
              <thead>
                <tr className="border-b border-[#1e293b] text-slate-400 uppercase text-[10px]">
                  <th className="py-2 px-3">Hostname</th>
                  <th className="py-2 px-3">Address</th>
                  <th className="py-2 px-3">Status</th>
                  <th className="py-2 px-3">Last Check</th>
                  <th className="py-2 px-3">Output</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-[#1e293b] text-slate-300">
                {hosts.map((h) => (
                  <tr key={h.id}>
                    <td className="py-2.5 px-3 text-white">{h.hostname}</td>
                    <td className="py-2.5 px-3">{h.address}</td>
                    <td className="py-2.5 px-3">
                      <span className={`px-2 py-0.5 rounded text-[10px] border ${stateBadgeClass(h.status)}`}>
                        {h.status}
                      </span>
                    </td>
                    <td className="py-2.5 px-3 text-slate-400">
                      {h.last_check ? new Date(h.last_check).toLocaleString() : '-'}
                    </td>
                    <td className="py-2.5 px-3 text-slate-400 truncate max-w-md">{h.plugin_output}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </div>

      {/* Services */}
      <div className="p-5 rounded-xl bg-[#111726] border border-[#1e293b]">
        <h3 className="text-sm font-semibold text-white mb-3">Monitored Services ({services.length})</h3>
        {services.length === 0 ? (
          <p className="text-xs text-slate-400 font-mono">No monitored services synced yet.</p>
        ) : (
          <div className="overflow-x-auto">
            <table className="w-full text-left text-xs font-mono">
              <thead>
                <tr className="border-b border-[#1e293b] text-slate-400 uppercase text-[10px]">
                  <th className="py-2 px-3">Host</th>
                  <th className="py-2 px-3">Service</th>
                  <th className="py-2 px-3">State</th>
                  <th className="py-2 px-3">Last Check</th>
                  <th className="py-2 px-3">Plugin Output</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-[#1e293b] text-slate-300">
                {services.map((s) => (
                  <tr key={s.id}>
                    <td className="py-2.5 px-3 text-white">{s.host__hostname}</td>
                    <td className="py-2.5 px-3 text-indigo-300">{s.service_name}</td>
                    <td className="py-2.5 px-3">
                      <span className={`px-2 py-0.5 rounded text-[10px] border ${stateBadgeClass(s.status)}`}>
                        {s.status}
                      </span>
                    </td>
                    <td className="py-2.5 px-3 text-slate-400">
                      {s.last_check ? new Date(s.last_check).toLocaleString() : '-'}
                    </td>
                    <td className="py-2.5 px-3 text-slate-400 truncate max-w-md">{s.plugin_output}</td>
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
