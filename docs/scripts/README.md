# Scripts Documentation

**Purpose:** All scripts and their documentation in one place

---

## 📚 Scripts Overview

| Script | File | Purpose |
|--------|------|---------|
| 1 | `01_consolidate_data.py` | Load and merge claims data |
| 2 | `02_feature_engineering.py` | Create 35 fraud detection features |
| 3 | `03_model_training.py` | Train Random Forest & XGBoost models |
| 4 | `04_fraud_detection_api.py` | FastAPI server for predictions |

---

## 🎯 Quick Navigation

### **Data Preparation**
- [SCRIPT_01_CONSOLIDATE_DATA.md](SCRIPT_01_CONSOLIDATE_DATA.md) - Load & merge data

### **Feature Engineering**
- [SCRIPT_02_FEATURE_ENGINEERING.md](SCRIPT_02_FEATURE_ENGINEERING.md) - Create features

### **Model Training**
- [SCRIPT_03_MODEL_TRAINING.md](SCRIPT_03_MODEL_TRAINING.md) - Train models

### **API Server**
- [SCRIPT_04_FRAUD_DETECTION_API.md](SCRIPT_04_FRAUD_DETECTION_API.md) - FastAPI server

### **General**
- [HOW_TO_RUN_SCRIPTS.md](HOW_TO_RUN_SCRIPTS.md) - Run scripts guide
- [SCRIPT_TROUBLESHOOTING.md](SCRIPT_TROUBLESHOOTING.md) - Troubleshooting

---

## 📊 Execution Pipeline

```
STEP 1: Consolidate Data
├─ File: 01_consolidate_data.py
├─ Input: CSV files from data/
├─ Output: consolidated_claims.csv
└─ Time: ~2 minutes

        ↓

STEP 2: Feature Engineering
├─ File: 02_feature_engineering.py
├─ Input: consolidated_claims.csv
├─ Output: features_for_ml.csv (35 features)
└─ Time: ~3 minutes

        ↓

STEP 3: Model Training
├─ File: 03_model_training.py
├─ Input: features_for_ml.csv
├─ Output: Random Forest & XGBoost models
├─ Output: model_comparison_results.xlsx
└─ Time: ~5 minutes

        ↓

STEP 4: Start API Server
├─ File: 04_fraud_detection_api.py
├─ Input: Trained model (random_forest_model.pkl)
├─ Output: API running on port 8000
└─ Time: Immediate startup
```

---

## 🚀 Quick Start Commands

### **Run All in Sequence:**
```bash
# Step 1: Consolidate data
python scripts/01_consolidate_data.py

# Step 2: Feature engineering
python scripts/02_feature_engineering.py

# Step 3: Train models
python scripts/03_model_training.py

# Step 4: Start API
python -m uvicorn backend.04_fraud_detection_api:app --reload
```

### **Or Using VS Code Tasks:**
```bash
# Run through VS Code Tasks menu
# Ctrl+Shift+B → Select "Run Data Consolidation"
# Then "Run Feature Engineering"
# Then "Run Model Training"
```

### **Or Using Docker:**
```bash
# Everything runs inside Docker
docker-compose up
```

---

## 📋 Script Details

### **Script 1: 01_consolidate_data.py**
- **Purpose:** Load and consolidate claims data
- **Input:** Multiple CSV files
- **Output:** consolidated_claims.csv
- **Functions:** load_data(), consolidate_data(), validate_data()
- **Details:** See SCRIPT_01_CONSOLIDATE_DATA.md

### **Script 2: 02_feature_engineering.py**
- **Purpose:** Create 35 fraud detection features
- **Input:** consolidated_claims.csv
- **Output:** features_for_ml.csv
- **Features:** 35 total (temporal, amount, provider, patient, behavioral)
- **Details:** See SCRIPT_02_FEATURE_ENGINEERING.md

### **Script 3: 03_model_training.py**
- **Purpose:** Train and evaluate models
- **Input:** features_for_ml.csv
- **Output:** Trained models (.pkl files)
- **Output:** model_comparison_results.xlsx
- **Models:** Random Forest & XGBoost
- **Details:** See SCRIPT_03_MODEL_TRAINING.md

### **Script 4: 04_fraud_detection_api.py**
- **Purpose:** FastAPI server for predictions
- **Input:** Trained model
- **Output:** REST API on port 8000
- **Endpoints:** /health, /model/info, /predict, /predict/batch
- **Details:** See SCRIPT_04_FRAUD_DETECTION_API.md

---

## 🔗 Related Documentation

### **Installation & Docker**
- See: `docs/installation/` folder

### **API Testing**
- See: `POSTMAN_TESTING_GUIDE.md` (in docs/)

### **Feature Details**
- See: `FEATURE_ENGINEERING_GUIDE.md` (in docs/)

### **Model Training Details**
- See: `MODEL_TRAINING_GUIDE.md` (in docs/)

---

## ✅ Current Status

| Script | Status | Output |
|--------|--------|--------|
| 01_consolidate_data.py | ✅ Ready | consolidated_claims.csv |
| 02_feature_engineering.py | ✅ Ready | features_for_ml.csv |
| 03_model_training.py | ✅ Ready | Models + Excel results |
| 04_fraud_detection_api.py | ✅ Ready | API server |

All scripts are production-ready and tested.

---

## 📖 How to Use These Docs

### **Running for First Time?**
1. Read: [HOW_TO_RUN_SCRIPTS.md](HOW_TO_RUN_SCRIPTS.md)
2. Follow the steps in order

### **Troubleshooting Issues?**
1. Check: [SCRIPT_TROUBLESHOOTING.md](SCRIPT_TROUBLESHOOTING.md)
2. Then detailed script guide

### **Understanding a Specific Script?**
1. Read corresponding SCRIPT_XX guide

---

**Last Updated:** January 29, 2026

