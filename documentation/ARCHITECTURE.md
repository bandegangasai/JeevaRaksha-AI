# JeevaRaksha AI — System Architecture Specification

## 1. Executive System Overview

JeevaRaksha AI is an autonomous, high-reliability artificial intelligence platform engineered to detect road traffic collisions, evaluate injury risk and severity, verify kinematic signatures across multi-frame temporal windows to suppress false alarms, identify precise geospatial coordinates, and orchestrate emergency medical dispatch.

```
+-------------------+      +-------------------------+      +---------------------------+
| CCTV / Video Feed | ---> | AI Computer Vision Core | ---> | Temporal Kinematic Filter |
+-------------------+      +-------------------------+      +---------------------------+
                                                                          |
+-------------------+      +-------------------------+                    v
| IoT Accelerometer | ---> | Multi-Modal Sensor Core | ---> | Probabilistic Fusion Core |
| Gyroscope / GPS   |      +-------------------------+      +---------------------------+
+-------------------+                                                     |
                                                                          v
                                                            +---------------------------+
                                                            | Severity Classifier (1-4) |
                                                            +---------------------------+
                                                                          |
                                                                          v
                                                            +---------------------------+
                                                            | State Machine & EOC API   |
                                                            +---------------------------+
                                                               /          |           \
                                                              v           v            v
                                                        [PostgreSQL] [Audit Log] [Dispatch Hub]
```

---

## 2. Detection & Kinematics Mathematics

### A. Intersection-over-Union (IoU) Collision Geometry
For two tracked vehicle bounding boxes $A = (x_1, y_1, x_2, y_2)$ and $B = (x'_1, y'_1, x'_2, y'_2)$:

$$\text{IoU}(A, B) = \frac{\text{Area}(A \cap B)}{\text{Area}(A \cup B)} = \frac{\max(0, \min(x_2, x'_2) - \max(x_1, x'_1)) \times \max(0, \min(y_2, y'_2) - \max(y_1, y'_1))}{\text{Area}(A) + \text{Area}(B) - \text{Area}(A \cap B)}$$

### B. Instantaneous Kinematic Deceleration Gradient
Instantaneous vehicle speed $v_t$ and deceleration $a_t$ are calculated across consecutive frames:

$$v_t = \frac{\sqrt{(x_t - x_{t-1})^2 + (y_t - y_{t-1})^2}}{\Delta t} \cdot \mu_{\text{px}\to\text{m}}$$

$$a_t = \frac{v_t - v_{t-1}}{\Delta t}$$

Severe deceleration threshold: $a_t < -18.0\text{ m/s}^2$ ($> 1.8g$) triggers emergency impact flag.

### C. Multi-Frame Temporal False-Positive Suppression
Let $O_t \in \{0, 1\}$ be the binary anomaly flag at frame $t$. Over a sliding window of size $W$:

$$S_{\text{streak}} = \max \left\{ k \mid \prod_{i=0}^{k-1} O_{t-i} = 1 \right\}$$

$$C_{\text{temporal}} = 0.5 \cdot \left( \frac{1}{W} \sum_{i=0}^{W-1} O_{t-i} \right) + 0.5 \cdot \min\left(1.0, \frac{S_{\text{streak}}}{K_{\min}}\right)$$

Where $K_{\min} = 4$ consecutive frames. Single-frame harsh braking without contact geometry ($IoU = 0$) attenuates confidence by $0.35\times$, suppressing traffic light false alarms.

### D. Probabilistic Sensor Fusion Engine
The unified confidence $C_{\text{fused}}$ combines visual confidence $C_{\text{cv}}$ and in-vehicle IMU telemetry $C_{\text{sensor}}$:

$$C_{\text{fused}} = w_{\text{cv}} C_{\text{cv}} + w_{\text{sensor}} C_{\text{sensor}} + \delta_{\text{synergy}}$$

Where:
- $G_{\text{mag}} = \frac{\sqrt{a_x^2 + a_y^2 + a_z^2}}{g_0}$
- $\delta_{\text{synergy}} = 0.20 \cdot (w_{\text{cv}} C_{\text{cv}} + w_{\text{sensor}} C_{\text{sensor}})$ when $C_{\text{cv}} > 0.60$ and $C_{\text{sensor}} > 0.50$.

---

## 3. Incident Lifecycle State Machine

```mermaid
stateDiagram-v2
    [*] --> DETECTED: AI Inference Trigger
    DETECTED --> VERIFYING: Confidence in [0.40, 0.80)
    DETECTED --> CONFIRMED: High Confidence >= 0.80 & Level >= 3
    VERIFYING --> CONFIRMED: Operator / Multi-frame Validation
    VERIFYING --> FALSE_ALARM: Suppressed / Non-incident
    CONFIRMED --> ALERT_SENT: Multichannel Notification Dispatched
    ALERT_SENT --> RESPONDING: First Responders En Route
    RESPONDING --> RESOLVED: On-scene Clearance Completed
    RESOLVED --> ARCHIVED: 30-Day Retention Compliance
    FALSE_ALARM --> ARCHIVED: Stand-down Audited
```

---

## 4. Geospatial Routing & Dispatch Proximity

Proximity between incident coordinates $(\phi_1, \lambda_1)$ and emergency trauma centers $(\phi_2, \lambda_2)$ is determined via the Haversine great-circle formula:

$$d = 2 R \arcsin \left( \sqrt{\sin^2\left(\frac{\Delta \phi}{2}\right) + \cos \phi_1 \cos \phi_2 \sin^2\left(\frac{\Delta \lambda}{2}\right)} \right)$$

Estimated Time of Arrival (ETA):

$$\text{ETA} = \left( \frac{d}{v_{\text{emergency}}} \times 60 \right) + t_{\text{dispatch\_prep}}$$

Where $v_{\text{emergency}} = 40\text{ km/h}$ in urban traffic conditions, and $t_{\text{dispatch\_prep}} = 2\text{ minutes}$.

---

## 5. Security & Immutable Audit Design

Every state transition, operator triage note, and automated dispatch payload records an immutable audit record containing:
- Unique UUID
- Associated Incident ID
- Authenticated Actor (`SYSTEM_AI_ENGINE`, `OPERATOR`, `ADMIN`, `CITIZEN`)
- Previous State $\to$ New State
- Justification / Rationale
- IPv4/IPv6 Address
- UTC Timestamp
