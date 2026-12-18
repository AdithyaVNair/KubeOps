import React, { useEffect, useState } from 'react';
import { Box, Play, Square, RotateCw, Terminal, RefreshCw, Hammer, AlertTriangle } from 'lucide-react';
import { apiClient } from '../api/client';
import { useAuth } from '../context/AuthContext';
import { DockerContainerItem, DockerImageItem } from '../types/api';

export const ContainersPage: React.FC = () => {
  const { user } = useAuth();
  const canMutate = user?.role === 'ADMIN' || user?.role === 'DEVOPS';

  const [dockerAvailable, setDockerAvailable] = useState(false);
  const [containers, setContainers] = useState<DockerContainerItem[]>([]);
  const [images, setImages] = useState<DockerImageItem[]>([]);
  const [error, setError] = useState<string | null>(null);
  const [logsOutput, setLogsOutput] = useState<{ name: string; logs: string } | null>(null);
  const [buildTag, setBuildTag] = useState('1.0.0');
  const [building, setBuilding] = useState(false);

  const loadContainers = async () => {
    setError(null);
    try {
      const res = await apiClient.get<{
        docker_available: boolean;
        error?: string;
        containers: DockerContainerItem[];
        images: DockerImageItem[];
      }>('/containers/');
      setDockerAvailable(res.data.docker_available);
      setContainers(res.data.containers || []);
      setImages(res.data.images || []);
      if (!res.data.docker_available && res.data.error) {
        setError(res.data.error);
      }
    } catch {
      setError('Failed to query Docker containers endpoint.');
    }
  };

  useEffect(() => {
    loadContainers();
  }, []);

  const handleAction = async (id: string, action: 'start' | 'stop' | 'restart') => {
    setError(null);
    try {
      await apiClient.post(`/containers/${id}/action/`, { action });
      await loadContainers();
    } catch (err: any) {
      setError(err.response?.data?.error || `Failed to ${action} container.`);
    }
  };

  const handleViewLogs = async (id: string, name: string) => {
    try {
      const res = await apiClient.get<{ logs: string }>(`/containers/${id}/logs/?tail=100`);
      setLogsOutput({ name, logs: res.data.logs || '(No logs)' });
    } catch {
      setError(`Failed to fetch logs for ${name}.`);
    }
  };

  const handleBuildSample = async () => {
    setBuilding(true);
    setError(null);
    try {
      const res = await apiClient.post<{ tag: string; logs: string }>('/containers/build-sample/', { tag: buildTag });
      setLogsOutput({ name: `build: ${res.data.tag}`, logs: res.data.logs });
      await loadContainers();
    } catch (err: any) {
      setError(err.response?.data?.error || 'Sample image build failed.');
    } finally {
      setBuilding(false);
    }
  };

  return (
    <div className="space-y-6">
      <div className="p-5 rounded-xl bg-[#111726] border border-[#1e293b] flex flex-wrap items-center justify-between gap-4">
        <div className="flex items-center gap-3">
          <Box className="w-5 h-5 text-cyan-400" />
          <div>
            <h2 className="text-sm font-semibold text-white">Docker Containers &amp; Images</h2>
            <p className="text-xs text-slate-400 font-mono">
              Docker Daemon: {dockerAvailable ? 'Connected' : 'Unavailable'}
            </p>
          </div>
        </div>

        <div className="flex items-center gap-2">
          {canMutate && (
            <div className="flex items-center gap-2">
              <input
                value={buildTag}
                onChange={(e) => setBuildTag(e.target.value)}
                placeholder="1.0.0"
                className="w-24 bg-[#0a0d14] border border-[#1e293b] rounded-lg px-2.5 py-1.5 text-xs text-white font-mono"
              />
              <button
                onClick={handleBuildSample}
                disabled={building || !dockerAvailable}
                className="px-3 py-1.5 rounded-lg bg-indigo-600 hover:bg-indigo-500 text-white text-xs font-semibold flex items-center gap-1.5 disabled:opacity-50"
              >
                <Hammer className="w-3.5 h-3.5" />
                <span>{building ? 'Building...' : 'Build Sample App'}</span>
              </button>
            </div>
          )}
          <button
            onClick={loadContainers}
            className="px-3 py-1.5 rounded-lg bg-[#0a0d14] hover:bg-slate-800 border border-[#1e293b] text-xs text-slate-300 flex items-center gap-1.5"
          >
            <RefreshCw className="w-3.5 h-3.5" />
            <span>Refresh</span>
          </button>
        </div>
      </div>

      {error && (
        <div className="p-3 rounded-lg bg-rose-500/10 border border-rose-500/30 text-rose-300 text-xs flex items-center gap-2">
          <AlertTriangle className="w-4 h-4 shrink-0" />
          <span>{error}</span>
        </div>
      )}

      {/* Containers Table */}
      <div className="p-5 rounded-xl bg-[#111726] border border-[#1e293b]">
        <h3 className="text-sm font-semibold text-white mb-3">Containers ({containers.length})</h3>
        {containers.length === 0 ? (
          <p className="text-xs text-slate-400 font-mono">No containers found on Docker host.</p>
        ) : (
          <div className="overflow-x-auto">
            <table className="w-full text-left text-xs font-mono">
              <thead>
                <tr className="border-b border-[#1e293b] text-slate-400 uppercase text-[10px]">
                  <th className="py-2 px-3">ID</th>
                  <th className="py-2 px-3">Name</th>
                  <th className="py-2 px-3">Image</th>
                  <th className="py-2 px-3">Status</th>
                  <th className="py-2 px-3 text-right">Actions</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-[#1e293b] text-slate-300">
                {containers.map((c) => (
                  <tr key={c.id}>
                    <td className="py-2.5 px-3 text-slate-400">{c.id}</td>
                    <td className="py-2.5 px-3 text-white font-semibold">{c.name}</td>
                    <td className="py-2.5 px-3 text-indigo-300">{c.image}</td>
                    <td className="py-2.5 px-3">
                      <span
                        className={`px-2 py-0.5 rounded text-[10px] uppercase border ${
                          c.status === 'running'
                            ? 'bg-emerald-500/15 text-emerald-300 border-emerald-500/30'
                            : 'bg-slate-800 text-slate-400 border-slate-700'
                        }`}
                      >
                        {c.status}
                      </span>
                    </td>
                    <td className="py-2.5 px-3 text-right space-x-1.5">
                      <button
                        onClick={() => handleViewLogs(c.id, c.name)}
                        title="View Logs"
                        className="p-1.5 rounded bg-slate-800 hover:bg-slate-700 text-slate-300"
                      >
                        <Terminal className="w-3.5 h-3.5" />
                      </button>
                      {canMutate && (
                        <>
                          <button
                            onClick={() => handleAction(c.id, 'start')}
                            title="Start"
                            className="p-1.5 rounded bg-emerald-600/20 hover:bg-emerald-600/30 text-emerald-300"
                          >
                            <Play className="w-3.5 h-3.5" />
                          </button>
                          <button
                            onClick={() => handleAction(c.id, 'restart')}
                            title="Restart"
                            className="p-1.5 rounded bg-indigo-600/20 hover:bg-indigo-600/30 text-indigo-300"
                          >
                            <RotateCw className="w-3.5 h-3.5" />
                          </button>
                          <button
                            onClick={() => handleAction(c.id, 'stop')}
                            title="Stop"
                            className="p-1.5 rounded bg-rose-600/20 hover:bg-rose-600/30 text-rose-300"
                          >
                            <Square className="w-3.5 h-3.5" />
                          </button>
                        </>
                      )}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </div>

      {/* Images + Logs */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <div className="p-5 rounded-xl bg-[#111726] border border-[#1e293b]">
          <h3 className="text-sm font-semibold text-white mb-3">Local Docker Images ({images.length})</h3>
          <div className="space-y-2 max-h-72 overflow-y-auto text-xs font-mono">
            {images.map((img) => (
              <div key={img.id} className="p-2.5 rounded-lg bg-[#0a0d14] border border-[#1e293b] flex justify-between">
                <span className="text-indigo-300 truncate">{img.tags.join(', ')}</span>
                <span className="text-slate-400 shrink-0 ml-2">{img.size_mb} MB</span>
              </div>
            ))}
          </div>
        </div>

        <div className="p-5 rounded-xl bg-[#090d16] border border-[#1e293b]">
          <div className="text-xs font-mono text-slate-300 pb-3 border-b border-[#1e293b]">
            {logsOutput ? `Logs: ${logsOutput.name}` : 'Select a container to inspect logs'}
          </div>
          <pre className="mt-3 text-xs font-mono text-slate-300 whitespace-pre-wrap overflow-auto max-h-72">
            {logsOutput ? logsOutput.logs : 'No container logs loaded.'}
          </pre>
        </div>
      </div>
    </div>
  );
};
