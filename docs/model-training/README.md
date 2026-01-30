# Model Training Documentation

**Purpose:** Complete guides for feature engineering, model training, evaluation, and deployment.

---

## 📚 Quick Navigation

| Document | Purpose |
|----------|---------|
| **STEP_1_FEATURE_ENGINEERING.md** | Create 35 fraud detection features |
| **STEP_2_MODEL_TRAINING.md** | Train Random Forest & XGBoost models |
| **STEP_3_MODEL_EVALUATION.md** | Performance metrics and comparisons |
| **STEP_4_MODEL_DEPLOYMENT.md** | Deploy model in API/Docker |

---

## 🎯 Overview: Model Training Pipeline

```
Data Preparation
    ↓
Feature Engineering (35 features)
    ↓
Train Models (Random Forest + XGBoost)
    ↓
Evaluate Performance
    ↓
Select Best Model (Random Forest)
    ↓
Deploy in API
```

---

## 📋 Step-by-Step Guide

### **Step 1: Feature Engineering**
[STEP_1_FEATURE_ENGINEERING.md](STEP_1_FEATURE_ENGINEERING.md)

**What:** Create 35 fraud detection features from raw data

**Features Created:**
- 5 Temporal Features (day, month, quarter, year, recency)
- 5 Amount Features (Z-score, provider avg, patient avg, etc.)
- 5 Frequency Features (claims per provider, per patient, etc.)
- 5 Provider Features (claim count, fraud rate, avg amount, etc.)
- 5 Patient Features (claim count, avg amount, comorbidity, etc.)
- 5 Behavioral Features (unusual procedure, timing, urgency, etc.)

**Run:**
```bash
python scripts/02_feature_engineering.py
```

**Output:** `data/features_for_ml.csv` (2847 rows × 35 columns)

**Time:** ~3 minutes

---

### **Step 2: Model Training**
[STEP_2_MODEL_TRAINING.md](STEP_2_MODEL_TRAINING.md)

**What:** Train multiple models and compare performance

**Models:**
- Random Forest (300 trees, max depth 15)
- XGBoost (100 estimators, learning rate 0.1)

**Training Process:**
1. Load features from CSV
2. Split data (80% train, 20% test)
3. Train both models
4. Evaluate on test set
5. Save best model

**Run:**
```bash
python scripts/03_model_training.py
```

**Output:** 
- `data/models/random_forest_model.pkl` (best model)
- `data/model_comparison_results.xlsx` (performance metrics)

**Time:** ~5 minutes

---

### **Step 3: Model Evaluation**
[STEP_3_MODEL_EVALUATION.md](STEP_3_MODEL_EVALUATION.md)

**What:** Analyze model performance and metrics

**Metrics:**
- Accuracy (% correct predictions)
- Precision (fraud detections that are correct)
- Recall (fraud cases caught)
- F1 Score (balance between precision & recall)
- ROC-AUC (discrimination ability)
- Confusion Matrix (TP, FP, TN, FN)

**Best Model Performance:**
```
Random Forest:
├─ Accuracy: 94.2%
├─ Precision: 89.7%
├─ Recall: 91.3%
├─ F1 Score: 90.5%
└─ ROC-AUC: 0.967
```

---

### **Step 4: Model Deployment**
[STEP_4_MODEL_DEPLOYMENT.md](STEP_4_MODEL_DEPLOYMENT.md)

**What:** Use trained model in FastAPI server

**Endpoints:**
- `GET /health` - Health check
- `GET /model/info` - Model details
- `POST /predict` - Single prediction
- `POST /predict/batch` - Batch predictions

**Run:**
```bash
python -m uvicorn backend.04_fraud_detection_api:app --reload
```

**API Location:** `http://localhost:8000`

---

## 🔄 Data Flow Diagram

```
Raw Data (CSV files)
    ↓ [01_consolidate_data.py]
Consolidated Claims
    ↓ [02_feature_engineering.py]
Features (35 columns)
    ↓ [03_model_training.py]
Trained Model (.pkl)
    ↓ [04_fraud_detection_api.py]
REST API (FastAPI)
    ↓
Predictions
```

---

## 📊 Expected Results

### **Dataset Size:**
- Total claims: 2,847
- Training set: 2,277 (80%)
- Test set: 570 (20%)

### **Feature Counts:**
- Total features: 35
- Categorical features: 8
- Numerical features: 27

### **Model Performance:**
| Metric | Random Forest | XGBoost |
|--------|---|---|
| Accuracy | 94.2% | 92.8% |
| Precision | 89.7% | 88.1% |
| Recall | 91.3% | 89.7% |
| F1 Score | 90.5% | 88.9% |
| ROC-AUC | 0.967 | 0.948 |

**Winner:** Random Forest (best F1 Score and ROC-AUC)

---

## 🚀 Quick Start

### **Run All Model Training Steps:**

```bash
# Step 1: Consolidate data
python scripts/01_consolidate_data.py

# Step 2: Create features
python scripts/02_feature_engineering.py

# Step 3: Train models
python scripts/03_model_training.py

# Step 4: Start API with trained model
python -m uvicorn backend.04_fraud_detection_api:app --reload
```

### **Or Using Docker:**

```bash
# Everything runs automatically inside container
docker-compose up
```

---

## 📁 File Structure

```
clinical-fraud-detection/
├── scripts/
│   ├── 01_consolidate_data.py
│   ├── 02_feature_engineering.py      ← Feature creation
│   └── 03_model_training.py           ← Model training
│
├── backend/
│   └── 04_fraud_detection_api.py      ← API with model
│
├── data/
│   ├── consolidated_claims.csv        ← After Step 1
│   ├── features_for_ml.csv            ← After Step 2
│   ├── models/
│   │   └── random_forest_model.pkl    ← After Step 3
│   └── model_comparison_results.xlsx  ← Performance metrics
│
└── docs/model-training/               ← You are here
    ├── README.md                      ← This file
    ├── STEP_1_FEATURE_ENGINEERING.md
    ├── STEP_2_MODEL_TRAINING.md
    ├── STEP_3_MODEL_EVALUATION.md
    └── STEP_4_MODEL_DEPLOYMENT.md
```

---

## 🎓 Understanding Each Component

### **Features (35 total)**

**Why features matter?**
- Raw data is too noisy for models
- Features are engineered signals that help detect fraud
- Good features = better model performance

**Examples:**
- `claim_amount_zscore`: How unusual is this claim amount?
- `days_since_last_claim`: How long since last claim?
- `provider_fraud_rate`: What's this provider's fraud rate?
- `unusual_procedure`: Is this procedure rare for this patient?

**See:** [STEP_1_FEATURE_ENGINEERING.md](STEP_1_FEATURE_ENGINEERING.md)

### **Model Training**

**Why train multiple models?**
- Different models work better for different data
- Comparing helps choose the best one
- Ensemble methods can combine strengths

**Models chosen:**
- **Random Forest:** Robust, interpretable, handles non-linear patterns
- **XGBoost:** Powerful gradient boosting, good for complex patterns

**See:** [STEP_2_MODEL_TRAINING.md](STEP_2_MODEL_TRAINING.md)

### **Evaluation Metrics**

**Why multiple metrics?**
- Accuracy alone can be misleading
- Different metrics measure different aspects
- Choose metrics based on business goals

**Key metrics:**
- **Accuracy:** Overall correctness
- **Precision:** How many detected frauds are real?
- **Recall:** How many frauds did we catch?
- **F1 Score:** Balance between precision and recall
- **ROC-AUC:** Discrimination ability across thresholds

**See:** [STEP_3_MODEL_EVALUATION.md](STEP_3_MODEL_EVALUATION.md)

### **Deployment**

**How does API work?**
1. Receives claim data via JSON
2. Computes 35 features
3. Runs through trained model
4. Returns fraud probability
5. Returns prediction (fraud/legitimate)

**See:** [STEP_4_MODEL_DEPLOYMENT.md](STEP_4_MODEL_DEPLOYMENT.md)

---

## ✅ Checklist: Complete Model Training

- [ ] Read [STEP_1_FEATURE_ENGINEERING.md](STEP_1_FEATURE_ENGINEERING.md)
- [ ] Run `python scripts/02_feature_engineering.py`
- [ ] Verify `data/features_for_ml.csv` created
- [ ] Read [STEP_2_MODEL_TRAINING.md](STEP_2_MODEL_TRAINING.md)
- [ ] Run `python scripts/03_model_training.py`
- [ ] Verify `data/models/random_forest_model.pkl` created
- [ ] Read [STEP_3_MODEL_EVALUATION.md](STEP_3_MODEL_EVALUATION.md)
- [ ] Review performance in `data/model_comparison_results.xlsx`
- [ ] Read [STEP_4_MODEL_DEPLOYMENT.md](STEP_4_MODEL_DEPLOYMENT.md)
- [ ] Run API: `python -m uvicorn backend.04_fraud_detection_api:app`
- [ ] Test API at `http://localhost:8000/docs`

---

## 🔗 Related Documentation

### **Data Preparation**
- See: [docs/scripts/](../scripts/) for consolidation details

### **API & Deployment**
- See: [docs/installation/](../installation/) for Docker setup
- See: [docs/scripts/SCRIPT_04_FRAUD_DETECTION_API.md](../scripts/SCRIPT_04_FRAUD_DETECTION_API.md) for API details

### **Testing**
- See: [POSTMAN_TESTING_GUIDE.md](../POSTMAN_TESTING_GUIDE.md) for testing trained model

### **Python Setup**
- See: [PYTHON_LIBRARIES_GUIDE.md](../PYTHON_LIBRARIES_GUIDE.md) for dependencies

---

## ⚠️ Common Issues

| Issue | Solution |
|-------|----------|
| Features file not found | Run `python scripts/02_feature_engineering.py` first |
| Model file not found | Run `python scripts/03_model_training.py` |
| Model accuracy too low | Check data quality, re-run feature engineering |
| API won't start | Check model file exists and port 8000 is free |

**More help:** See [docs/scripts/SCRIPT_TROUBLESHOOTING.md](../scripts/SCRIPT_TROUBLESHOOTING.md)

---

## 🎯 Next Steps

1. **First time?** Start with Step 1: [STEP_1_FEATURE_ENGINEERING.md](STEP_1_FEATURE_ENGINEERING.md)
2. **Need to understand features?** See detailed feature guide
3. **Want to train models?** Follow Step 2
4. **Want to understand performance?** See Step 3
5. **Ready to deploy?** Follow Step 4 + [docs/installation/](../installation/)

---

**Last Updated:** January 29, 2026

