import React from 'react';
import { LogOut, Shield, User as UserIcon } from 'lucide-react';
import { useAuth } from '../../context/AuthContext';
import { NavSection } from '../../types/api';

interface HeaderProps {
  activeSection: NavSection;
}

const sectionTitles: Record<NavSection, string> = {
  overview: 'Control Center Overview',
  infrastructure: 'AWS Infrastructure Inventory',
  terraform: 'Terraform Infrastructure Automation',
  ansible: 'Ansible Configuration Automation',
  puppet: 'Puppet Desired-State Management',
  containers: 'Docker Containerization',
  kubernetes: 'Kubernetes (K3s) Orchestration',
  monitoring: 'Nagios Core Monitoring',
  recovery: 'Incidents & Self-Healing Recovery',
  cicd: 'CI/CD (GitHub Actions)',
  'audit-logs': 'Security & Activity Audit Logs',
  settings: 'Platform Settings & RBAC',
};

export const Header: React.FC<HeaderProps> = ({ activeSection }) => {
  const { user, logout } = useAuth();

  const roleBadgeColor =
    user?.role === 'ADMIN'
      ? 'bg-indigo-500/20 text-indigo-300 border-indigo-500/30'
      : user?.role === 'DEVOPS'
      ? 'bg-emerald-500/20 text-emerald-300 border-emerald-500/30'
      : 'bg-slate-700/50 text-slate-300 border-slate-600';

  return (
    <header className="h-16 bg-[#0a0d14] border-b border-[#1e293b] px-6 flex items-center justify-between shrink-0">
      <div>
        <h1 className="text-base font-semibold text-white">{sectionTitles[activeSection]}</h1>
        <p className="text-xs text-slate-400">KubeOps REST API Control Plane</p>
      </div>

      <div className="flex items-center gap-4">
        {user && (
          <div className="flex items-center gap-3">
            <span className={`px-2 py-0.5 rounded text-xs font-mono border flex items-center gap-1 ${roleBadgeColor}`}>
              <Shield className="w-3 h-3" />
              {user.role}
            </span>
            <div className="flex items-center gap-2 text-xs text-slate-300">
              <UserIcon className="w-4 h-4 text-slate-400" />
              <span className="font-medium">{user.username}</span>
            </div>
            <button
              onClick={logout}
              className="px-3 py-1.5 rounded-lg bg-[#111726] hover:bg-slate-800 border border-[#1e293b] text-xs text-slate-300 flex items-center gap-1.5 transition"
            >
              <LogOut className="w-3.5 h-3.5" />
              <span>Sign Out</span>
            </button>
          </div>
        )}
      </div>
    </header>
  );
};
