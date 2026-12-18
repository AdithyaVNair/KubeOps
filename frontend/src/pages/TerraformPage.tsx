import React, { useEffect, useState } from 'react';
import { Layers, Play, Trash2, RefreshCw, AlertTriangle, Terminal } from 'lucide-react';
import { apiClient } from '../api/client';
import { useAuth } from '../context/AuthContext';
import { TerraformJob, TerraformPreflight } from '../types/api';

export const TerraformPage: React.FC = () => {
  const { user } = useAuth();
  const canMutate = user?.role === 'ADMIN' || user?.role === 'DEVOPS';

  const [preflight, setPreflight] = useState<TerraformPreflight | null>(null);
  const [jobs, setJobs] = useState<TerraformJob[]>([]);
  const [selectedJob, setSelectedJob] = useState<TerraformJob | null>(null);
  const [error, setError] = useState<string | null>(null);

  // Validated Terraform parameters
  const [workspace, setWorkspace] = useState('dev');
  const [instanceType, setInstanceType] = useState<'t2.micro' | 't3.micro' | 't3.small'>('t3.small');
  const [allowedSshCidr, setAllowedSshCidr] = useState('');
  const [allowedK8sCidr, setAllowedK8sCidr] = useState('');
  const [existingKeyName, setExistingKeyName] = useState('kubeops-key');
  const [confirmBillable, setConfirmBillable] = useState(false);

  const loadData = async () => {
    try {
      const [pfRes, jobsRes] = await Promise.all([
        apiClient.get<TerraformPreflight>('/terraform/preflight/'),
        apiClient.get<{ results: TerraformJob[] }>('/terraform/jobs/'),
      ]);
      setPreflight(pfRes.data);
      const list = jobsRes.data.results || [];
      setJobs(list);
      if (!selectedJob && list.length > 0) setSelectedJob(list[0]);
    } catch {
      setError('Failed to load Terraform preflight/jobs.');
    }
  };

  useEffect(() => {
    loadData();

    fetch('https://api.ipify.org?format=json')
      .then((res) => res.json())
      .then((data) => {
        if (data?.ip) {
          const cidr = `${data.ip}/32`;
          setAllowedSshCidr((prev) => prev || cidr);
          setAllowedK8sCidr((prev) => prev || cidr);
        }
      })
      .catch((err) => console.error('Failed to auto-detect public IP:', err));
  }, []);

  const runInit = async () => {
    setError(null);
    try {
      const res = await apiClient.post<TerraformJob>('/terraform/init/', { workspace });
      setSelectedJob(res.data);
      await loadData();
    } catch (err: any) {
      setError(err.response?.data?.detail || JSON.stringify(err.response?.data) || 'Init failed.');
    }
  };

  const runPlanOrApply = async (op: 'plan' | 'apply') => {
    setError(null);
    if (op === 'apply' && !confirmBillable) {
      setError('Check the billable operation confirmation box before running terraform apply.');
      return;
    }
    try {
      const res = await apiClient.post<TerraformJob>(`/terraform/${op}/`, {
        workspace,
        instance_type: instanceType,
        allowed_ssh_cidr: allowedSshCidr,
        allowed_control_plane_cidr: allowedK8sCidr,
        existing_key_name: existingKeyName,
        confirm_billable: op === 'apply' ? confirmBillable : false,
      });
      setSelectedJob(res.data);
      await loadData();
    } catch (err: any) {
      setError(err.response?.data?.detail || JSON.stringify(err.response?.data) || `${op} failed.`);
    }
  };

  const runDestroy = async () => {
    setError(null);
    const confirmed = window.confirm(
      `Confirm DESTROY for workspace "${workspace}"? This will terminate AWS EC2 resources in this workspace.`
    );
    if (!confirmed) return;

    try {
      const res = await apiClient.post<TerraformJob>('/terraform/destroy/', {
        workspace,
        confirm_destroy: true,
      });
      setSelectedJob(res.data);
      await loadData();
    } catch (err: any) {
      setError(err.response?.data?.detail || 'Destroy failed.');
    }
  };

  const est = preflight?.cost_estimates_usd?.[instanceType];

  return (
    <div className="space-y-6">
      {/* Preflight & Cost Protection Banner */}
      <div className="p-5 rounded-xl bg-[#111726] border border-[#1e293b] flex flex-wrap items-center justify-between gap-4">
        <div className="flex items-center gap-3">
          <Layers className="w-5 h-5 text-indigo-400" />
          <div>
            <h2 className="text-sm font-semibold text-white">Terraform Runner &amp; Cost Guardrails</h2>
            <p className="text-xs text-slate-400 font-mono">
              Terraform CLI: {preflight?.terraform_installed ? 'Installed' : 'Not Found'} • AWS Creds:{' '}
              {preflight?.aws_configured ? 'Configured' : 'Not Configured'}
            </p>
          </div>
        </div>

        <button
          onClick={loadData}
          className="px-3 py-1.5 rounded-lg bg-[#0a0d14] hover:bg-slate-800 border border-[#1e293b] text-xs text-slate-300 flex items-center gap-1.5"
        >
          <RefreshCw className="w-3.5 h-3.5" />
          <span>Refresh Jobs</span>
        </button>
      </div>

      {error && (
        <div className="p-3 rounded-lg bg-rose-500/10 border border-rose-500/30 text-rose-300 text-xs flex items-center gap-2">
          <AlertTriangle className="w-4 h-4 shrink-0" />
          <span>{error}</span>
        </div>
      )}

      {/* Parameters & Actions */}
      {canMutate && (
        <div className="p-5 rounded-xl bg-[#111726] border border-[#1e293b] space-y-4">
          <h3 className="text-xs font-semibold uppercase tracking-wider text-slate-400">
            Validated Provisioning Parameters (Single EC2 Ubuntu Node)
          </h3>

          <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-4 text-xs">
            <div>
              <label className="block text-slate-400 mb-1 font-mono">Workspace</label>
              <input
                value={workspace}
                onChange={(e) => setWorkspace(e.target.value)}
                className="w-full bg-[#0a0d14] border border-[#1e293b] rounded-lg px-3 py-2 text-white font-mono"
              />
            </div>

            <div>
              <label className="block text-slate-400 mb-1 font-mono">Instance Type (Allowlisted)</label>
              <select
                value={instanceType}
                onChange={(e) => setInstanceType(e.target.value as any)}
                className="w-full bg-[#0a0d14] border border-[#1e293b] rounded-lg px-3 py-2 text-white font-mono"
              >
                <option value="t3.small">t3.small (2 GB RAM - K3s Recommended)</option>
                <option value="t3.micro">t3.micro (1 GB RAM)</option>
                <option value="t2.micro">t2.micro (1 GB RAM)</option>
              </select>
            </div>

            <div>
              <label className="block text-slate-400 mb-1 font-mono">Existing AWS KeyPair Name</label>
              <input
                value={existingKeyName}
                onChange={(e) => setExistingKeyName(e.target.value)}
                placeholder="my-aws-keypair"
                className="w-full bg-[#0a0d14] border border-[#1e293b] rounded-lg px-3 py-2 text-white font-mono"
              />
            </div>

            <div>
              <label className="block text-slate-400 mb-1 font-mono">Allowed SSH CIDR (No 0.0.0.0/0)</label>
              <input
                value={allowedSshCidr}
                onChange={(e) => setAllowedSshCidr(e.target.value)}
                placeholder="203.0.113.10/32"
                className="w-full bg-[#0a0d14] border border-[#1e293b] rounded-lg px-3 py-2 text-white font-mono"
              />
            </div>

            <div>
              <label className="block text-slate-400 mb-1 font-mono">Allowed K3s/NRPE CIDR (No 0.0.0.0/0)</label>
              <input
                value={allowedK8sCidr}
                onChange={(e) => setAllowedK8sCidr(e.target.value)}
                placeholder="203.0.113.10/32"
                className="w-full bg-[#0a0d14] border border-[#1e293b] rounded-lg px-3 py-2 text-white font-mono"
              />
            </div>

            {est && (
              <div className="p-2.5 rounded-lg bg-[#0a0d14] border border-[#1e293b] font-mono text-[11px] text-amber-300">
                Est. Cost: ~${est.hourly_usd}/hr (~${est.monthly_est_usd}/mo). {est.free_tier_note}
              </div>
            )}
          </div>

          <div className="flex flex-wrap items-center justify-between gap-4 pt-3 border-t border-[#1e293b]">
            <label className="flex items-center gap-2 text-xs text-slate-300 cursor-pointer">
              <input
                type="checkbox"
                checked={confirmBillable}
                onChange={(e) => setConfirmBillable(e.target.checked)}
                className="rounded border-slate-600 bg-[#0a0d14]"
              />
              <span>I understand this may incur AWS charges and confirm running Terraform Apply.</span>
            </label>

            <div className="flex items-center gap-2">
              <button
                onClick={runInit}
                className="px-3 py-2 rounded-lg bg-slate-800 hover:bg-slate-700 text-xs font-semibold text-white"
              >
                Init
              </button>
              <button
                onClick={() => runPlanOrApply('plan')}
                className="px-3 py-2 rounded-lg bg-blue-600 hover:bg-blue-500 text-xs font-semibold text-white"
              >
                Plan
              </button>
              <button
                onClick={() => runPlanOrApply('apply')}
                className="px-3 py-2 rounded-lg bg-indigo-600 hover:bg-indigo-500 text-xs font-semibold text-white flex items-center gap-1"
              >
                <Play className="w-3.5 h-3.5" />
                <span>Apply</span>
              </button>
              <button
                onClick={runDestroy}
                className="px-3 py-2 rounded-lg bg-rose-600/20 hover:bg-rose-600/30 border border-rose-500/30 text-xs font-semibold text-rose-300 flex items-center gap-1"
              >
                <Trash2 className="w-3.5 h-3.5" />
                <span>Destroy</span>
              </button>
            </div>
          </div>
        </div>
      )}

      {/* Execution History + Logs */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <div className="p-5 rounded-xl bg-[#111726] border border-[#1e293b]">
          <h3 className="text-sm font-semibold text-white mb-3">Execution History</h3>
          {jobs.length === 0 ? (
            <p className="text-xs text-slate-400 font-mono">No Terraform jobs executed yet.</p>
          ) : (
            <div className="space-y-2">
              {jobs.map((job) => (
                <button
                  key={job.id}
                  onClick={() => setSelectedJob(job)}
                  className={`w-full text-left p-3 rounded-lg border text-xs font-mono flex items-center justify-between transition ${
                    selectedJob?.id === job.id
                      ? 'bg-indigo-600/15 border-indigo-500/40'
                      : 'bg-[#0a0d14] border-[#1e293b] hover:border-slate-700'
                  }`}
                >
                  <div>
                    <span className="text-white font-bold uppercase">{job.operation}</span>{' '}
                    <span className="text-slate-400">({job.workspace})</span>
                    <div className="text-[10px] text-slate-500 mt-0.5">
                      {new Date(job.started_at).toLocaleString()} • by {job.started_by_username}
                    </div>
                  </div>
                  <span
                    className={`px-2 py-0.5 rounded text-[10px] border ${
                      job.status === 'SUCCESS'
                        ? 'bg-emerald-500/15 text-emerald-300 border-emerald-500/30'
                        : job.status === 'FAILED'
                        ? 'bg-rose-500/15 text-rose-300 border-rose-500/30'
                        : 'bg-amber-500/15 text-amber-300 border-amber-500/30'
                    }`}
                  >
                    {job.status}
                  </span>
                </button>
              ))}
            </div>
          )}
        </div>

        <div className="p-5 rounded-xl bg-[#090d16] border border-[#1e293b] flex flex-col">
          <div className="flex items-center gap-2 text-xs font-mono text-slate-300 pb-3 border-b border-[#1e293b]">
            <Terminal className="w-4 h-4 text-indigo-400" />
            <span>
              {selectedJob
                ? `Job #${selectedJob.id} (${selectedJob.operation}) Output`
                : 'Select a job to view logs'}
            </span>
          </div>
          <pre className="mt-3 text-xs font-mono text-slate-300 whitespace-pre-wrap overflow-auto max-h-96">
            {selectedJob
              ? `${selectedJob.output_logs || ''}${
                  selectedJob.error_details ? `\n--- STDERR ---\n${selectedJob.error_details}` : ''
                }` || '(No output recorded yet)'
              : 'No job selected.'}
          </pre>
        </div>
      </div>
    </div>
  );
};
