# Public Accident Datasets & Training Specifications

## 1. Supported Public Research Datasets

JeevaRaksha AI is designed to train and benchmark across public, permissively licensed computer-vision datasets:

| Dataset Name | Source Organization | License | Samples | Key Classes |
| :--- | :--- | :--- | :--- | :--- |
| **CADP (Car Accident Detection & Prediction)** | CVPR / Public Traffic Safety Lab | Non-Commercial Research (CC BY-NC 4.0) | 1,416 Video Clips | Vehicle Crash, Collision, Skid |
| **SOHAS (Surveillance Over-the-Horizon Accident)** | Academic Open Benchmark | MIT / CC-BY | 850 Videos | Rollover, Multi-vehicle, Pedestrian |
| **DoT India Road Accident Statistical Corpus** | Ministry of Road Transport & Highways (MoRTH) | Open Government Data (OGD) India | 500,000+ Records | Hotspots, Severity, Vehicle Types |
| **IndiaDriving Dataset (IDD)** | AutoNUE / Intel Labs | Research License | 10,000 Video Frames | Auto-rickshaws, 2-wheelers, Buses |

> [!NOTE]
> In compliance with software licensing and GitHub distribution policies, large raw multi-gigabyte video datasets are not distributed inside the Git repository. Follow instructions below to ingest external datasets.

---

## 2. Ingestion & Preprocessing Pipeline

To prepare an external dataset for training or offline fine-tuning:

```bash
# 1. Download dataset videos into external scratch folder
mkdir -p data/raw data/processed

# 2. Extract bounding box annotation frames
python scripts/extract_frames.py --input-dir data/raw --output-dir data/processed --fps 15

# 3. Generate kinematic vector annotations
python scripts/generate_kinematics.py --dataset-dir data/processed --split-ratio 0.8:0.1:0.1
```

---

## 3. Dataset Augmentation & Indian Road Conditions
During training, data augmentation pipelines apply:
- **Monsoon Rain & Wet Asphalt Simulation**: Reduced contrast, specular reflection artifacts.
- **Low-Light / Night-Time Shading**: Gamma correction, high ISO grain noise simulation.
- **Occlusion Buffers**: Simulated roadside trees, auto-rickshaw soft covers, bus overhangs.
