import React from 'react';
import { 
  ShieldAlert, 
  Activity, 
  Video, 
  Radio, 
  BarChart3, 
  History, 
  Sliders, 
  AlertTriangle, 
  LogIn, 
  LogOut, 
  User as UserIcon,
  PhoneCall
} from 'lucide-react';
import { User } from '../types';

interface NavbarProps {
  activeTab: string;
  setActiveTab: (tab: string) => void;
  currentUser: User | null;
  onLogout: () => void;
  onOpenSOS: () => void;
  activeIncidentsCount: number;
}

export const Navbar: React.FC<NavbarProps> = ({
  activeTab,
  setActiveTab,
  currentUser,
  onLogout,
  onOpenSOS,
  activeIncidentsCount,
}) => {
  const navItems = [
    { id: 'overview', label: 'Product Vision', icon: ShieldAlert },
    { id: 'dashboard', label: 'Command Center', icon: Activity, badge: activeIncidentsCount },
    { id: 'studio', label: 'AI Video Studio', icon: Video },
    { id: 'citizen', label: 'Citizen SOS & Safety', icon: PhoneCall },
    { id: 'telemetry', label: 'IoT Telemetry', icon: Radio },
    { id: 'analytics', label: 'Safety Analytics', icon: BarChart3 },
    { id: 'audit', label: 'Audit Trail', icon: History },
    { id: 'settings', label: 'Thresholds', icon: Sliders },
  ];

  return (
    <header className="sticky top-0 z-40 bg-[#0B0F17]/95 backdrop-blur border-b border-gray-800">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <div className="flex items-center justify-between h-16">
          {/* Logo & Live Status */}
          <div className="flex items-center gap-3 cursor-pointer" onClick={() => setActiveTab('overview')}>
            <div className="relative flex items-center justify-center w-10 h-10 rounded-xl bg-gradient-to-tr from-emerald-600 to-teal-400 text-white shadow-lg shadow-emerald-500/20">
              <ShieldAlert className="w-6 h-6" />
              <span className="absolute -top-1 -right-1 flex h-3 w-3">
                <span className="animate-ping absolute inline-flex h-full w-full rounded-full bg-emerald-400 opacity-75"></span>
                <span className="relative inline-flex rounded-full h-3 w-3 bg-emerald-500"></span>
              </span>
            </div>
            <div>
              <div className="flex items-center gap-2">
                <span className="text-lg font-bold tracking-tight text-white">JeevaRaksha <span className="text-emerald-400">AI</span></span>
                <span className="px-1.5 py-0.5 text-[10px] font-semibold uppercase tracking-wider rounded bg-emerald-950 text-emerald-300 border border-emerald-800">
                  LIVE SYSTEM
                </span>
              </div>
              <p className="text-xs text-gray-400">Smart Accident Detection & Response</p>
            </div>
          </div>

          {/* Navigation Links */}
          <nav className="hidden lg:flex items-center space-x-1">
            {navItems.map((item) => {
              const Icon = item.icon;
              const isActive = activeTab === item.id;
              return (
                <button
                  key={item.id}
                  onClick={() => setActiveTab(item.id)}
                  className={`flex items-center gap-2 px-3 py-1.5 text-xs font-medium rounded-lg transition-all ${
                    isActive
                      ? 'bg-gray-800 text-white border border-gray-700 shadow-sm'
                      : 'text-gray-400 hover:text-gray-200 hover:bg-gray-850'
                  }`}
                >
                  <Icon className={`w-3.5 h-3.5 ${isActive ? 'text-emerald-400' : 'text-gray-400'}`} />
                  <span>{item.label}</span>
                  {item.badge !== undefined && item.badge > 0 && (
                    <span className="px-1.5 py-0.2 text-[10px] font-bold rounded-full bg-red-500 text-white animate-pulse">
                      {item.badge}
                    </span>
                  )}
                </button>
              );
            })}
          </nav>

          {/* Action buttons & User profile */}
          <div className="flex items-center gap-3">
            {/* Quick SOS Trigger Button */}
            <button
              onClick={onOpenSOS}
              className="flex items-center gap-1.5 px-3 py-1.5 rounded-lg bg-gradient-to-r from-red-600 to-rose-600 hover:from-red-500 hover:to-rose-500 text-white text-xs font-bold shadow-lg shadow-red-600/30 transition-all active:scale-95"
            >
              <AlertTriangle className="w-4 h-4 animate-bounce" />
              <span>ONE-TAP SOS</span>
            </button>

            {currentUser ? (
              <div className="flex items-center gap-2 pl-2 border-l border-gray-800">
                <div className="flex flex-col items-end">
                  <span className="text-xs font-semibold text-gray-200">{currentUser.full_name.split(' ')[0]}</span>
                  <span className="text-[10px] px-1.5 py-0.2 rounded bg-gray-800 text-emerald-400 border border-gray-700">
                    {currentUser.role}
                  </span>
                </div>
                <button
                  onClick={onLogout}
                  title="Sign Out"
                  className="p-1.5 rounded-lg text-gray-400 hover:text-gray-200 hover:bg-gray-800 transition"
                >
                  <LogOut className="w-4 h-4" />
                </button>
              </div>
            ) : (
              <button
                onClick={() => setActiveTab('login')}
                className="flex items-center gap-1.5 px-3 py-1.5 rounded-lg bg-gray-800 hover:bg-gray-700 text-gray-200 text-xs font-medium border border-gray-700 transition"
              >
                <LogIn className="w-3.5 h-3.5 text-gray-400" />
                <span>Sign In</span>
              </button>
            )}
          </div>
        </div>

        {/* Mobile Navigation Row */}
        <div className="flex lg:hidden overflow-x-auto py-2 gap-2 border-t border-gray-800/80 no-scrollbar">
          {navItems.map((item) => {
            const Icon = item.icon;
            const isActive = activeTab === item.id;
            return (
              <button
                key={item.id}
                onClick={() => setActiveTab(item.id)}
                className={`flex items-center gap-1.5 px-2.5 py-1 text-xs whitespace-nowrap rounded-md ${
                  isActive ? 'bg-emerald-950 text-emerald-300 border border-emerald-700 font-medium' : 'text-gray-400 bg-gray-900'
                }`}
              >
                <Icon className="w-3 h-3" />
                <span>{item.label}</span>
              </button>
            );
          })}
        </div>
      </div>
    </header>
  );
};
