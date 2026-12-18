import React from 'react';
import { useAuth } from '../context/AuthContext';

export const SettingsPage: React.FC = () => {
  const { user } = useAuth();

  return (
    <div className="p-6 rounded-xl bg-[#111726] border border-[#1e293b] space-y-4">
      <h2 className="text-base font-semibold text-white">Account &amp; RBAC Profile</h2>
      {user && (
        <div className="grid grid-cols-1 sm:grid-cols-2 gap-4 text-xs font-mono">
          <div className="p-3 rounded-lg bg-[#0a0d14] border border-[#1e293b]">
            <span className="text-slate-400">Username:</span>{' '}
            <span className="text-white">{user.username}</span>
          </div>
          <div className="p-3 rounded-lg bg-[#0a0d14] border border-[#1e293b]">
            <span className="text-slate-400">Role:</span>{' '}
            <span className="text-indigo-300">{user.role}</span>
          </div>
          <div className="p-3 rounded-lg bg-[#0a0d14] border border-[#1e293b]">
            <span className="text-slate-400">Email:</span>{' '}
            <span className="text-white">{user.email || 'Not set'}</span>
          </div>
          <div className="p-3 rounded-lg bg-[#0a0d14] border border-[#1e293b]">
            <span className="text-slate-400">Active:</span>{' '}
            <span className="text-emerald-400">{user.is_active ? 'Yes' : 'No'}</span>
          </div>
        </div>
      )}
    </div>
  );
};
