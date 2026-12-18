import React, { useEffect, useState } from 'react';
import { apiClient } from '../api/client';
import { AuditLogEntry } from '../types/api';

export const AuditLogsPage: React.FC = () => {
  const [logs, setLogs] = useState<AuditLogEntry[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    apiClient
      .get<{ results: AuditLogEntry[] }>('/audit-logs/')
      .then((res) => setLogs(res.data.results || []))
      .finally(() => setLoading(false));
  }, []);

  if (loading) {
    return <div className="text-sm text-slate-400 font-mono">Loading audit logs...</div>;
  }

  return (
    <div className="p-5 rounded-xl bg-[#111726] border border-[#1e293b]">
      <h2 className="text-sm font-semibold text-white mb-4">Audit Logs</h2>
      <div className="overflow-x-auto">
        <table className="w-full text-left text-xs font-mono">
          <thead>
            <tr className="border-b border-[#1e293b] text-slate-400 uppercase text-[10px]">
              <th className="py-2 px-3">Time</th>
              <th className="py-2 px-3">User</th>
              <th className="py-2 px-3">Action</th>
              <th className="py-2 px-3">Resource</th>
              <th className="py-2 px-3">Status</th>
              <th className="py-2 px-3">IP</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-[#1e293b] text-slate-300">
            {logs.map((log) => (
              <tr key={log.id}>
                <td className="py-2 px-3 text-slate-400">{new Date(log.created_at).toLocaleString()}</td>
                <td className="py-2 px-3 text-white">{log.username}</td>
                <td className="py-2 px-3 text-indigo-300">{log.action}</td>
                <td className="py-2 px-3">{log.resource_type}</td>
                <td className="py-2 px-3">{log.status}</td>
                <td className="py-2 px-3 text-slate-400">{log.ip_address || '-'}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
};
