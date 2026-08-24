import React, { useState } from 'react';
import { ShieldAlert, LogIn, Lock, Mail, UserCheck, Shield, HeartHandshake } from 'lucide-react';
import { api } from '../services/api';
import { User } from '../types';

interface LoginPageProps {
  onLoginSuccess: (user: User, token: string) => void;
}

export const LoginPage: React.FC<LoginPageProps> = ({ onLoginSuccess }) => {
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [isLoading, setIsLoading] = useState(false);
  const [errorMsg, setErrorMsg] = useState('');

  const handleLogin = async (e: React.FormEvent) => {
    e.preventDefault();
    setIsLoading(true);
    setErrorMsg('');
    try {
      const data = await api.login(email, password);
      localStorage.setItem('jeevaraksha_token', data.access_token);
      const userProfile = await api.getProfile();
      onLoginSuccess(userProfile, data.access_token);
    } catch (err: any) {
      setErrorMsg(err.response?.data?.detail || 'Invalid email or password');
    } finally {
      setIsLoading(false);
    }
  };

  const handleQuickLogin = (demoEmail: string, demoPass: string) => {
    setEmail(demoEmail);
    setPassword(demoPass);
    setIsLoading(true);
    api.login(demoEmail, demoPass).then(async (data) => {
      localStorage.setItem('jeevaraksha_token', data.access_token);
      const userProfile = await api.getProfile();
      onLoginSuccess(userProfile, data.access_token);
    }).catch((err) => {
      setErrorMsg(err.response?.data?.detail || 'Demo login failed');
    }).finally(() => {
      setIsLoading(false);
    });
  };

  return (
    <div className="max-w-md mx-auto py-12 px-4 sm:px-6">
      <div className="p-8 rounded-3xl bg-gray-900 border border-gray-800 shadow-2xl space-y-6">
        <div className="text-center space-y-2">
          <div className="mx-auto w-12 h-12 rounded-2xl bg-gradient-to-tr from-emerald-600 to-teal-400 flex items-center justify-center text-white shadow-lg shadow-emerald-500/20">
            <ShieldAlert className="w-7 h-7" />
          </div>
          <h2 className="text-2xl font-bold text-white">Sign In to JeevaRaksha AI</h2>
          <p className="text-xs text-gray-400">Select a pre-configured demo account or enter credentials</p>
        </div>

        {/* 1-CLICK DEMO ACCOUNTS */}
        <div className="space-y-2.5">
          <span className="block text-[11px] font-mono font-bold text-gray-400 uppercase tracking-wider">
            Quick 1-Click Role Switchers:
          </span>

          <div
            onClick={() => handleQuickLogin('operator@jeevaraksha.ai', 'operator123')}
            className="p-3 rounded-xl bg-gray-950 border border-amber-800/40 hover:border-amber-500 cursor-pointer transition flex items-center justify-between"
          >
            <div className="flex items-center gap-2.5">
              <div className="p-1.5 rounded-lg bg-amber-950 text-amber-400 border border-amber-800">
                <Shield className="w-4 h-4" />
              </div>
              <div className="text-left">
                <span className="text-xs font-bold text-gray-200 block">EOC Senior Dispatcher</span>
                <span className="text-[10px] text-gray-400">operator@jeevaraksha.ai</span>
              </div>
            </div>
            <span className="text-[10px] px-2 py-0.5 rounded bg-amber-950 text-amber-300 font-mono font-bold border border-amber-800">
              OPERATOR
            </span>
          </div>

          <div
            onClick={() => handleQuickLogin('admin@jeevaraksha.ai', 'admin123')}
            className="p-3 rounded-xl bg-gray-950 border border-purple-800/40 hover:border-purple-500 cursor-pointer transition flex items-center justify-between"
          >
            <div className="flex items-center gap-2.5">
              <div className="p-1.5 rounded-lg bg-purple-950 text-purple-400 border border-purple-800">
                <UserCheck className="w-4 h-4" />
              </div>
              <div className="text-left">
                <span className="text-xs font-bold text-gray-200 block">Chief Safety Officer</span>
                <span className="text-[10px] text-gray-400">admin@jeevaraksha.ai</span>
              </div>
            </div>
            <span className="text-[10px] px-2 py-0.5 rounded bg-purple-950 text-purple-300 font-mono font-bold border border-purple-800">
              ADMIN
            </span>
          </div>

          <div
            onClick={() => handleQuickLogin('citizen@jeevaraksha.ai', 'citizen123')}
            className="p-3 rounded-xl bg-gray-950 border border-emerald-800/40 hover:border-emerald-500 cursor-pointer transition flex items-center justify-between"
          >
            <div className="flex items-center gap-2.5">
              <div className="p-1.5 rounded-lg bg-emerald-950 text-emerald-400 border border-emerald-800">
                <HeartHandshake className="w-4 h-4" />
              </div>
              <div className="text-left">
                <span className="text-xs font-bold text-gray-200 block">Public Citizen User</span>
                <span className="text-[10px] text-gray-400">citizen@jeevaraksha.ai</span>
              </div>
            </div>
            <span className="text-[10px] px-2 py-0.5 rounded bg-emerald-950 text-emerald-300 font-mono font-bold border border-emerald-800">
              CITIZEN
            </span>
          </div>
        </div>

        <div className="relative flex items-center justify-center">
          <div className="border-t border-gray-800 w-full"></div>
          <span className="bg-gray-900 px-2 text-[10px] font-mono text-gray-500 uppercase absolute">Or Login Manually</span>
        </div>

        {errorMsg && (
          <div className="p-3 rounded-xl bg-red-950/80 border border-red-800 text-xs text-red-300">
            {errorMsg}
          </div>
        )}

        <form onSubmit={handleLogin} className="space-y-4">
          <div>
            <label className="block text-xs font-semibold text-gray-300 mb-1">Email Address</label>
            <div className="relative">
              <Mail className="absolute left-3 top-2.5 w-4 h-4 text-gray-500" />
              <input
                type="email"
                required
                value={email}
                onChange={(e) => setEmail(e.target.value)}
                placeholder="name@organization.com"
                className="w-full pl-9 pr-3 py-2 rounded-xl bg-gray-950 border border-gray-800 text-xs text-white placeholder-gray-500 focus:outline-none focus:border-emerald-500"
              />
            </div>
          </div>

          <div>
            <label className="block text-xs font-semibold text-gray-300 mb-1">Password</label>
            <div className="relative">
              <Lock className="absolute left-3 top-2.5 w-4 h-4 text-gray-500" />
              <input
                type="password"
                required
                value={password}
                onChange={(e) => setPassword(e.target.value)}
                placeholder="••••••••"
                className="w-full pl-9 pr-3 py-2 rounded-xl bg-gray-950 border border-gray-800 text-xs text-white placeholder-gray-500 focus:outline-none focus:border-emerald-500"
              />
            </div>
          </div>

          <button
            type="submit"
            disabled={isLoading}
            className="w-full py-2.5 rounded-xl bg-emerald-600 hover:bg-emerald-500 text-white font-bold text-xs shadow-lg transition active:scale-95 disabled:opacity-50"
          >
            {isLoading ? 'Authenticating...' : 'Sign In'}
          </button>
        </form>
      </div>
    </div>
  );
};
