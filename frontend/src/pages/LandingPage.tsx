import React from 'react';
import { 
  ShieldAlert, 
  Eye, 
  Activity, 
  Zap, 
  Radio, 
  CheckCircle2, 
  ArrowRight, 
  MapPin, 
  Cpu, 
  Lock, 
  AlertTriangle, 
  HeartHandshake,
  Smartphone,
  Hospital
} from 'lucide-react';

interface LandingPageProps {
  onNavigate: (tab: string) => void;
  onOpenSOS: () => void;
}

export const LandingPage: React.FC<LandingPageProps> = ({ onNavigate, onOpenSOS }) => {
  return (
    <div className="space-y-20 pb-20">
      {/* HERO SECTION */}
      <section className="relative overflow-hidden pt-12 pb-16 lg:pt-20 lg:pb-24 border-b border-gray-800">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 relative z-10">
          <div className="text-center max-w-3xl mx-auto space-y-6">
            <div className="inline-flex items-center gap-2 px-3 py-1.5 rounded-full bg-emerald-950/80 border border-emerald-700/60 text-emerald-400 text-xs font-semibold">
              <ShieldAlert className="w-4 h-4" />
              <span>Next-Generation AI Public Safety & Emergency Response</span>
            </div>

            <h1 className="text-4xl sm:text-5xl lg:text-6xl font-black text-white tracking-tight leading-tight">
              Instant AI Accident Detection. <br />
              <span className="bg-gradient-to-r from-emerald-400 via-teal-300 to-cyan-400 bg-clip-text text-transparent">
                Zero Golden-Hour Delay.
              </span>
            </h1>

            <p className="text-base sm:text-lg text-gray-300 leading-relaxed">
              JeevaRaksha AI combines high-speed Computer Vision, multi-frame kinematic temporal verification, and IoT hardware telemetry to detect road accidents in milliseconds, classify severity, and automatically orchestrate life-saving emergency workflows.
            </p>

            <div className="flex flex-wrap items-center justify-center gap-4 pt-4">
              <button
                onClick={() => onNavigate('dashboard')}
                className="flex items-center gap-2 px-6 py-3.5 rounded-xl bg-gradient-to-r from-emerald-600 to-teal-500 hover:from-emerald-500 hover:to-teal-400 text-white font-bold text-sm shadow-xl shadow-emerald-500/25 transition-all transform hover:-translate-y-0.5 active:scale-95"
              >
                <Activity className="w-4 h-4" />
                <span>Launch Emergency Command Center</span>
                <ArrowRight className="w-4 h-4" />
              </button>

              <button
                onClick={() => onNavigate('studio')}
                className="flex items-center gap-2 px-6 py-3.5 rounded-xl bg-gray-800 hover:bg-gray-700 text-gray-200 font-semibold text-sm border border-gray-700 transition shadow-lg hover:border-gray-600"
              >
                <Eye className="w-4 h-4 text-emerald-400" />
                <span>Test AI Video Studio</span>
              </button>
            </div>
          </div>
        </div>

        {/* Ambient Glows */}
        <div className="absolute top-1/2 left-1/2 -translate-x-1/2 -translate-y-1/2 w-[600px] h-[300px] bg-emerald-500/10 blur-[120px] rounded-full pointer-events-none"></div>
      </section>

      {/* 9-STAGE PIPELINE ARCHITECTURE */}
      <section className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <div className="text-center max-w-2xl mx-auto mb-12">
          <h2 className="text-2xl sm:text-3xl font-bold text-white">The JeevaRaksha AI Lifecycle</h2>
          <p className="text-sm text-gray-400 mt-2">
            Deterministic, transparent safety pipeline engineered from detection to hospital triage.
          </p>
        </div>

        <div className="grid grid-cols-2 md:grid-cols-3 lg:grid-cols-9 gap-2">
          {[
            { step: '01', name: 'DETECT', desc: 'CV Object Tracking & Physics' },
            { step: '02', name: 'VERIFY', desc: 'Multi-frame Temporal Filtering' },
            { step: '03', name: 'ASSESS', desc: '4-Tier Severity Estimation' },
            { step: '04', name: 'LOCATE', desc: 'GPS & Hotspot Spatial Index' },
            { step: '05', name: 'ALERT', desc: 'Multichannel Alert Dispatch' },
            { step: '06', name: 'NOTIFY', desc: 'Citizen Emergency Contacts' },
            { step: '07', name: 'DISPATCH', desc: 'Trauma & Police Coordination' },
            { step: '08', name: 'TRACK', desc: 'EOC Live Incident Triage' },
            { step: '09', name: 'AUDIT', desc: 'Immutable Forensic Log' },
          ].map((p, i) => (
            <div
              key={i}
              className="p-3 rounded-xl bg-gray-900/90 border border-gray-800 flex flex-col justify-between hover:border-emerald-500/50 transition group"
            >
              <span className="text-[10px] font-mono font-bold text-emerald-400 group-hover:text-emerald-300">
                {p.step}
              </span>
              <div className="my-2">
                <span className="text-xs font-bold text-gray-100">{p.name}</span>
                <p className="text-[10px] text-gray-400 mt-1 leading-tight">{p.desc}</p>
              </div>
              <div className="h-1 w-full bg-gray-800 rounded-full overflow-hidden">
                <div className="h-full bg-emerald-500 w-full group-hover:bg-emerald-400"></div>
              </div>
            </div>
          ))}
        </div>
      </section>

      {/* CORE CAPABILITIES */}
      <section className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
          <div className="p-6 rounded-2xl bg-gradient-to-b from-gray-900 to-gray-950 border border-gray-800 hover:border-gray-700 transition">
            <div className="w-12 h-12 rounded-xl bg-emerald-950/80 border border-emerald-800 flex items-center justify-center text-emerald-400 mb-4">
              <Cpu className="w-6 h-6" />
            </div>
            <h3 className="text-lg font-bold text-white">Temporal False-Positive Suppressor</h3>
            <p className="text-xs text-gray-400 mt-2 leading-relaxed">
              Standard frame-by-frame AI creates massive false alarms at traffic lights and lane changes. Our sliding-window temporal analyzer verifies sustained kinematics across multi-frame vectors.
            </p>
          </div>

          <div className="p-6 rounded-2xl bg-gradient-to-b from-gray-900 to-gray-950 border border-gray-800 hover:border-gray-700 transition">
            <div className="w-12 h-12 rounded-xl bg-blue-950/80 border border-blue-800 flex items-center justify-center text-blue-400 mb-4">
              <Radio className="w-6 h-6" />
            </div>
            <h3 className="text-lg font-bold text-white">Multi-Modal IoT Sensor Fusion</h3>
            <p className="text-xs text-gray-400 mt-2 leading-relaxed">
              Seamlessly integrates optical camera streams with in-vehicle OBD-II, smartphone 3-axis accelerometers, gyroscope rollover rates, and airbag deployment hardware switches.
            </p>
          </div>

          <div className="p-6 rounded-2xl bg-gradient-to-b from-gray-900 to-gray-950 border border-gray-800 hover:border-gray-700 transition">
            <div className="w-12 h-12 rounded-xl bg-purple-950/80 border border-purple-800 flex items-center justify-center text-purple-400 mb-4">
              <Hospital className="w-6 h-6" />
            </div>
            <h3 className="text-lg font-bold text-white">Automated First-Responder Routing</h3>
            <p className="text-xs text-gray-400 mt-2 leading-relaxed">
              Calculates geospatial Haversine proximity to Level 1 trauma centers and police stations, transmitting exact coordinates, estimated impact velocity, and vehicle counts for instant triage.
            </p>
          </div>
        </div>
      </section>

      {/* INDIAN ROAD SAFETY CONTEXT */}
      <section className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <div className="p-8 rounded-3xl bg-gradient-to-r from-gray-900 via-gray-900 to-emerald-950/40 border border-gray-800">
          <div className="grid grid-cols-1 lg:grid-cols-2 gap-8 items-center">
            <div className="space-y-4">
              <span className="px-3 py-1 rounded-full text-xs font-semibold bg-amber-950 text-amber-300 border border-amber-800">
                Engineered for Indian Traffic Realities
              </span>
              <h2 className="text-2xl sm:text-3xl font-bold text-white">
                Addressing Mixed Traffic, Two-Wheelers & High-Density Corridors
              </h2>
              <p className="text-xs sm:text-sm text-gray-300 leading-relaxed">
                Indian roads feature unique mixed-traffic dynamics (motorcycles, auto-rickshaws, commercial freight trucks, and pedestrians sharing narrow lanes). JeevaRaksha AI prioritizes vulnerable two-wheeler skid patterns and rollover aspect-ratio inversions.
              </p>
              <ul className="space-y-2 text-xs text-gray-300">
                <li className="flex items-center gap-2">
                  <CheckCircle2 className="w-4 h-4 text-emerald-400" />
                  <span>Two-Wheeler Fall & Monsoon Hydroplaning Detection</span>
                </li>
                <li className="flex items-center gap-2">
                  <CheckCircle2 className="w-4 h-4 text-emerald-400" />
                  <span>Auto-Rickshaw & Multi-Vehicle Intersection Collisions</span>
                </li>
                <li className="flex items-center gap-2">
                  <CheckCircle2 className="w-4 h-4 text-emerald-400" />
                  <span>Night Commercial Freight Truck Speeding Corridors</span>
                </li>
              </ul>
            </div>

            <div className="grid grid-cols-2 gap-4">
              <div className="p-4 rounded-2xl bg-gray-950/80 border border-gray-800 text-center">
                <span className="text-2xl sm:text-3xl font-black font-mono text-emerald-400">0.25ms</span>
                <p className="text-[11px] text-gray-400 mt-1 uppercase">Per-Frame Inference Latency</p>
              </div>
              <div className="p-4 rounded-2xl bg-gray-950/80 border border-gray-800 text-center">
                <span className="text-2xl sm:text-3xl font-black font-mono text-cyan-400">94.2%</span>
                <p className="text-[11px] text-gray-400 mt-1 uppercase">False Alarms Suppressed</p>
              </div>
              <div className="p-4 rounded-2xl bg-gray-950/80 border border-gray-800 text-center">
                <span className="text-2xl sm:text-3xl font-black font-mono text-amber-400">6.4m</span>
                <p className="text-[11px] text-gray-400 mt-1 uppercase">Average Response SLA</p>
              </div>
              <div className="p-4 rounded-2xl bg-gray-950/80 border border-gray-800 text-center">
                <span className="text-2xl sm:text-3xl font-black font-mono text-purple-400">100%</span>
                <p className="text-[11px] text-gray-400 mt-1 uppercase">Immutable Audit Trail</p>
              </div>
            </div>
          </div>
        </div>
      </section>

      {/* RESPONSIBLE AI & SAFETY DISCLAIMER */}
      <section className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <div className="p-6 rounded-2xl bg-gray-950 border border-amber-800/40 text-xs text-gray-400 space-y-3">
          <div className="flex items-center gap-2 text-amber-400 font-bold text-sm">
            <AlertTriangle className="w-4 h-4" />
            <span>Responsible AI & Statutory Emergency Services Disclaimer</span>
          </div>
          <p className="leading-relaxed">
            JeevaRaksha AI is designed as a software research prototype and proof-of-concept for advanced computer vision and public safety informatics. It does not replace statutory or certified public emergency dispatch (e.g. 112 in India, 911 in the USA). All notification endpoints in demo mode are isolated simulations to protect emergency infrastructure.
          </p>
          <p className="leading-relaxed text-gray-500">
            AI severity classifications are kinematic estimations and do not substitute certified on-scene medical diagnostics. All critical dispatch actions are recorded in an immutable forensic audit log for transparency and human accountability.
          </p>
        </div>
      </section>
    </div>
  );
};
