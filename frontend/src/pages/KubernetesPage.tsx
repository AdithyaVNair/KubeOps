import React, { useEffect, useState } from 'react';
import { Server, Layers, RefreshCw, Plus, Minus, Trash2, Terminal, AlertTriangle, Rocket } from 'lucide-react';
import { apiClient } from '../api/client';
import { useAuth } from '../context/AuthContext';
import { K8sOverviewResponse } from '../types/api';

export const KubernetesPage: React.FC = () => {
  const { user } = useAuth();
  const canMutate = user?.role === 'ADMIN' || user?.role === 'DEVOPS';

  const [data, setData] = useState<K8sOverviewResponse | null>(null);
  const [activeTab, setActiveTab] = useState<'pods' | 'deployments' | 'nodes' | 'services'>('pods');
  const [error, setError] = useState<string | null>(null);
  const [infoMsg, setInfoMsg] = useState<string | null>(null);
  const [podLogs, setPodLogs] = useState<{ title: string; logs: string } | null>(null);

  // Deploy workflow form
  const [appName, setAppName] = useState('kubeops-sample-app');
  const [image, setImage] = useState('kubeops-sample-app:1.0.0');
  const [namespace, setNamespace] = useState('kubeops-apps');
  const [replicas, setReplicas] = useState(2);

  const loadK8s = async () => {
    setError(null);
    try {
      const res = await apiClient.get<K8sOverviewResponse>('/kubernetes/overview/');
      setData(res.data);
      if (!res.data.k8s_available && res.data.error) {
        setError(res.data.error);
      }
    } catch {
      setError('Failed to fetch Kubernetes cluster state.');
    }
  };

  useEffect(() => {
    loadK8s();
  }, []);

  const handleDeploy = async (e: React.FormEvent) => {
    e.preventDefault();
    setError(null);
    setInfoMsg(null);
    try {
      const res = await apiClient.post<{ action: string; app_name: string; namespace: string }>(
        '/kubernetes/deployments/',
        { app_name: appName, image, namespace, replicas }
      );
      setInfoMsg(`Deployment ${res.data.namespace}/${res.data.app_name} ${res.data.action}.`);
      await loadK8s();
    } catch (err: any) {
      setError(err.response?.data?.error || JSON.stringify(err.response?.data) || 'Deployment failed.');
    }
  };

  const handleScale = async (ns: string, name: string, newReplicas: number) => {
    if (newReplicas < 1 || newReplicas > 10) return;
    setError(null);
    try {
      await apiClient.post('/kubernetes/scale/', { namespace: ns, name, replicas: newReplicas });
      setInfoMsg(`Scaled ${ns}/${name} to ${newReplicas} replica(s).`);
      await loadK8s();
    } catch (err: any) {
      setError(err.response?.data?.error || 'Scaling failed.');
    }
  };

  const handleDeletePod = async (ns: string, name: string) => {
    setError(null);
    setInfoMsg(null);
    try {
      await apiClient.post(`/kubernetes/pods/${ns}/${name}/delete/`);
      setInfoMsg(`Deleted pod ${ns}/${name}. K3s ReplicaSet will automatically recreate it (pod self-healing). Refresh in a few seconds to observe.`);
      await loadK8s();
    } catch (err: any) {
      setError(err.response?.data?.error || 'Pod deletion failed.');
    }
  };

  const handlePodLogs = async (ns: string, name: string) => {
    try {
      const res = await apiClient.get<{ logs: string }>(`/kubernetes/pods/${ns}/${name}/logs/?tail=100`);
      setPodLogs({ title: `${ns}/${name}`, logs: res.data.logs || '(No logs)' });
    } catch {
      setError(`Failed to fetch logs for ${ns}/${name}.`);
    }
  };

  return (
    <div className="space-y-6">
      <div className="p-5 rounded-xl bg-[#111726] border border-[#1e293b] flex flex-wrap items-center justify-between gap-4">
        <div className="flex items-center gap-3">
          <Server className="w-5 h-5 text-blue-400" />
          <div>
            <h2 className="text-sm font-semibold text-white">Kubernetes (K3s) Cluster</h2>
            <p className="text-xs text-slate-400 font-mono">
              Cluster Connection: {data?.k8s_available ? 'Connected' : 'Unavailable'}
            </p>
          </div>
        </div>
        <button
          onClick={loadK8s}
          className="px-3 py-1.5 rounded-lg bg-[#0a0d14] hover:bg-slate-800 border border-[#1e293b] text-xs text-slate-300 flex items-center gap-1.5"
        >
          <RefreshCw className="w-3.5 h-3.5" />
          <span>Refresh Cluster</span>
        </button>
      </div>

      {error && (
        <div className="p-3 rounded-lg bg-rose-500/10 border border-rose-500/30 text-rose-300 text-xs flex items-center gap-2">
          <AlertTriangle className="w-4 h-4 shrink-0" />
          <span>{error}</span>
        </div>
      )}

      {infoMsg && (
        <div className="p-3 rounded-lg bg-emerald-500/10 border border-emerald-500/30 text-emerald-300 text-xs">
          {infoMsg}
        </div>
      )}

      {/* Deploy Workflow */}
      {canMutate && (
        <form onSubmit={handleDeploy} className="p-5 rounded-xl bg-[#111726] border border-[#1e293b] space-y-4">
          <h3 className="text-xs font-semibold uppercase tracking-wider text-slate-400">
            Deploy Application to K3s (with Liveness/Readiness Probes &amp; Resource Limits)
          </h3>
          <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-3 text-xs font-mono">
            <input
              value={appName}
              onChange={(e) => setAppName(e.target.value)}
              placeholder="app-name"
              required
              className="bg-[#0a0d14] border border-[#1e293b] rounded-lg px-3 py-2 text-white"
            />
            <input
              value={image}
              onChange={(e) => setImage(e.target.value)}
              placeholder="image:tag"
              required
              className="bg-[#0a0d14] border border-[#1e293b] rounded-lg px-3 py-2 text-white"
            />
            <input
              value={namespace}
              onChange={(e) => setNamespace(e.target.value)}
              placeholder="namespace"
              required
              className="bg-[#0a0d14] border border-[#1e293b] rounded-lg px-3 py-2 text-white"
            />
            <div className="flex items-center gap-2">
              <input
                type="number"
                min={1}
                max={10}
                value={replicas}
                onChange={(e) => setReplicas(Number(e.target.value))}
                className="w-20 bg-[#0a0d14] border border-[#1e293b] rounded-lg px-3 py-2 text-white"
              />
              <button
                type="submit"
                disabled={!data?.k8s_available}
                className="flex-1 py-2 px-3 rounded-lg bg-indigo-600 hover:bg-indigo-500 text-white font-sans font-semibold flex items-center justify-center gap-1.5 disabled:opacity-50"
              >
                <Rocket className="w-3.5 h-3.5" />
                <span>Deploy</span>
              </button>
            </div>
          </div>
        </form>
      )}

      {/* Tabs */}
      <div className="flex gap-2 border-b border-[#1e293b] pb-2">
        {(['pods', 'deployments', 'nodes', 'services'] as const).map((t) => (
          <button
            key={t}
            onClick={() => setActiveTab(t)}
            className={`px-3 py-1.5 rounded-lg text-xs font-semibold capitalize ${
              activeTab === t ? 'bg-indigo-600 text-white' : 'text-slate-400 hover:text-white'
            }`}
          >
            {t} ({data ? data[t].length : 0})
          </button>
        ))}
      </div>

      {/* Pods */}
      {activeTab === 'pods' && (
        <div className="p-5 rounded-xl bg-[#111726] border border-[#1e293b]">
          <div className="overflow-x-auto">
            <table className="w-full text-left text-xs font-mono">
              <thead>
                <tr className="border-b border-[#1e293b] text-slate-400 uppercase text-[10px]">
                  <th className="py-2 px-3">Pod</th>
                  <th className="py-2 px-3">Namespace</th>
                  <th className="py-2 px-3">Phase</th>
                  <th className="py-2 px-3">Restarts</th>
                  <th className="py-2 px-3">Node</th>
                  <th className="py-2 px-3 text-right">Actions</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-[#1e293b] text-slate-300">
                {(data?.pods || []).map((p) => (
                  <tr key={`${p.namespace}/${p.name}`}>
                    <td className="py-2.5 px-3 text-white">{p.name}</td>
                    <td className="py-2.5 px-3">{p.namespace}</td>
                    <td className="py-2.5 px-3">{p.phase}</td>
                    <td className="py-2.5 px-3">{p.restarts}</td>
                    <td className="py-2.5 px-3 text-slate-400">{p.node_name || '-'}</td>
                    <td className="py-2.5 px-3 text-right space-x-1.5">
                      <button
                        onClick={() => handlePodLogs(p.namespace, p.name)}
                        title="Pod Logs"
                        className="p-1.5 rounded bg-slate-800 hover:bg-slate-700 text-slate-300"
                      >
                        <Terminal className="w-3.5 h-3.5" />
                      </button>
                      {canMutate && (
                        <button
                          onClick={() => handleDeletePod(p.namespace, p.name)}
                          title="Delete Pod (Test Self-Healing)"
                          className="p-1.5 rounded bg-rose-600/20 hover:bg-rose-600/30 text-rose-300"
                        >
                          <Trash2 className="w-3.5 h-3.5" />
                        </button>
                      )}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      )}

      {/* Deployments */}
      {activeTab === 'deployments' && (
        <div className="p-5 rounded-xl bg-[#111726] border border-[#1e293b] space-y-3">
          {(data?.deployments || []).map((d) => (
            <div
              key={`${d.namespace}/${d.name}`}
              className="p-3 rounded-lg bg-[#0a0d14] border border-[#1e293b] flex items-center justify-between text-xs font-mono"
            >
              <div>
                <div className="text-white font-semibold">
                  {d.namespace}/{d.name}
                </div>
                <div className="text-slate-400">{d.image}</div>
              </div>
              <div className="flex items-center gap-3">
                <span>
                  {d.ready_replicas}/{d.replicas} Ready
                </span>
                {canMutate && (
                  <div className="flex items-center gap-1">
                    <button
                      onClick={() => handleScale(d.namespace, d.name, d.replicas - 1)}
                      className="p-1 rounded bg-slate-800 hover:bg-slate-700"
                    >
                      <Minus className="w-3 h-3" />
                    </button>
                    <button
                      onClick={() => handleScale(d.namespace, d.name, d.replicas + 1)}
                      className="p-1 rounded bg-slate-800 hover:bg-slate-700"
                    >
                      <Plus className="w-3 h-3" />
                    </button>
                  </div>
                )}
              </div>
            </div>
          ))}
        </div>
      )}

      {/* Nodes */}
      {activeTab === 'nodes' && (
        <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
          {(data?.nodes || []).map((n) => (
            <div key={n.name} className="p-4 rounded-xl bg-[#111726] border border-[#1e293b] text-xs font-mono">
              <div className="flex justify-between text-white font-semibold mb-1">
                <span>{n.name}</span>
                <span className={n.status === 'Ready' ? 'text-emerald-400' : 'text-rose-400'}>{n.status}</span>
              </div>
              <div className="text-slate-400">
                Roles: {n.roles.join(', ')} • Kubelet: {n.kubelet_version}
              </div>
            </div>
          ))}
        </div>
      )}

      {/* Services */}
      {activeTab === 'services' && (
        <div className="p-5 rounded-xl bg-[#111726] border border-[#1e293b]">
          <div className="space-y-2 text-xs font-mono">
            {(data?.services || []).map((s) => (
              <div key={`${s.namespace}/${s.name}`} className="p-2.5 rounded-lg bg-[#0a0d14] border border-[#1e293b] flex justify-between">
                <span className="text-white">{s.namespace}/{s.name} ({s.type})</span>
                <span className="text-slate-400">{s.cluster_ip} • {s.ports}</span>
              </div>
            ))}
          </div>
        </div>
      )}

      {/* Pod Logs */}
      {podLogs && (
        <div className="p-5 rounded-xl bg-[#090d16] border border-[#1e293b]">
          <div className="text-xs font-mono text-slate-300 pb-2 border-b border-[#1e293b] flex items-center gap-2">
            <Layers className="w-4 h-4 text-indigo-400" />
            <span>Pod Logs: {podLogs.title}</span>
          </div>
          <pre className="mt-3 text-xs font-mono text-slate-300 whitespace-pre-wrap max-h-64 overflow-auto">
            {podLogs.logs}
          </pre>
        </div>
      )}
    </div>
  );
};
