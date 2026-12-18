import React, { useEffect, useState } from 'react';
import { GitBranch, CheckCircle2, ShieldCheck, Layers } from 'lucide-react';
import { apiClient } from '../api/client';

interface DeploymentRecordItem {
  id: number;
  app_name: string;
  image: string;
  namespace: string;
  replicas: number;
  status: string;
  deployed_at: string;
}

const pipelineStages = [
  {
    id: 'backend-test',
    name: '1. Django Backend Tests',
    desc: 'Runs python manage.py check & unit tests (RBAC, Terraform, Ansible, Docker, K8s, Nagios, Recovery).',
  },
  {
    id: 'frontend-build',
    name: '2. React Frontend Build',
    desc: 'Validates TypeScript types (tsc -b) and builds production Vite bundle.',
  },
  {
    id: 'docker-and-iac-validate',
    name: '3. Terraform & Docker Validation',
    desc: 'Runs terraform validate and builds backend, frontend, and sample-app Docker images.',
  },
  {
    id: 'deploy-k3s',
    name: '4. Gated K3s Deployment',
    desc: 'Protected by GitHub "production" environment approval & GitHub Secrets (EC2_HOST, EC2_SSH_KEY).',
  },
];

export const CICDPage: React.FC = () => {
  const [deployments, setDeployments] = useState<DeploymentRecordItem[]>([]);

  useEffect(() => {
    apiClient
      .get<{ results: DeploymentRecordItem[] }>('/deployments/')
      .then((res) => setDeployments(res.data.results || []))
      .catch(() => setDeployments([]));
  }, []);

  return (
    <div className="space-y-6">
      <div className="p-5 rounded-xl bg-[#111726] border border-[#1e293b] flex items-center justify-between">
        <div className="flex items-center gap-3">
          <GitBranch className="w-5 h-5 text-blue-400" />
          <div>
            <h2 className="text-sm font-semibold text-white">GitHub Actions CI/CD Pipeline</h2>
            <p className="text-xs text-slate-400 font-mono">
              Workflow: .github/workflows/ci-cd.yml • Trigger: push / pull_request (main)
            </p>
          </div>
        </div>
        <span className="px-2.5 py-1 rounded bg-emerald-500/15 text-emerald-300 border border-emerald-500/30 text-xs font-mono flex items-center gap-1.5">
          <ShieldCheck className="w-3.5 h-3.5" />
          Secrets Gated
        </span>
      </div>

      {/* Pipeline Stages */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
        {pipelineStages.map((st) => (
          <div key={st.id} className="p-4 rounded-xl bg-[#111726] border border-[#1e293b] space-y-2">
            <div className="flex items-center gap-2 text-xs font-semibold text-white font-mono">
              <CheckCircle2 className="w-4 h-4 text-emerald-400 shrink-0" />
              <span>{st.name}</span>
            </div>
            <p className="text-xs text-slate-400 leading-relaxed">{st.desc}</p>
          </div>
        ))}
      </div>

      {/* Recorded Deployments */}
      <div className="p-5 rounded-xl bg-[#111726] border border-[#1e293b]">
        <div className="flex items-center gap-2 mb-3">
          <Layers className="w-4 h-4 text-indigo-400" />
          <h3 className="text-sm font-semibold text-white">Recorded Kubernetes Deployments ({deployments.length})</h3>
        </div>
        {deployments.length === 0 ? (
          <p className="text-xs text-slate-400 font-mono">No deployments recorded in MySQL yet.</p>
        ) : (
          <div className="overflow-x-auto">
            <table className="w-full text-left text-xs font-mono">
              <thead>
                <tr className="border-b border-[#1e293b] text-slate-400 uppercase text-[10px]">
                  <th className="py-2 px-3">App</th>
                  <th className="py-2 px-3">Namespace</th>
                  <th className="py-2 px-3">Image</th>
                  <th className="py-2 px-3">Replicas</th>
                  <th className="py-2 px-3">Status</th>
                  <th className="py-2 px-3">Deployed At</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-[#1e293b] text-slate-300">
                {deployments.map((d) => (
                  <tr key={d.id}>
                    <td className="py-2.5 px-3 text-white">{d.app_name}</td>
                    <td className="py-2.5 px-3">{d.namespace}</td>
                    <td className="py-2.5 px-3 text-indigo-300">{d.image}</td>
                    <td className="py-2.5 px-3">{d.replicas}</td>
                    <td className="py-2.5 px-3 text-emerald-400">{d.status}</td>
                    <td className="py-2.5 px-3 text-slate-400">
                      {new Date(d.deployed_at).toLocaleString()}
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
