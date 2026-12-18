import React from 'react';
import {
  LayoutDashboard,
  Cloud,
  Layers,
  Terminal,
  ShieldCheck,
  Box,
  Server,
  Activity,
  HeartPulse,
  GitBranch,
  ScrollText,
  Settings,
} from 'lucide-react';
import { NavSection } from '../../types/api';

interface SidebarProps {
  activeSection: NavSection;
  onSelect: (section: NavSection) => void;
}

const navItems: { id: NavSection; label: string; icon: React.ComponentType<{ className?: string }> }[] = [
  { id: 'overview', label: 'Overview', icon: LayoutDashboard },
  { id: 'infrastructure', label: 'Infrastructure', icon: Cloud },
  { id: 'terraform', label: 'Terraform', icon: Layers },
  { id: 'ansible', label: 'Ansible', icon: Terminal },
  { id: 'puppet', label: 'Puppet', icon: ShieldCheck },
  { id: 'containers', label: 'Containers', icon: Box },
  { id: 'kubernetes', label: 'Kubernetes', icon: Server },
  { id: 'monitoring', label: 'Monitoring', icon: Activity },
  { id: 'recovery', label: 'Incidents & Recovery', icon: HeartPulse },
  { id: 'cicd', label: 'CI/CD', icon: GitBranch },
  { id: 'audit-logs', label: 'Activity Logs', icon: ScrollText },
  { id: 'settings', label: 'Settings', icon: Settings },
];

export const Sidebar: React.FC<SidebarProps> = ({ activeSection, onSelect }) => {
  return (
    <aside className="w-64 bg-[#0d121f] border-r border-[#1e293b] flex flex-col h-screen shrink-0 select-none">
      <div className="p-4 border-b border-[#1e293b] flex items-center gap-3">
        <div className="w-9 h-9 rounded-lg bg-blue-600/20 border border-blue-500/40 flex items-center justify-center text-blue-400 font-bold text-sm">
          KO
        </div>
        <div>
          <div className="font-bold text-base text-white tracking-tight">KubeOps</div>
          <div className="text-[11px] text-slate-400">Infrastructure Control</div>
        </div>
      </div>

      <nav className="flex-1 overflow-y-auto px-3 py-4 space-y-1">
        {navItems.map((item) => {
          const isActive = activeSection === item.id;
          return (
            <button
              key={item.id}
              onClick={() => onSelect(item.id)}
              className={`w-full flex items-center gap-3 px-3 py-2 rounded-lg text-sm font-medium transition ${
                isActive
                  ? 'bg-indigo-600/20 text-white border border-indigo-500/40'
                  : 'text-slate-400 hover:text-slate-200 hover:bg-[#141b2d] border border-transparent'
              }`}
            >
              <item.icon className={`w-4 h-4 ${isActive ? 'text-indigo-400' : 'text-slate-400'}`} />
              <span>{item.label}</span>
            </button>
          );
        })}
      </nav>

      <div className="p-3 border-t border-[#1e293b] text-[11px] text-slate-500 font-mono text-center">
        Automate → Provision → Recover
      </div>
    </aside>
  );
};
