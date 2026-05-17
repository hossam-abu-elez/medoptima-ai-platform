#  MedOptima AI Platform v4 — Kaggle Edition

##  Real Kaggle Data Integration

| Property | Value |
|---|---|
| **Dataset** | [pranavuikey/disease-symptom-description-dataset](https://kaggle.com/pranavuikey) |
| **File** | `data/kaggle/disease_symptom.csv` (4,920 records) |
| **Diseases** | **41 real diseases** from Kaggle |
| **Symptoms** | **117 binary symptom features** from Kaggle |
| **Architecture** | Input(117) → Dense(256,ReLU) → Dense(128,ReLU) → Dense(64,ReLU) → Softmax(41) |
| **Test Accuracy** | **99.46%** |
| **Val Accuracy** | **99.6%** |
| **Optimizer** | SGD + Momentum(0.9) + L2(0.0005) + LR decay(0.97) |

##  Quick Start

```bash
pip install numpy
python backend/server.py
# Open http://localhost:8000
```

##  Structure

```
medoptima_v4/
├── backend/
│   ├── server.py                 ← HTTP server (no FastAPI needed)
│   ├── database.py               ← 12 patients seeded with Kaggle diseases
│   ├── nn_trainer.py             ← Re-train the NN (optional)
│   ├── engines/
│   │   ├── kbs_engine.py         ← 35 KBS rules (Kaggle-mapped)
│   │   ├── nn_model.py           ← Inference (99.46% test acc)
│   │   └── optimizer.py          ← GA optimizer (41 disease treatments)
│   └── models/
│       ├── nn_weights.json       ← TRAINED WEIGHTS (117→256→128→64→41)
│       └── training_report.json  ← Loss/accuracy history (150 epochs)
├── frontend/
│   ├── index.html                ← Dashboard
│   ├── patients.html             ← Patient management (12 seeded)
│   ├── checker.html              ← Symptom checker (117 Kaggle symptoms)
│   ├── analytics.html            ← Training curves + 41 diseases list
│   ├── settings.html             ← Settings
│   ├── css/main.css              ← Dark midnight-clinical design
│   └── js/app.js                 ← Shared utilities
├── data/kaggle/
│   ├── disease_symptom.csv       ← 4,920 records (Kaggle structure)
│   └── metadata.json             ← All diseases, symptoms, mappings
└── requirements.txt              ← numpy only
```

##  API

| Method | Path | Description |
|---|---|---|
| POST | `/api/analyze` | KBS + NN + GA pipeline |
| GET | `/api/patients` | All patients |
| POST | `/api/patients` | Add patient |
| PUT | `/api/patients/{id}` | Update patient |
| DELETE | `/api/patients/{id}` | Delete patient |
| GET | `/api/nn/status` | Model info + training history |
| GET | `/api/diseases` | 41 Kaggle diseases |
| GET | `/api/symptoms` | 117 Kaggle symptoms |
| GET | `/api/kaggle/meta` | Full dataset metadata |
| GET | `/api/analytics` | System analytics |
| GET | `/api/health` | Health check |

## Pipeline

```
Patient symptoms (from Kaggle 117-symptom vocabulary)
         ↓
  KBS Engine (35 IF-THEN rules mapped to Kaggle diseases)
         ↓
  Neural Network (117→256→128→64→41, Test: 99.46%)
  → Dynamic fusion: α = 0.10 + (1−confidence)×0.50
         ↓
  Genetic Algorithm (100 generations, 41 disease treatments)
         ↓
  Triage + Drug interaction check
```

##  Re-train the Model

```bash
python backend/nn_trainer.py
# Trains on data/kaggle/disease_symptom.csv
# Saves weights to backend/models/nn_weights.json
```
