# Responsible AI, Privacy & Ethics Guidelines

## 1. Statutory Emergency Dispatch Disclaimer
**JeevaRaksha AI is an advanced engineering prototype and research system.** It is not certified as a primary dispatch system by statutory emergency authorities (e.g. 112 in India, 911 in North America, 112 in the European Union).
- In any real life-threatening emergency, always dial statutory emergency numbers immediately.
- Prototype notification endpoints operate in isolated simulated mode to prevent disruption of actual emergency telephone systems.

---

## 2. Privacy & Data Protection
- **No Facial Recognition**: JeevaRaksha AI does not implement or store human facial embeddings or biometric identity vectors.
- **Configurable Retention**: CCTV camera buffer streams are purged automatically according to configurable data retention policies (default: 30 days).
- **Minimal Citizen Data Collection**: Citizen profiles collect only essential emergency contact numbers and voluntary medical triage notes (e.g. Blood Group).

---

## 3. False Positives & Human-in-the-Loop Oversight
- **Deterministic Physics Gating**: Visual anomalies must be verified by temporal kinematics (minimum multi-frame sustained overlap) and optional IMU telemetry before escalation.
- **Explainability Signals**: Every alert displays the exact mathematical and visual factors that triggered the classification (IoU overlap %, deceleration m/s², tilt angle).
- **Operator Override**: Authorised control-room operators retain full authority to override, confirm, or mark incidents as false alarms.

---

## 4. Bias Mitigation in Mixed Indian Traffic
- Models are evaluated across high-density mixed traffic scenarios including Two-Wheelers, Auto-Rickshaws, Passenger Vehicles, and Heavy Commercial Freight Carriers.
- The pipeline explicitly accounts for high two-wheeler vulnerability without treating ordinary lane filtering as an anomaly.
