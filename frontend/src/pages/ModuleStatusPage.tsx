import React, { useEffect, useState } from 'react';
import { apiClient } from '../api/client';

interface ModuleStatusPageProps {
  title: string;
  endpoint?: string;
  phaseNote: string;
}

export const ModuleStatusPage: React.FC<ModuleStatusPageProps> = ({ title, endpoint, phaseNote }) => {
  const [statusInfo, setStatusInfo] = useState<{ integration_status?: string; message?: string } | null>(null);

  useEffect(() => {
    if (!endpoint) return;
    apiClient
      .get(endpoint)
      .then((res) => setStatusInfo(res.data))
      .catch(() => setStatusInfo({ integration_status: 'unavailable', message: 'Endpoint unreachable.' }));
  }, [endpoint]);

  return (
    <div className="p-6 rounded-xl bg-[#111726] border border-[#1e293b] space-y-3">
      <div className="flex items-center justify-between">
        <h2 className="text-base font-semibold text-white">{title}</h2>
        <span className="px-2.5 py-0.5 text-xs font-mono rounded bg-slate-800 text-slate-300 border border-slate-700 uppercase">
          {statusInfo?.integration_status || 'pending'}
        </span>
      </div>
      <p className="text-sm text-slate-300">{statusInfo?.message || phaseNote}</p>
      <p className="text-xs text-slate-500 font-mono">{phaseNote}</p>
    </div>
  );
};
