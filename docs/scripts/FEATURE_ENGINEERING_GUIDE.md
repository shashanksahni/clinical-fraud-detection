# Feature Engineering Guide

## Overview

The Feature Engineering module transforms raw clinical claims data into ML-ready features for fraud detection. This document explains all features created, their purpose, and how they contribute to fraud detection.

**Input:** `consolidated_claims.csv`  
**Output:** `features_for_ml.csv`  
**Script:** `scripts/02_feature_engineering.py`

---

## Pipeline Stages

The feature engineering pipeline consists of 11 stages:

### Stage 1: Data Loading
- Loads consolidated claims dataset
- Converts date columns to datetime format
- Validates data structure

### Stage 2-8: Feature Creation (6 Categories)
Each category creates specific fraud indicators:

1. **Temporal Features** - Time-based anomalies
2. **Amount Features** - Unusual claim amounts
3. **Provider Risk Features** - Provider behavior indicators
4. **Patient Risk Features** - Patient profile indicators
5. **Diagnosis-Procedure Features** - Medical logic validation
6. **Behavioral Features** - Pattern-based indicators

### Stage 9-11: Output & Statistics
- Selects ML-ready features
- Generates feature statistics
- Saves to CSV

---

## Feature Categories

### 1. TEMPORAL FEATURES (Time-Based Red Flags)

| Feature | Description | Fraud Signal |
|---------|-------------|--------------|
| `days_to_claim` | Days between service and claim | Negative = backdated |
| `is_backdated` | Claim before service date (0/1) | 1 = Strong fraud indicator |
| `days_since_enrollment` | Days from enrollment to claim | Very recent = suspicious |
| `same_day_claim` | Service and claim same day (0/1) | Unusual pattern |
| `late_claim` | Submitted >30 days after service (0/1) | Violates normal workflow |
| `claim_month` | Month of claim (1-12) | Detect seasonal patterns |
| `claim_dow` | Day of week (0-6) | Detect weekend anomalies |

**Example Fraud Scenario:**
```
Service Date: 2026-01-15
Claim Date: 2026-01-10
days_to_claim = -5 (NEGATIVE = BACKDATED)
is_backdated = 1 ✓ Red Flag
```

---

### 2. AMOUNT FEATURES (Unusual Claim Amounts)

| Feature | Description | Fraud Signal |
|---------|-------------|--------------|
| `claim_amount` | Original claim amount | High amounts = higher risk |
| `approved_amount` | Amount approved by insurer | Discrepancy indicates issues |
| `amount_deviation_from_provider_avg` | Deviation from provider's typical claims | Large deviation = anomaly |
| `amount_deviation_from_patient_avg` | Deviation from patient's typical claims | Unusual for this patient |
| `approval_ratio` | Approved / Claimed (0-1) | Low ratio = high rejection |
| `claim_denied` | Partial/full denial (0/1) | Denied claims more suspicious |
| `claim_fully_denied` | 100% denial (0/1) | Strong fraud indicator |
| `amount_outlier` | >3 std dev from provider avg (0/1) | Statistical anomaly |
| `extreme_amount` | Top 5% highest claims (0/1) | Unusually high amount |

**Example Calculation:**
```
Provider Average Claim: $1,000
This Claim Amount: $8,500
Deviation = (8,500 - 1,000) / 1,000 = 7.5x
amount_deviation_from_provider_avg = 7.5 ✓ Major Red Flag
```

---

### 3. PROVIDER RISK FEATURES (Provider Profile)

| Feature | Description | Fraud Signal |
|---------|-------------|--------------|
| `provider_status_risk` | License status risk score | 0.1=Active, 0.7=Suspended, 1.0=Revoked |
| `provider_complaint_ratio` | Normalized complaint history (0-1) | Higher = more complaints |
| `provider_high_complaints` | Top 25% most complained (0/1) | Significant pattern |
| `provider_license_inactive` | No valid license (0/1) | Cannot legally practice |
| `provider_claim_frequency_risk` | >90th percentile claims (0/1) | Unusual volume |
| `specialty_procedure_match` | Specialty alignment (placeholder) | 1.0 = matches specialty |

**Provider Risk Score Mapping:**
```
Status: Active → Risk = 0.1 (LOW)
Status: Suspended → Risk = 0.7 (HIGH)
Status: Revoked → Risk = 1.0 (CRITICAL)
```

---

### 4. PATIENT RISK FEATURES (Patient Profile)

| Feature | Description | Fraud Signal |
|---------|-------------|--------------|
| `patient_elderly` | Age 65+ (0/1) | Higher healthcare needs |
| `patient_very_young` | Age <18 (0/1) | Unusual patterns in pediatrics |
| `patient_new` | <90 days enrollment (0/1) | New patients = higher risk |
| `patient_high_claim_frequency` | >90th percentile claims (0/1) | Unusually frequent visits |
| `patient_inactive` | Claims from inactive patient (0/1) | Should not submit claims |
| `patient_baseline_risk` | Historical risk score | Inherent patient risk |

**Patient Segmentation:**
```
Age < 18 → patient_very_young = 1
Age 18-64 → patient_very_young = 0, patient_elderly = 0
Age >= 65 → patient_elderly = 1

Enrollment < 90 days → patient_new = 1
Enrollment > 90 days → patient_new = 0
```

---

### 5. DIAGNOSIS-PROCEDURE FEATURES (Medical Logic)

| Feature | Description | Fraud Signal |
|---------|-------------|--------------|
| `diagnosis_procedure_match_score` | ICD-CPT alignment (0-1) | Poor match = invalid claim |
| `multiple_procedures` | >1 procedure per claim (0/1) | Bundling indicator |
| `excessive_procedures` | >3 procedures per claim (0/1) | Unusually high bundling |
| `num_procedures` | Count of procedures | Higher = more complex |

**Examples:**
```
Valid: Diagnosis=Pneumonia, Procedure=Chest X-ray → Match=1.0
Invalid: Diagnosis=Eye Disease, Procedure=Hip Surgery → Match=0.0
Suspicious: 5 different procedures on same date → excessive_procedures=1
```

---

### 6. BEHAVIORAL FEATURES (Pattern Analysis)

| Feature | Description | Fraud Signal |
|---------|-------------|--------------|
| `provider_claims_per_month` | Avg claims/month per provider | Fraud rings = high volume |
| `patient_claims_per_month` | Avg claims/month per patient | Over-utilization |
| `provider_procedure_concentration` | Focus on specific procedure (0-1) | 1.0=All same procedure |

**Provider Concentration Example:**
```
Provider submits 100 claims total:
- 95 claims for Procedure A (high concentration = 0.95)
- 5 claims for other procedures

High concentration suggests specialized fraud
(billing for one procedure repeatedly)
```

---

## Composite Fraud Risk Score

Combines all red flags with weighted scoring:

```
fraud_risk_score = 
    is_backdated * 25 +
    claim_fully_denied * 20 +
    provider_status_risk * 20 +
    amount_deviation_from_provider_avg * 15 +
    patient_inactive * 15 +
    patient_very_young * 10 +
    excessive_procedures * 10
```

**Score Interpretation:**
- **0-20:** Low risk (Normal claim)
- **21-50:** Medium risk (Monitor)
- **51-75:** High risk (Review required)
- **76-100:** Critical risk (Likely fraud)

**Normalized Score:** 0-100 scale for consistent interpretation

---

## ML Features Selected

**Total Features: 35**

### Features by Category:
- **Temporal:** 6 features
- **Amount:** 9 features
- **Provider Risk:** 5 features
- **Patient Risk:** 6 features
- **Behavioral:** 3 features
- **Composite Score:** 1 feature
- **Target Variable:** is_fraud

### Sample Feature Matrix:
```
| is_fraud | days_to_claim | is_backdated | claim_amount | ... | fraud_risk_score_normalized |
|----------|---------------|--------------|--------------|-----|---------------------------|
| 0        | 5             | 0            | 1500         | ... | 15                        |
| 1        | -3            | 1            | 8500         | ... | 87                        |
| 0        | 10            | 0            | 1200         | ... | 12                        |
| 1        | 0             | 0            | 2000         | ... | 65                        |
```

---

## Usage

### Run Feature Engineering
```bash
# Option 1: From VS Code (Run task)
# Select: "Run Feature Engineering (CMD)"

# Option 2: Manual execution
python scripts/02_feature_engineering.py

# Option 3: Batch file
run_feature_engineering.bat
```

### Output Files
- **Primary:** `data/features_for_ml.csv`
- **Log:** Console output with statistics

### Statistics Generated
```
📊 Fraud Distribution:
  - Legitimate claims: X (Y%)
  - Fraudulent claims: X (Y%)

🚨 Red Flag Indicators:
  - Backdated claims: X (Y%)
  - Claims fully denied: X (Y%)
  - Inactive patient claims: X (Y%)
  - Suspended providers: X (Y%)

📈 Feature Correlation with Fraud:
  - Top 10 features ranked by correlation
```

---

## Common Issues & Solutions

### Error: "bad operand type for unary ~: 'float'"
**Cause:** Column contains float/NaN values, can't use bitwise NOT operator  
**Fix:** Convert to boolean first: `(~df['column'].astype(bool)).astype(int)`

### Error: "incompatible index of inserted column with frame index"
**Cause:** Groupby result has different index than DataFrame  
**Fix:** Use `.transform()` for element-wise results, or `.apply()` for custom logic

### Missing Features in Output
**Cause:** Consolidated data missing required columns  
**Check:** Verify `01_consolidate_data.py` ran successfully

---

## Feature Engineering Best Practices

### 1. Handle Missing Values
```python
df['column'].fillna(df['column'].mean())
```

### 2. Normalize Skewed Distributions
```python
df['feature'] = df['feature'] / df['feature'].max()
```

### 3. Create Meaningful Bins
```python
pd.cut(df['age'], bins=[0, 18, 65, 100])
```

### 4. Validate Feature Distributions
```python
fraud_df[feature].describe()
```

### 5. Remove Redundant Features
```python
correlation_matrix = df.corr()
```

---

## Model Training Next Steps

Once features are generated:

1. **Data Preparation**
   - Handle missing values
   - Normalize/scale features
   - Split train/test

2. **Model Selection**
   - Random Forest (robust, interpretable)
   - XGBoost (high performance)
   - Logistic Regression (baseline)

3. **Model Training**
   - Train on 70% data
   - Validate on 15% data
   - Test on 15% data

4. **Evaluation Metrics**
   - Precision (avoid false positives)
   - Recall (catch all fraud)
   - F1-Score (balance)
   - ROC-AUC (overall performance)

---

## References

- **Temporal Patterns:** Time-based fraud indicators in healthcare
- **Amount Analysis:** Statistical outlier detection
- **Provider Risk:** License status, complaint history
- **Patient Risk:** Demographics, enrollment patterns
- **Behavioral Analysis:** Claim volume and concentration

---

## Support

For issues or questions:
1. Check error logs in console output
2. Review data in `data/consolidated_claims.csv`
3. Verify all columns are present
4. Run data consolidation script first

**Last Updated:** 2026-01-29
