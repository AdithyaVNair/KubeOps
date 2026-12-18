import React, { useState } from 'react';
import { AuthProvider, useAuth } from './context/AuthContext';
import { Sidebar } from './components/layout/Sidebar';
import { Header } from './components/layout/Header';
import { LoginPage } from './pages/LoginPage';
import { OverviewPage } from './pages/OverviewPage';
import { InfrastructurePage } from './pages/InfrastructurePage';
import { TerraformPage } from './pages/TerraformPage';
import { AnsiblePage } from './pages/AnsiblePage';
import { PuppetPage } from './pages/PuppetPage';
import { ContainersPage } from './pages/ContainersPage';
import { KubernetesPage } from './pages/KubernetesPage';
import { MonitoringPage } from './pages/MonitoringPage';
import { RecoveryPage } from './pages/RecoveryPage';
import { CICDPage } from './pages/CICDPage';
import { AuditLogsPage } from './pages/AuditLogsPage';
import { ModuleStatusPage } from './pages/ModuleStatusPage';
import { SettingsPage } from './pages/SettingsPage';
import { NavSection } from './types/api';

const AuthenticatedShell: React.FC = () => {
  const { isAuthenticated, isLoading } = useAuth();
  const [activeSection, setActiveSection] = useState<NavSection>('overview');

  if (isLoading) {
    return (
      <div className="min-h-screen bg-[#0a0d14] flex items-center justify-center text-sm text-slate-400 font-mono">
        Verifying session...
      </div>
    );
  }

  if (!isAuthenticated) {
    return <LoginPage />;
  }

  const renderSection = () => {
    switch (activeSection) {
      case 'overview':
        return <OverviewPage />;
      case 'infrastructure':
        return <InfrastructurePage />;
      case 'terraform':
        return <TerraformPage />;
      case 'ansible':
        return <AnsiblePage />;
      case 'puppet':
        return <PuppetPage />;
      case 'containers':
        return <ContainersPage />;
      case 'kubernetes':
        return <KubernetesPage />;
      case 'monitoring':
        return <MonitoringPage />;
      case 'recovery':
        return <RecoveryPage />;
      case 'cicd':
        return <CICDPage />;
      case 'audit-logs':
        return <AuditLogsPage />;
      case 'settings':
        return <SettingsPage />;
      default:
        return <OverviewPage />;
    }
  };

  return (
    <div className="flex h-screen w-screen overflow-hidden bg-[#0a0d14] text-slate-100">
      <Sidebar activeSection={activeSection} onSelect={setActiveSection} />
      <div className="flex-1 flex flex-col min-w-0 overflow-hidden">
        <Header activeSection={activeSection} />
        <main className="flex-1 overflow-y-auto p-6">
          <div className="max-w-7xl mx-auto">{renderSection()}</div>
        </main>
      </div>
    </div>
  );
};

export const App: React.FC = () => (
  <AuthProvider>
    <AuthenticatedShell />
  </AuthProvider>
);

export default App;
