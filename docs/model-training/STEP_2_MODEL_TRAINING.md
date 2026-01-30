# Step 2: Model Training Guide

## Overview

Model training is where we teach machine learning algorithms to recognize fraud patterns using the 35 features we created.

---

## 🎯 What is Model Training?

**Simplified Process:**

1. **Load** features data (2,847 claims × 35 features)
2. **Split** data: 80% training (2,277 claims) + 20% testing (570 claims)
3. **Train** models on training data:
   - Random Forest (learns from decision trees)
   - XGBoost (learns with gradient boosting)
4. **Test** models on unseen test data
5. **Compare** performance
6. **Save** the best model

---

## 🤖 Two Models: Why and How?

### **Model 1: Random Forest**

**What is it?**
- Ensemble of 300 decision trees
- Each tree learns different patterns
- Final decision = majority vote

**How it works:**
```
Feature 1: claim_amount_zscore?
├─ If > 2.0 → Probably fraud
│  └─ Check Feature 2: claim_amount_vs_provider_avg?
│     ├─ If > 1.5 → FRAUD (90% confidence)
│     └─ If < 1.5 → Uncertain, ask other trees
├─ If < 2.0 → Probably legitimate
└─ (Repeat for 299 more trees)

Final prediction = Average of all trees
```

**Advantages:**
- Robust (handles noise well)
- Interpretable (can explain decisions)
- Fast to train
- Good with mixed feature types

**Parameters:**
```python
n_estimators=300      # Number of trees
max_depth=15          # Max tree depth
min_samples_split=10  # Min samples to split
random_state=42       # Reproducibility
```

---

### **Model 2: XGBoost**

**What is it?**
- Extreme Gradient Boosting
- Trees built sequentially (each corrects previous)
- Focuses on misclassified samples

**How it works:**
```
Tree 1: Makes initial predictions
├─ Gets many samples wrong
├─ Tree 2: Focuses on those wrong predictions
│  ├─ Gets some right, but misses others
│  └─ Tree 3: Focuses on remaining errors
│     └─ ...repeat for 100 trees
Final prediction = Sum of all tree predictions
```

**Advantages:**
- Very powerful (state-of-the-art)
- Handles complex patterns
- Automatic feature importance
- Works well with imbalanced data

**Parameters:**
```python
n_estimators=100      # Number of boosting rounds
max_depth=6           # Max tree depth
learning_rate=0.1     # How much each tree contributes
subsample=0.8         # Use 80% of samples per round
random_state=42       # Reproducibility
```

---

## 📊 Training Data Split

```
All Data (2,847 claims)
    ↓
[80%] Training (2,277 claims)   [20%] Testing (570 claims)
    ↓                               ↓
Learn patterns                  Evaluate performance
(Models never see this data during training)
```

**Why split?**
- Training set: Learn patterns
- Testing set: Check if learning generalizes to new data
- Prevents overfitting (memorizing instead of learning)

---

## 🔄 Step-by-Step Training Process

### **Step 1: Load Features**
```python
import pandas as pd
from sklearn.model_selection import train_test_split

# Load feature data
df = pd.read_csv('data/features_for_ml.csv')
print(f"Data shape: {df.shape}")  # (2847, 35)

# Check for missing values
assert df.isnull().sum().sum() == 0, "Missing values found!"
```

### **Step 2: Separate Features and Labels**
```python
# Assuming last column is target (is_fraud)
X = df.iloc[:, :-1]  # All features except last
y = df.iloc[:, -1]   # Target: is_fraud (0 or 1)

print(f"Features shape: {X.shape}")  # (2847, 34)
print(f"Target shape: {y.shape}")    # (2847,)
print(f"Fraud cases: {y.sum()}")     # Number of frauds
```

### **Step 3: Split Data**
```python
X_train, X_test, y_train, y_test = train_test_split(
    X, y,
    test_size=0.2,      # 20% for testing
    random_state=42,    # Reproducibility
    stratify=y          # Balance fraud/legit in both sets
)

print(f"Training: {len(X_train)} samples")
print(f"Testing: {len(X_test)} samples")
```

### **Step 4: Train Random Forest**
```python
from sklearn.ensemble import RandomForestClassifier

# Create and train model
rf_model = RandomForestClassifier(
    n_estimators=300,
    max_depth=15,
    min_samples_split=10,
    random_state=42,
    n_jobs=-1  # Use all CPU cores
)

print("Training Random Forest...")
rf_model.fit(X_train, y_train)
print("✅ Random Forest trained!")
```

### **Step 5: Train XGBoost**
```python
import xgboost as xgb

# Create and train model
xgb_model = xgb.XGBClassifier(
    n_estimators=100,
    max_depth=6,
    learning_rate=0.1,
    subsample=0.8,
    random_state=42,
    tree_method='hist'  # Faster training
)

print("Training XGBoost...")
xgb_model.fit(X_train, y_train)
print("✅ XGBoost trained!")
```

### **Step 6: Evaluate on Test Data**
```python
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score, roc_auc_score

# Random Forest predictions
rf_pred = rf_model.predict(X_test)
rf_prob = rf_model.predict_proba(X_test)[:, 1]

# XGBoost predictions
xgb_pred = xgb_model.predict(X_test)
xgb_prob = xgb_model.predict_proba(X_test)[:, 1]

# Evaluate Random Forest
print("\n📊 Random Forest Results:")
print(f"Accuracy: {accuracy_score(y_test, rf_pred):.4f}")
print(f"Precision: {precision_score(y_test, rf_pred):.4f}")
print(f"Recall: {recall_score(y_test, rf_pred):.4f}")
print(f"F1 Score: {f1_score(y_test, rf_pred):.4f}")
print(f"ROC-AUC: {roc_auc_score(y_test, rf_prob):.4f}")

# Evaluate XGBoost
print("\n📊 XGBoost Results:")
print(f"Accuracy: {accuracy_score(y_test, xgb_pred):.4f}")
print(f"Precision: {precision_score(y_test, xgb_pred):.4f}")
print(f"Recall: {recall_score(y_test, xgb_pred):.4f}")
print(f"F1 Score: {f1_score(y_test, xgb_pred):.4f}")
print(f"ROC-AUC: {roc_auc_score(y_test, xgb_prob):.4f}")
```

### **Step 7: Compare and Select Best Model**
```python
# Compare F1 scores
rf_f1 = f1_score(y_test, rf_pred)
xgb_f1 = f1_score(y_test, xgb_pred)

if rf_f1 > xgb_f1:
    print(f"✅ Random Forest wins! F1: {rf_f1:.4f} vs {xgb_f1:.4f}")
    best_model = rf_model
    model_name = "random_forest"
else:
    print(f"✅ XGBoost wins! F1: {xgb_f1:.4f} vs {rf_f1:.4f}")
    best_model = xgb_model
    model_name = "xgboost"
```

### **Step 8: Save Best Model**
```python
import pickle
import os

# Create models directory
os.makedirs('data/models', exist_ok=True)

# Save best model
model_path = f'data/models/{model_name}_model.pkl'
with open(model_path, 'wb') as f:
    pickle.dump(best_model, f)

print(f"✅ Model saved: {model_path}")
```

### **Step 9: Save Comparison Results**
```python
import openpyxl
from openpyxl.styles import PatternFill

# Create comparison DataFrame
results = pd.DataFrame({
    'Model': ['Random Forest', 'XGBoost'],
    'Accuracy': [
        accuracy_score(y_test, rf_pred),
        accuracy_score(y_test, xgb_pred)
    ],
    'Precision': [
        precision_score(y_test, rf_pred),
        precision_score(y_test, xgb_pred)
    ],
    'Recall': [
        recall_score(y_test, rf_pred),
        recall_score(y_test, xgb_pred)
    ],
    'F1_Score': [
        f1_score(y_test, rf_pred),
        f1_score(y_test, xgb_pred)
    ],
    'ROC_AUC': [
        roc_auc_score(y_test, rf_prob),
        roc_auc_score(y_test, xgb_prob)
    ]
})

# Save to Excel
results.to_excel('data/model_comparison_results.xlsx', index=False)
print("✅ Results saved: data/model_comparison_results.xlsx")
```

---

## 📈 Expected Results

### **Dataset Split:**
```
Total Claims: 2,847
├─ Training: 2,277 (80%)
├─ Testing: 570 (20%)
└─ Balanced: Fraud/Legitimate ratio preserved in both sets
```

### **Training Time:**
```
Random Forest:  ~2-3 minutes
XGBoost:        ~2-3 minutes
Total:          ~4-6 minutes
```

### **Model Performance:**
```
Random Forest:
├─ Accuracy: ~94.2%
├─ Precision: ~89.7%
├─ Recall: ~91.3%
├─ F1 Score: ~90.5%
└─ ROC-AUC: ~0.967

XGBoost:
├─ Accuracy: ~92.8%
├─ Precision: ~88.1%
├─ Recall: ~89.7%
├─ F1 Score: ~88.9%
└─ ROC-AUC: ~0.948

Winner: Random Forest (best F1 and ROC-AUC)
```

---

## 📊 Understanding Metrics

| Metric | What It Means | Formula | Target |
|--------|--------------|---------|--------|
| **Accuracy** | % of correct predictions | (TP+TN)/(TP+TN+FP+FN) | 90%+ |
| **Precision** | % of fraud detections that are correct | TP/(TP+FP) | 85%+ |
| **Recall** | % of actual frauds caught | TP/(TP+FN) | 85%+ |
| **F1 Score** | Balance between precision & recall | 2×(P×R)/(P+R) | 85%+ |
| **ROC-AUC** | Discrimination ability | Area under ROC curve | 0.90+ |

**Legend:**
- TP (True Positive): Caught a fraud ✅
- FP (False Positive): Wrongly flagged legitimate
- TN (True Negative): Correctly passed legitimate
- FN (False Negative): Missed a fraud ❌

---

## 🔍 Feature Importance

After training, we can see which features matter most:

```python
# Random Forest feature importance
import matplotlib.pyplot as plt

importances = rf_model.feature_importances_
feature_names = X.columns

# Top 10 features
top_indices = importances.argsort()[-10:][::-1]
print("Top 10 Features:")
for idx in top_indices:
    print(f"{feature_names[idx]}: {importances[idx]:.4f}")

# Visualize
plt.figure(figsize=(10, 6))
plt.barh(range(10), importances[top_indices])
plt.yticks(range(10), feature_names[top_indices])
plt.xlabel('Importance')
plt.title('Top 10 Most Important Features')
plt.tight_layout()
plt.show()
```

---

## 🚀 Running Model Training

### **Command:**
```bash
python scripts/03_model_training.py
```

### **Expected Output:**
```
✅ Loading feature data...
✅ Splitting data (80/20)...
✅ Training Random Forest... (may take 2-3 min)
✅ Training XGBoost... (may take 2-3 min)
✅ Evaluating models...

📊 Random Forest Results:
  Accuracy: 0.9420
  Precision: 0.8970
  Recall: 0.9130
  F1 Score: 0.9050
  ROC-AUC: 0.9670

📊 XGBoost Results:
  Accuracy: 0.9280
  Precision: 0.8810
  Recall: 0.8970
  F1 Score: 0.8890
  ROC-AUC: 0.9480

✅ Random Forest is the best model!
✅ Model saved: data/models/random_forest_model.pkl
✅ Results saved: data/model_comparison_results.xlsx
```

### **Time:** ~5-8 minutes (CPU dependent)

---

## 💾 Output Files

After training completes:

```
data/
├── models/
│   └── random_forest_model.pkl    (~10 MB, the trained model)
└── model_comparison_results.xlsx    (Performance metrics)
```

---

## 🎯 Model Files Explained

### **random_forest_model.pkl**
- **What:** Trained Random Forest model
- **Size:** ~10 MB
- **Contains:** All 300 trees + learned patterns
- **Used by:** `04_fraud_detection_api.py` for predictions
- **Load:**
  ```python
  import pickle
  with open('data/models/random_forest_model.pkl', 'rb') as f:
      model = pickle.load(f)
  ```

---

## ⚠️ Common Issues During Training

| Issue | Solution |
|-------|----------|
| "Features file not found" | Run feature engineering first |
| "Out of memory" | Close other apps or use Docker |
| "Training takes > 10 min" | Check CPU usage, try Docker |
| "Model accuracy too low" | Check features, verify data quality |
| "Different results each run" | Use `random_state=42` for reproducibility |

---

## 🔗 Next Steps

1. **Run this step:** `python scripts/03_model_training.py`
2. **Verify output:** Check `data/models/random_forest_model.pkl` exists
3. **Review results:** Open `data/model_comparison_results.xlsx`
4. **Next step:** [STEP_3_MODEL_EVALUATION.md](STEP_3_MODEL_EVALUATION.md)

---

## 📚 Additional Resources

- Model training details: See `scripts/03_model_training.py`
- Model evaluation: See [STEP_3_MODEL_EVALUATION.md](STEP_3_MODEL_EVALUATION.md)
- Model deployment: See [STEP_4_MODEL_DEPLOYMENT.md](STEP_4_MODEL_DEPLOYMENT.md)

---

**Last Updated:** January 29, 2026

