import React, { useState, useEffect } from 'react';
import { Navbar } from './components/Navbar';
import { EmergencySOSModal } from './components/EmergencySOSModal';
import { LandingPage } from './pages/LandingPage';
import { DashboardPage } from './pages/DashboardPage';
import { VideoStudioPage } from './pages/VideoStudioPage';
import { CitizenPortalPage } from './pages/CitizenPortalPage';
import { SensorTelemetryPage } from './pages/SensorTelemetryPage';
import { AnalyticsPage } from './pages/AnalyticsPage';
import { AuditLogsPage } from './pages/AuditLogsPage';
import { SettingsPage } from './pages/SettingsPage';
import { LoginPage } from './pages/LoginPage';
import { User, IncidentKPIs } from './types';
import { api } from './services/api';

export const App: React.FC = () => {
  const [activeTab, setActiveTab] = useState('overview');
  const [currentUser, setCurrentUser] = useState<User | null>(null);
  const [isSOSModalOpen, setIsSOSModalOpen] = useState(false);
  const [kpis, setKpis] = useState<IncidentKPIs | null>(null);

  const fetchUserAndKPIs = async () => {
    try {
      const token = localStorage.getItem('jeevaraksha_token');
      if (token) {
        const user = await api.getProfile();
        setCurrentUser(user);
      }
    } catch (e) {
      localStorage.removeItem('jeevaraksha_token');
      setCurrentUser(null);
    }

    try {
      const kpiData = await api.getKPIs();
      setKpis(kpiData);
    } catch (e) {
      console.error(e);
    }
  };

  useEffect(() => {
    fetchUserAndKPIs();
    const interval = setInterval(fetchUserAndKPIs, 10000);
    return () => clearInterval(interval);
  }, []);

  const handleLogout = () => {
    localStorage.removeItem('jeevaraksha_token');
    setCurrentUser(null);
    setActiveTab('overview');
  };

  return (
    <div className="min-h-screen bg-[#0B0F17] text-gray-100 flex flex-col selection:bg-emerald-500 selection:text-black">
      {/* Top Navbar */}
      <Navbar
        activeTab={activeTab}
        setActiveTab={setActiveTab}
        currentUser={currentUser}
        onLogout={handleLogout}
        onOpenSOS={() => setIsSOSModalOpen(true)}
        activeIncidentsCount={kpis?.active_incidents || 0}
      />

      {/* Main Viewport */}
      <main className="flex-1 max-w-7xl w-full mx-auto px-4 sm:px-6 lg:px-8 pt-6">
        {activeTab === 'overview' && (
          <LandingPage
            onNavigate={(tab) => setActiveTab(tab)}
            onOpenSOS={() => setIsSOSModalOpen(true)}
          />
        )}

        {activeTab === 'dashboard' && (
          <DashboardPage
            onNavigateToStudio={() => setActiveTab('studio')}
            onOpenSOS={() => setIsSOSModalOpen(true)}
          />
        )}

        {activeTab === 'studio' && (
          <VideoStudioPage
            onIncidentCreated={() => {
              fetchUserAndKPIs();
              setActiveTab('dashboard');
            }}
          />
        )}

        {activeTab === 'citizen' && (
          <CitizenPortalPage
            currentUser={currentUser}
            onOpenSOS={() => setIsSOSModalOpen(true)}
          />
        )}

        {activeTab === 'telemetry' && (
          <SensorTelemetryPage
            onIncidentCreated={() => {
              fetchUserAndKPIs();
              setActiveTab('dashboard');
            }}
          />
        )}

        {activeTab === 'analytics' && <AnalyticsPage />}

        {activeTab === 'audit' && <AuditLogsPage />}

        {activeTab === 'settings' && <SettingsPage currentUser={currentUser} />}

        {activeTab === 'login' && (
          <LoginPage
            onLoginSuccess={(user) => {
              setCurrentUser(user);
              setActiveTab('dashboard');
            }}
          />
        )}
      </main>

      {/* Global Emergency One-Tap SOS Modal */}
      <EmergencySOSModal
        isOpen={isSOSModalOpen}
        onClose={() => setIsSOSModalOpen(false)}
        onSOSTriggered={() => {
          fetchUserAndKPIs();
        }}
      />

      {/* Global Footer */}
      <footer className="border-t border-gray-800 bg-[#070A0F] py-6 text-center text-xs text-gray-500 font-mono">
        <div className="max-w-7xl mx-auto px-4 flex flex-col sm:flex-row items-center justify-between gap-2">
          <span>JeevaRaksha AI Safety Platform © 2026. All Rights Reserved.</span>
          <span>Engineered for Indian Roads & High-Density Mixed Traffic Safety.</span>
        </div>
      </footer>
    </div>
  );
};
