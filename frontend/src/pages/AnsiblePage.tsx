import React, { useEffect, useState } from 'react';
import { Terminal, Play, RefreshCw, AlertTriangle } from 'lucide-react';
import { apiClient } from '../api/client';
import { useAuth } from '../context/AuthContext';
import { AnsibleJob, AnsiblePlaybookInfo, CloudInstance } from '../types/api';

export const AnsiblePage: React.FC = () => {
  const { user } = useAuth();
  const canMutate = user?.role === 'ADMIN' || user?.role === 'DEVOPS';

  const [playbooks, setPlaybooks] = useState<AnsiblePlaybookInfo[]>([]);
  const [ansibleInstalled, setAnsibleInstalled] = useState(false);
  const [sshConfigured, setSshConfigured] = useState(false);
  const [instances, setInstances] = useState<CloudInstance[]>([]);
  const [jobs, setJobs] = useState<AnsibleJob[]>([]);
  const [selectedJob, setSelectedJob] = useState<AnsibleJob | null>(null);

  const [selectedPlaybook, setSelectedPlaybook] = useState('ubuntu_init');
  const [targetHost, setTargetHost] = useState('');
  const [error, setError] = useState<string | null>(null);

  const loadData = async () => {
    try {
      const [pbRes, instRes, jobsRes] = await Promise.all([
        apiClient.get<{
          ansible_installed: boolean;
          ssh_key_configured: boolean;
          playbooks: AnsiblePlaybookInfo[];
        }>('/ansible/playbooks/'),
        apiClient.get<{ results: CloudInstance[] }>('/infrastructure/instances/'),
        apiClient.get<{ results: AnsibleJob[] }>('/ansible/jobs/'),
      ]);
      setPlaybooks(pbRes.data.playbooks);
      setAnsibleInstalled(pbRes.data.ansible_installed);
      setSshConfigured(pbRes.data.ssh_key_configured);
      setInstances(instRes.data.results || []);
      const jobList = jobsRes.data.results || [];
      setJobs(jobList);
      if (!selectedJob && jobList.length > 0) setSelectedJob(jobList[0]);
    } catch {
      setError('Failed to load Ansible playbooks and job history.');
    }
  };

  useEffect(() => {
    loadData();
  }, []);

  const handleExecute = async () => {
    setError(null);
    try {
      const res = await apiClient.post<AnsibleJob>('/ansible/execute/', {
        playbook: selectedPlaybook,
        target_host: targetHost,
      });
      setSelectedJob(res.data);
      await loadData();
    } catch (err: any) {
      setError(err.response?.data?.detail || JSON.stringify(err.response?.data) || 'Execution failed.');
    }
  };

  return (
    <div className="space-y-6">
      <div className="p-5 rounded-xl bg-[#111726] border border-[#1e293b] flex flex-wrap items-center justify-between gap-4">
        <div className="flex items-center gap-3">
          <Terminal className="w-5 h-5 text-rose-400" />
          <div>
            <h2 className="text-sm font-semibold text-white">Ansible Server Configuration Automation</h2>
            <p className="text-xs text-slate-400 font-mono">
              Ansible CLI: {ansibleInstalled ? 'Installed' : 'Not Found (WSL2/Linux required)'} • SSH Key:{' '}
              {sshConfigured ? 'Configured' : 'Not Configured'}
            </p>
          </div>
        </div>
        <button
          onClick={loadData}
          className="px-3 py-1.5 rounded-lg bg-[#0a0d14] hover:bg-slate-800 border border-[#1e293b] text-xs text-slate-300 flex items-center gap-1.5"
        >
          <RefreshCw className="w-3.5 h-3.5" />
          <span>Refresh</span>
        </button>
      </div>

      {error && (
        <div className="p-3 rounded-lg bg-rose-500/10 border border-rose-500/30 text-rose-300 text-xs flex items-center gap-2">
          <AlertTriangle className="w-4 h-4 shrink-0" />
          <span>{error}</span>
        </div>
      )}

      {canMutate && (
        <div className="p-5 rounded-xl bg-[#111726] border border-[#1e293b] space-y-4">
          <h3 className="text-xs font-semibold uppercase tracking-wider text-slate-400">
            Execute Predefined Playbook
          </h3>
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4 text-xs">
            <div>
              <label className="block text-slate-400 mb-1 font-mono">Playbook</label>
              <select
                value={selectedPlaybook}
                onChange={(e) => setSelectedPlaybook(e.target.value)}
                className="w-full bg-[#0a0d14] border border-[#1e293b] rounded-lg px-3 py-2 text-white font-mono"
              >
                {playbooks.map((pb) => (
                  <option key={pb.key} value={pb.key}>
                    {pb.name} ({pb.file})
                  </option>
                ))}
              </select>
            </div>

            <div>
              <label className="block text-slate-400 mb-1 font-mono">Target Server IP</label>
              <input
                value={targetHost}
                onChange={(e) => setTargetHost(e.target.value)}
                list="ec2-public-ips"
                placeholder="203.0.113.10"
                className="w-full bg-[#0a0d14] border border-[#1e293b] rounded-lg px-3 py-2 text-white font-mono"
              />
              <datalist id="ec2-public-ips">
                {instances
                  .filter((i) => i.public_ip)
                  .map((i) => (
                    <option key={i.id} value={i.public_ip || ''}>
                      {i.name} ({i.instance_id})
                    </option>
                  ))}
              </datalist>
            </div>
          </div>

          <div className="flex justify-end">
            <button
              onClick={handleExecute}
              className="px-4 py-2 rounded-lg bg-indigo-600 hover:bg-indigo-500 text-white text-xs font-semibold flex items-center gap-1.5"
            >
              <Play className="w-3.5 h-3.5" />
              <span>Run Playbook</span>
            </button>
          </div>
        </div>
      )}

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <div className="p-5 rounded-xl bg-[#111726] border border-[#1e293b]">
          <h3 className="text-sm font-semibold text-white mb-3">Playbook Execution History</h3>
          {jobs.length === 0 ? (
            <p className="text-xs text-slate-400 font-mono">No Ansible jobs executed yet.</p>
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
                    <div className="text-white font-semibold">{job.playbook_name}</div>
                    <div className="text-[10px] text-slate-400 mt-0.5">
                      Host: {job.target_server} • Duration: {job.duration_seconds ?? '-'}s • Failed tasks: {job.failed_tasks_count}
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

        <div className="p-5 rounded-xl bg-[#090d16] border border-[#1e293b]">
          <div className="text-xs font-mono text-slate-300 pb-3 border-b border-[#1e293b]">
            {selectedJob ? `Job #${selectedJob.id} (${selectedJob.playbook_name}) Output` : 'Select a job to view logs'}
          </div>
          <pre className="mt-3 text-xs font-mono text-slate-300 whitespace-pre-wrap overflow-auto max-h-96">
            {selectedJob ? selectedJob.output_logs || '(No output yet)' : 'No job selected.'}
          </pre>
        </div>
      </div>
    </div>
  );
};
