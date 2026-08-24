"""
Benchmark Test Scenarios & Synthetic Video Stream Generator for JeevaRaksha AI.
Provides realistic validation scenarios including edge cases, false-alarm tests, and multi-vehicle crashes.
"""

from dataclasses import dataclass, field
from typing import List, Dict, Any, Optional
from .physics_engine import BoundingBox
from .sensor_fusion import SensorTelemetryData, AccelerometerData, GyroscopeData, GPSData


@dataclass
class ScenarioFrame:
    frame_idx: int
    timestamp_s: float
    boxes: List[BoundingBox]
    telemetry: Optional[SensorTelemetryData] = None


@dataclass
class BenchmarkScenario:
    scenario_id: str
    title: str
    category: str  # "CRASH", "FALSE_ALARM_TEST", "SENSOR_ONLY", "VULNERABLE_USER"
    expected_accident: bool
    expected_severity: str
    expected_type: str
    description: str
    location_name: str
    latitude: float
    longitude: float
    frames: List[ScenarioFrame] = field(default_factory=list)


def get_benchmark_scenarios() -> List[BenchmarkScenario]:
    """Generates standardized benchmark scenarios for testing, evaluation, and live UI demo."""

    scenarios = []

    # =========================================================================
    # 1. SCENARIO: Highway Multi-Vehicle Pileup (Critical Emergency)
    # =========================================================================
    frames_s1 = []
    # Car A (Left lane, moving right), Car B (Right lane, moving left), Truck C (Behind)
    for i in range(12):
        t = i * 0.1
        if i < 4:
            # Approaching
            box_a = BoundingBox(x=100.0 + i * 25.0, y=240.0, w=120.0, h=70.0, class_name="car", track_id=1)
            box_b = BoundingBox(x=500.0 - i * 25.0, y=245.0, w=130.0, h=75.0, class_name="car", track_id=2)
            box_c = BoundingBox(x=60.0 + i * 15.0, y=230.0, w=180.0, h=100.0, class_name="truck", track_id=3)
        elif i < 8:
            # Impact zone
            box_a = BoundingBox(x=200.0 + (i - 4) * 5.0, y=240.0, w=120.0, h=70.0, class_name="car", track_id=1)
            box_b = BoundingBox(x=220.0 - (i - 4) * 2.0, y=242.0, w=130.0, h=75.0, class_name="car", track_id=2)
            box_c = BoundingBox(x=120.0 + (i - 4) * 10.0, y=235.0, w=180.0, h=100.0, class_name="truck", track_id=3)
        else:
            # Post impact wreckage
            box_a = BoundingBox(x=210.0, y=240.0, w=125.0, h=68.0, class_name="car", track_id=1)
            box_b = BoundingBox(x=215.0, y=245.0, w=135.0, h=72.0, class_name="car", track_id=2)
            box_c = BoundingBox(x=160.0, y=238.0, w=180.0, h=100.0, class_name="truck", track_id=3)

        frames_s1.append(ScenarioFrame(frame_idx=i, timestamp_s=round(t, 2), boxes=[box_a, box_b, box_c]))

    s1 = BenchmarkScenario(
        scenario_id="scenario_highway_pileup",
        title="Highway Multi-Vehicle Pileup",
        category="CRASH",
        expected_accident=True,
        expected_severity="Level 4 — Critical",
        expected_type="Multi-Vehicle Collision",
        description="High-speed dual car impact followed by heavy commercial truck rear-end collision on Outer Ring Road.",
        location_name="Outer Ring Road (Near Marathahalli Bridge), Bengaluru",
        latitude=12.9568,
        longitude=77.7011,
        frames=frames_s1,
    )
    scenarios.append(s1)

    # =========================================================================
    # 2. SCENARIO: Motorcycle Monsoon Skid & Fall (Vulnerable User)
    # =========================================================================
    frames_s2 = []
    for i in range(10):
        t = i * 0.1
        if i < 3:
            # Normal upright motorcycle (aspect ratio w/h ~ 0.50)
            box_moto = BoundingBox(x=250.0 + i * 20.0, y=300.0, w=45.0, h=90.0, class_name="motorcycle", track_id=10)
            box_car = BoundingBox(x=380.0, y=280.0, w=140.0, h=80.0, class_name="car", track_id=11)
        elif i < 6:
            # Skidding and falling (aspect ratio widens as bike falls horizontal w/h ~ 1.5)
            box_moto = BoundingBox(x=310.0 + (i - 3) * 10.0, y=320.0, w=95.0, h=50.0, class_name="motorcycle", track_id=10)
            box_car = BoundingBox(x=380.0 - (i - 3) * 5.0, y=280.0, w=140.0, h=80.0, class_name="car", track_id=11)
        else:
            # Stationary fallen bike touching car boundary
            box_moto = BoundingBox(x=340.0, y=325.0, w=100.0, h=45.0, class_name="motorcycle", track_id=10)
            box_car = BoundingBox(x=365.0, y=280.0, w=140.0, h=80.0, class_name="car", track_id=11)

        frames_s2.append(ScenarioFrame(frame_idx=i, timestamp_s=round(t, 2), boxes=[box_moto, box_car]))

    s2 = BenchmarkScenario(
        scenario_id="scenario_motorcycle_skid",
        title="Motorcycle Monsoon Skid & Fall",
        category="VULNERABLE_USER",
        expected_accident=True,
        expected_severity="Level 3 — Severe",
        expected_type="Motorcycle Crash / Skid",
        description="Two-wheeler loss of traction on wet asphalt resulting in vehicle fall, horizontal tilt, and side collision.",
        location_name="Hosur Road (Near Silk Board Junction), Bengaluru",
        latitude=12.9176,
        longitude=77.6238,
        frames=frames_s2,
    )
    scenarios.append(s2)

    # =========================================================================
    # 3. SCENARIO: False-Alarm Benchmark (Hard Braking at Red Signal)
    # =========================================================================
    frames_s3 = []
    for i in range(10):
        t = i * 0.1
        # Two cars decelerating sharply from 60 km/h to 0 km/h in lane, but NO overlap and normal upright AR
        disp = 100.0 + (1.0 - (0.8 ** i)) * 180.0
        box_lead = BoundingBox(x=disp + 150.0, y=250.0, w=130.0, h=75.0, class_name="car", track_id=20)
        box_follow = BoundingBox(x=disp, y=250.0, w=125.0, h=70.0, class_name="car", track_id=21)

        frames_s3.append(ScenarioFrame(frame_idx=i, timestamp_s=round(t, 2), boxes=[box_lead, box_follow]))

    s3 = BenchmarkScenario(
        scenario_id="scenario_false_alarm_braking",
        title="False Alarm Test: Emergency Traffic Stop",
        category="FALSE_ALARM_TEST",
        expected_accident=False,
        expected_severity="None",
        expected_type="Normal Braking (Suppressed)",
        description="Vehicles performing hard deceleration at amber traffic signal. Physics engine suppresses false alarm due to zero spatial overlap and stable orientation.",
        location_name="MG Road & Brigade Road Junction, Bengaluru",
        latitude=12.9752,
        longitude=77.6083,
        frames=frames_s3,
    )
    scenarios.append(s3)

    # =========================================================================
    # 4. SCENARIO: Urban Auto-Rickshaw T-Bone Intersection Collision
    # =========================================================================
    frames_s4 = []
    for i in range(10):
        t = i * 0.1
        if i < 4:
            box_auto = BoundingBox(x=200.0, y=100.0 + i * 35.0, w=85.0, h=90.0, class_name="auto_rickshaw", track_id=30)
            box_suv = BoundingBox(x=100.0 + i * 30.0, y=230.0, w=150.0, h=85.0, class_name="suv", track_id=31)
        elif i < 7:
            box_auto = BoundingBox(x=210.0 + (i - 4) * 10.0, y=230.0, w=100.0, h=70.0, class_name="auto_rickshaw", track_id=30)
            box_suv = BoundingBox(x=200.0 + (i - 4) * 5.0, y=235.0, w=150.0, h=85.0, class_name="suv", track_id=31)
        else:
            box_auto = BoundingBox(x=240.0, y=235.0, w=105.0, h=65.0, class_name="auto_rickshaw", track_id=30)
            box_suv = BoundingBox(x=215.0, y=238.0, w=150.0, h=85.0, class_name="suv", track_id=31)

        frames_s4.append(ScenarioFrame(frame_idx=i, timestamp_s=round(t, 2), boxes=[box_auto, box_suv]))

    s4 = BenchmarkScenario(
        scenario_id="scenario_auto_tbone",
        title="Urban Intersection Auto-Rickshaw Collision",
        category="CRASH",
        expected_accident=True,
        expected_severity="Level 3 — Severe",
        expected_type="Intersection T-Bone Collision",
        description="Perpendicular intersection impact between high-mass SUV and vulnerable passenger Auto-Rickshaw.",
        location_name="Connaught Place Outer Circle, New Delhi",
        latitude=28.6315,
        longitude=77.2167,
        frames=frames_s4,
    )
    scenarios.append(s4)

    # =========================================================================
    # 5. SCENARIO: IoT Telemetry High-G Rollover (Sensor Fusion)
    # =========================================================================
    telemetry_s5 = SensorTelemetryData(
        device_id="OBD-IOT-IN-9842",
        timestamp=1724488200.0,
        accelerometer=AccelerometerData(x=4.2 * 9.81, y=2.8 * 9.81, z=5.1 * 9.81),  # ~7.2g resultant
        gyroscope=GyroscopeData(pitch_rate=45.0, roll_rate=195.0, yaw_rate=62.0),
        gps=GPSData(latitude=19.0760, longitude=72.8777, speed_kmh=4.0),
        airbag_deployed=True,
        impact_sensor_flag=True,
    )
    box_rolled = BoundingBox(x=300.0, y=280.0, w=90.0, h=140.0, class_name="car", track_id=40)
    s5 = BenchmarkScenario(
        scenario_id="scenario_sensor_rollover",
        title="IoT Sensor High-G Rollover & Airbag Deployment",
        category="SENSOR_ONLY",
        expected_accident=True,
        expected_severity="Level 4 — Critical",
        expected_type="Vehicle Rollover / Airbag Deployment",
        description="Hardware telemetry stream reporting 7.2g multi-axis shock, 195°/s roll rate, and hardware airbag deployment on Mumbai Expressway.",
        location_name="Mumbai-Pune Expressway (Khandala Section), Maharashtra",
        latitude=18.7562,
        longitude=73.3744,
        frames=[ScenarioFrame(frame_idx=0, timestamp_s=0.0, boxes=[box_rolled], telemetry=telemetry_s5)],
    )
    scenarios.append(s5)

    return scenarios
