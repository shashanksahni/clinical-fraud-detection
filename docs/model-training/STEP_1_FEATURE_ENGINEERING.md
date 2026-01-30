# Step 1: Feature Engineering Guide

## Overview

Feature engineering is the process of creating meaningful features from raw data that help machine learning models detect fraud patterns.

---

## 🎯 What is Feature Engineering?

**Raw Data:**
- Claim amount: 5000
- Claim date: 2024-01-15
- Patient ID: P123
- Provider ID: PR456

**Features:**
- Claim amount Z-score: 2.3 (2.3 std devs above mean)
- Days since last claim: 45
- Provider fraud rate: 8.2%
- Patient claim frequency: 3 claims/month
- Unusual procedure: Yes (1)

**Why?** Models work better with engineered features than raw data.

---

## 📊 The 35 Features

### **Category 1: Temporal Features (5)**

| Feature | What It Measures | Example |
|---------|-----------------|---------|
| `claim_month` | Month of claim (1-12) | 1 (January) |
| `claim_quarter` | Quarter of year (1-4) | 1 (Q1) |
| `claim_year` | Year of claim | 2024 |
| `day_of_week` | Day of week (1-7) | 3 (Tuesday) |
| `days_since_last_claim` | Days between claims | 45 |

**Why?** Fraud may have temporal patterns (certain times of year, days of week)

**Code:**
```python
df['claim_month'] = df['claim_date'].dt.month
df['days_since_last_claim'] = df.groupby('patient_id')['claim_date'].diff().dt.days
```

---

### **Category 2: Amount Features (5)**

| Feature | What It Measures | Example |
|---------|-----------------|---------|
| `claim_amount_zscore` | How unusual is this amount? | 2.1 (unusual) |
| `claim_amount_vs_provider_avg` | Ratio to provider average | 1.5 (50% above avg) |
| `claim_amount_vs_patient_avg` | Ratio to patient average | 2.0 (2x average) |
| `claim_amount_vs_procedure_avg` | Ratio to procedure average | 1.2 (20% above avg) |
| `claim_amount_percentile` | Percentile in distribution | 0.95 (top 5%) |

**Why?** Unusual claim amounts are fraud indicators

**Code:**
```python
provider_avg = df.groupby('provider_id')['claim_amount'].transform('mean')
df['claim_amount_vs_provider_avg'] = df['claim_amount'] / provider_avg
```

---

### **Category 3: Frequency Features (5)**

| Feature | What It Measures | Example |
|---------|-----------------|---------|
| `claims_per_patient_per_month` | Patient claim frequency | 2.5 claims/month |
| `claims_per_provider_per_month` | Provider claim frequency | 150 claims/month |
| `claims_per_procedure_per_month` | Procedure frequency | 5 claims/month |
| `patient_claim_count_last_30days` | Recent patient activity | 3 claims |
| `provider_claim_count_last_30days` | Recent provider activity | 45 claims |

**Why?** Unusual patterns (too many/too few claims) indicate fraud

**Code:**
```python
df['claims_per_patient'] = df.groupby('patient_id').size() / num_months
```

---

### **Category 4: Provider Features (5)**

| Feature | What It Measures | Example |
|---------|-----------------|---------|
| `provider_claim_count` | Total claims by provider | 1,250 |
| `provider_fraud_rate` | % of fraudulent claims | 8.2% |
| `provider_avg_claim_amount` | Average claim value | $4,500 |
| `provider_claim_std` | Variability in claims | $2,100 |
| `provider_days_active` | Days since first claim | 365 |

**Why?** Some providers have higher fraud rates

**Code:**
```python
provider_stats = df.groupby('provider_id').agg({
    'claim_amount': ['mean', 'std'],
    'is_fraud': 'mean'
})
```

---

### **Category 5: Patient Features (5)**

| Feature | What It Measures | Example |
|---------|-----------------|---------|
| `patient_claim_count` | Total claims by patient | 42 |
| `patient_avg_claim_amount` | Average claim value | $3,200 |
| `patient_comorbidity_count` | Number of conditions | 3 |
| `patient_claim_std` | Variability in claims | $1,500 |
| `patient_days_active` | Days since first claim | 180 |

**Why?** Patient history and characteristics affect fraud risk

**Code:**
```python
patient_stats = df.groupby('patient_id').agg({
    'claim_amount': ['mean', 'std'],
    'comorbidity_count': 'first'
})
```

---

### **Category 6: Behavioral Features (5)**

| Feature | What It Measures | Example |
|---------|-----------------|---------|
| `unusual_procedure_for_patient` | Rare procedure for patient | 1 (unusual) |
| `unusual_claim_timing` | Unusual timing pattern | 1 (weekend claim) |
| `claim_amount_unusual` | Amount is statistical outlier | 1 (yes) |
| `claim_urgency_score` | How urgent is claim? | 0.8 (high) |
| `claim_complexity_score` | How complex is claim? | 0.6 (medium) |

**Why?** Behavioral anomalies are strong fraud indicators

**Code:**
```python
df['unusual_procedure_for_patient'] = df.apply(
    lambda row: 1 if row['procedure'] not in 
    patient_procedures[row['patient_id']] else 0
)
```

---

## 🔄 Feature Engineering Process

### **Step 1: Load Data**
```python
import pandas as pd

# Load consolidated data
df = pd.read_csv('data/consolidated_claims.csv')
print(f"Data shape: {df.shape}")  # (2847, X columns)
```

### **Step 2: Create Temporal Features**
```python
df['claim_date'] = pd.to_datetime(df['claim_date'])
df['claim_month'] = df['claim_date'].dt.month
df['claim_quarter'] = df['claim_date'].dt.quarter
df['claim_year'] = df['claim_date'].dt.year
df['day_of_week'] = df['claim_date'].dt.dayofweek
df['days_since_last_claim'] = df.groupby('patient_id')['claim_date'].diff().dt.days
```

### **Step 3: Create Amount Features**
```python
# Z-score normalization
from scipy import stats

df['claim_amount_zscore'] = stats.zscore(df['claim_amount'])

# Ratios to averages
provider_avg = df.groupby('provider_id')['claim_amount'].transform('mean')
df['claim_amount_vs_provider_avg'] = df['claim_amount'] / provider_avg
```

### **Step 4: Create Frequency Features**
```python
# Aggregations by patient/provider
patient_freq = df.groupby('patient_id').size() / (len(df) / 365)
df['claims_per_patient_per_month'] = df['patient_id'].map(patient_freq)
```

### **Step 5: Create Provider Features**
```python
provider_agg = df.groupby('provider_id').agg({
    'claim_amount': 'mean',
    'is_fraud': 'mean',
    'provider_id': 'count'
}).rename(columns={'provider_id': 'claim_count'})

df = df.merge(provider_agg, on='provider_id', how='left')
```

### **Step 6: Create Patient Features**
```python
patient_agg = df.groupby('patient_id').agg({
    'claim_amount': ['mean', 'std'],
    'comorbidity_count': 'first'
})

df = df.merge(patient_agg, on='patient_id', how='left')
```

### **Step 7: Create Behavioral Features**
```python
# Unusual procedures
patient_procedures = df.groupby('patient_id')['procedure_code'].apply(set)
df['unusual_procedure'] = df.apply(
    lambda row: 0 if row['procedure_code'] in patient_procedures[row['patient_id']] else 1
)

# Statistical outliers
df['claim_amount_unusual'] = (df['claim_amount_zscore'].abs() > 2).astype(int)
```

### **Step 8: Save Features**
```python
# Select all feature columns
feature_cols = [col for col in df.columns if col not in 
                ['patient_id', 'provider_id', 'claim_id', 'claim_date']]

# Save
df[feature_cols].to_csv('data/features_for_ml.csv', index=False)
print(f"Features saved: {len(feature_cols)} columns")
```

---

## 📈 Feature Statistics

After creating all 35 features, you should have:

```
Dataset: features_for_ml.csv
├─ Rows: 2,847 (claims)
├─ Columns: 35 (features)
├─ Data types: 
│  ├─ Numerical: 27 columns
│  └─ Categorical: 8 columns (encoded as numbers)
├─ Missing values: 0
└─ Duplicates: 0
```

---

## ✅ Feature Quality Checklist

- [ ] All 35 features created
- [ ] No missing values (NaN)
- [ ] No duplicate rows
- [ ] Numerical features in reasonable ranges
- [ ] Categorical features encoded numerically
- [ ] Data types correct (int/float)
- [ ] File saved as `data/features_for_ml.csv`
- [ ] File contains exactly 2847 rows

---

## 🔍 Inspecting Features

### **Check feature names and types:**
```python
import pandas as pd
df = pd.read_csv('data/features_for_ml.csv')
print(df.info())
print(df.head())
```

### **Check feature statistics:**
```python
print(df.describe())
```

### **Check for missing values:**
```python
print(df.isnull().sum())
```

### **Check for duplicates:**
```python
print(f"Duplicates: {df.duplicated().sum()}")
```

### **Check feature correlations:**
```python
import matplotlib.pyplot as plt
plt.figure(figsize=(15, 12))
plt.imshow(df.corr(), cmap='coolwarm')
plt.colorbar()
plt.show()
```

---

## 🚀 Running Feature Engineering

### **Command:**
```bash
python scripts/02_feature_engineering.py
```

### **Expected Output:**
```
✅ Loading consolidated data...
✅ Creating temporal features...
✅ Creating amount features...
✅ Creating frequency features...
✅ Creating provider features...
✅ Creating patient features...
✅ Creating behavioral features...
✅ Feature engineering complete!
✅ Output: data/features_for_ml.csv
✅ Total features: 35
✅ Dataset shape: (2847, 35)
```

### **Time:** ~3 minutes

---

## 💡 Why These Specific Features?

### **Temporal Features**
- Fraud may be seasonal (e.g., end of year for insurance bonuses)
- Some days have higher fraud rates (e.g., weekends when harder to verify)
- Recency matters (recent patterns more relevant)

### **Amount Features**
- Fraudsters often submit unusual amounts
- Significantly above/below provider average = red flag
- Statistical outliers are suspicious

### **Frequency Features**
- Too many claims in short period = suspicious
- Unusual patterns deviate from patient/provider baseline
- Sudden changes in frequency indicate fraud

### **Provider Features**
- Some providers have higher fraud rates (systemic issues)
- Provider characteristics affect claim distribution
- New providers have higher risk

### **Patient Features**
- Patient history indicates normal behavior
- Comorbidities affect expected claims
- Outliers from patient baseline = suspicious

### **Behavioral Features**
- Procedures outside patient's normal set = red flag
- Unusual timing (overnight, weekends) = suspicious
- Rapid claim submission = red flag
- Complexity mismatch (simple procedure, high cost) = suspicious

---

## 🔗 Next Steps

1. **Run this step:** `python scripts/02_feature_engineering.py`
2. **Verify output:** Check `data/features_for_ml.csv` exists and has 35 columns
3. **Next step:** [STEP_2_MODEL_TRAINING.md](STEP_2_MODEL_TRAINING.md)

---

## 📚 Additional Resources

- Feature engineering concepts: See `FEATURE_ENGINEERING_GUIDE.md` (in docs/)
- Detailed code: See `scripts/02_feature_engineering.py`
- Data preparation: See [docs/scripts/HOW_TO_RUN_SCRIPTS.md](../scripts/HOW_TO_RUN_SCRIPTS.md)

---

**Last Updated:** January 29, 2026

