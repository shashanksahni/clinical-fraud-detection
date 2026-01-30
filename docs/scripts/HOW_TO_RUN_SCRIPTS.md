# How to Run Scripts - Quick Guide

## Overview

This guide explains how to run each script in the correct order.

---

## 🏃 Quick Start (5 Minutes)

### **Option 1: Run Everything in Order**

```bash
# Navigate to project root
cd clinical-fraud-detection

# Step 1: Consolidate data (~2 minutes)
python scripts/01_consolidate_data.py

# Step 2: Feature engineering (~3 minutes)
python scripts/02_feature_engineering.py

# Step 3: Train models (~5 minutes)
python scripts/03_model_training.py

# Step 4: Start API server
python -m uvicorn backend.04_fraud_detection_api:app --reload
```

API will be available at `http://localhost:8000`

---

### **Option 2: Using VS Code Task Runner (Easier)**

1. Open VS Code
2. Press `Ctrl+Shift+B` (or Cmd+Shift+B on Mac)
3. Select "Run Data Consolidation" - wait for completion
4. Then "Run Feature Engineering" - wait for completion
5. Start the API manually with the command above

---

### **Option 3: Using Docker (Recommended)**

```bash
# Run everything in a container
docker-compose up

# API will start at http://localhost:8000
```

---

## 📋 Script Descriptions

### **Script 1: 01_consolidate_data.py**

**What it does:**
- Loads patient data from `patients.csv`
- Loads provider data from `providers.csv`
- Loads clinical claims from `clinical_claims.csv`
- Merges them together
- Cleans and validates the data
- Saves as `consolidated_claims.csv`

**Run it with:**
```bash
python scripts/01_consolidate_data.py
```

**Output:**
```
✅ Data consolidation complete
✅ Output: data/consolidated_claims.csv
✅ Total claims: 2,847
```

**Time:** ~2 minutes

**See also:** [SCRIPT_01_CONSOLIDATE_DATA.md](SCRIPT_01_CONSOLIDATE_DATA.md)

---

### **Script 2: 02_feature_engineering.py**

**What it does:**
- Loads consolidated data
- Creates 35 features:
  - **Temporal Features (5):** claim_month, claim_quarter, claim_year, day_of_week, days_since_last_claim
  - **Amount Features (5):** claim_amount_zscore, claim_amount_vs_provider_avg, claim_amount_vs_patient_avg, etc.
  - **Frequency Features (5):** claims_per_patient, claims_per_provider, etc.
  - **Provider Features (5):** provider_claim_count, provider_fraud_rate, provider_avg_claim, etc.
  - **Patient Features (5):** patient_claim_count, patient_avg_amount, patient_comorbidity_count, etc.
  - **Behavioral Features (5):** unusual_procedure, unusual_timing, repeat_claims, claim_urgency, claim_complexity
- Saves as `features_for_ml.csv`

**Run it with:**
```bash
python scripts/02_feature_engineering.py
```

**Output:**
```
✅ Feature engineering complete
✅ Output: data/features_for_ml.csv
✅ Features created: 35
✅ Dataset shape: (2847, 35)
```

**Time:** ~3 minutes

**See also:** [SCRIPT_02_FEATURE_ENGINEERING.md](SCRIPT_02_FEATURE_ENGINEERING.md)

---

### **Script 3: 03_model_training.py**

**What it does:**
- Loads feature dataset
- Splits into training/testing (80/20)
- Trains multiple models:
  - **Random Forest** (300 trees, depth 15)
  - **XGBoost** (100 estimators, learning rate 0.1)
- Evaluates both models
- Saves the best model (`random_forest_model.pkl`)
- Creates performance comparison (`model_comparison_results.xlsx`)

**Run it with:**
```bash
python scripts/03_model_training.py
```

**Output:**
```
✅ Model training complete
✅ Best model: Random Forest
✅ Accuracy: 94.2%
✅ Saved: data/models/random_forest_model.pkl
✅ Comparison: data/model_comparison_results.xlsx
```

**Time:** ~5 minutes

**See also:** [SCRIPT_03_MODEL_TRAINING.md](SCRIPT_03_MODEL_TRAINING.md)

---

### **Script 4: 04_fraud_detection_api.py**

**What it does:**
- Loads the trained Random Forest model
- Starts a FastAPI server
- Provides REST API endpoints for fraud detection
- Endpoints:
  - `GET /health` - Health check
  - `GET /model/info` - Model information
  - `POST /predict` - Single prediction
  - `POST /predict/batch` - Batch predictions

**Run it with:**
```bash
python -m uvicorn backend.04_fraud_detection_api:app --reload
```

Or inside Docker:
```bash
docker-compose up
```

**Output:**
```
INFO:     Uvicorn running on http://127.0.0.1:8000
INFO:     Application startup complete
```

**Access at:** http://localhost:8000

**See also:** [SCRIPT_04_FRAUD_DETECTION_API.md](SCRIPT_04_FRAUD_DETECTION_API.md)

---

## 🔄 Typical Workflow

### **First Time Setup:**
```
1. Run: 01_consolidate_data.py       (gets raw data ready)
   └─ Output: consolidated_claims.csv

2. Run: 02_feature_engineering.py    (creates features)
   └─ Output: features_for_ml.csv

3. Run: 03_model_training.py         (trains model)
   └─ Output: random_forest_model.pkl

4. Run: 04_fraud_detection_api.py    (starts API)
   └─ Output: API running on :8000
```

### **Daily/Regular Use:**
```
1. Skip steps 1-3 (already done)
2. Just run: python -m uvicorn backend.04_fraud_detection_api:app
   (API loads existing trained model)
```

### **After Data Changes:**
```
1. Run: 01_consolidate_data.py       (reload data)
2. Run: 02_feature_engineering.py    (recompute features)
3. Run: 03_model_training.py         (retrain model)
4. Restart: 04_fraud_detection_api.py (uses new model)
```

---

## 📁 Files & Folders

```
clinical-fraud-detection/
├── scripts/
│   ├── 01_consolidate_data.py      ← Data loading
│   ├── 02_feature_engineering.py   ← Feature creation
│   ├── 03_model_training.py        ← Model training
│   └── 04_fraud_detection_api.py   ← API (in backend/)
│
├── data/
│   ├── patients.csv                ← Input
│   ├── providers.csv               ← Input
│   ├── clinical_claims.csv         ← Input
│   ├── consolidated_claims.csv     ← Output of Step 1
│   ├── features_for_ml.csv         ← Output of Step 2
│   ├── models/
│   │   └── random_forest_model.pkl ← Output of Step 3
│   ├── model_comparison_results.xlsx ← Performance metrics
│   └── suspicious_claims.csv       ← API predictions
│
├── backend/
│   └── 04_fraud_detection_api.py   ← FastAPI server
│
├── requirements.txt                ← Python dependencies
└── Dockerfile                      ← Docker container
```

---

## ✅ Checking Output

### **After Script 1:**
```bash
# Should exist:
ls data/consolidated_claims.csv

# Should contain ~2847 rows:
python -c "import pandas as pd; print(pd.read_csv('data/consolidated_claims.csv').shape)"
```

### **After Script 2:**
```bash
# Should exist:
ls data/features_for_ml.csv

# Should have 35 columns:
python -c "import pandas as pd; print(pd.read_csv('data/features_for_ml.csv').shape)"
```

### **After Script 3:**
```bash
# Should exist:
ls data/models/random_forest_model.pkl

# Should be > 5 MB:
ls -lh data/models/random_forest_model.pkl
```

### **After Script 4:**
```bash
# Should respond with health status:
curl http://localhost:8000/health

# Should return:
# {"status": "healthy", "model": "Random Forest"}
```

---

## ⚠️ Common Issues

| Issue | Solution |
|-------|----------|
| ModuleNotFoundError | See [SCRIPT_TROUBLESHOOTING.md](SCRIPT_TROUBLESHOOTING.md) |
| File not found | Run scripts in order (1 → 2 → 3) |
| Port 8000 already in use | Change port: `--port 8001` |
| Out of memory | Use Docker or close other apps |
| Model file too large | This is normal (~10 MB) |

**Detailed help:** [SCRIPT_TROUBLESHOOTING.md](SCRIPT_TROUBLESHOOTING.md)

---

## 🎯 Next Steps

- **Test API?** See: [POSTMAN_TESTING_GUIDE.md](../POSTMAN_TESTING_GUIDE.md)
- **Understand features?** See: [FEATURE_ENGINEERING_GUIDE.md](../FEATURE_ENGINEERING_GUIDE.md)
- **Understand models?** See: [MODEL_TRAINING_GUIDE.md](../MODEL_TRAINING_GUIDE.md)
- **Deploy in Docker?** See: [docs/installation/](../installation/)

---

**Need help?** Check [SCRIPT_TROUBLESHOOTING.md](SCRIPT_TROUBLESHOOTING.md)

