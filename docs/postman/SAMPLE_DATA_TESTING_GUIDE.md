# Sample Data Testing Guide

## Overview

This guide explains how to test the Fraud Detection API using the 5 pre-configured sample claims.

---

## 📊 The 5 Sample Claims

### **Claim C001: Legitimate (Routine Service)**

**Scenario:** Established patient, routine follow-up

**Data:**
```json
{
  "claim_amount": 2500,
  "patient_id": "P001",
  "provider_id": "PR001",
  "claim_date": "2024-01-15",
  "procedure_code": "99213"
}
```

**Why Legitimate:**
- ✅ Normal amount ($2,500)
- ✅ Established patient (P001)
- ✅ Trusted provider (PR001)
- ✅ Routine procedure (99213 = office visit)
- ✅ No red flags

**Expected Result:**
- Fraud Probability: ~15%
- Is Fraud: 0 (No)
- Prediction: Legitimate ✅

**Use Case:** Verify model correctly identifies normal claims

---

### **Claim C002: Fraudulent (Multiple Red Flags)**

**Scenario:** Suspicious claim with multiple fraud indicators

**Data:**
```json
{
  "claim_amount": 50000,
  "patient_id": "P002",
  "provider_id": "PR999",
  "claim_date": "2024-01-15",
  "procedure_code": "99415"
}
```

**Why Fraudulent:**
- ❌ Extremely high amount ($50,000 vs typical $2,500)
- ❌ Unknown provider (PR999 with high fraud rate)
- ❌ New patient (P002)
- ❌ Unusual procedure code (99415)
- ❌ Multiple risk factors combined

**Expected Result:**
- Fraud Probability: ~78%
- Is Fraud: 1 (Yes)
- Prediction: Fraud ⚠️

**Use Case:** Verify model detects obvious fraud patterns

---

### **Claim C003: Moderate Risk (Elevated Amount)**

**Scenario:** Claim with some risk factors but from known provider

**Data:**
```json
{
  "claim_amount": 3500,
  "patient_id": "P003",
  "provider_id": "PR003",
  "claim_date": "2024-01-15",
  "procedure_code": "99214"
}
```

**Why Moderate Risk:**
- ⚠️ Elevated amount ($3,500 above average)
- ✅ Known provider (PR003 is reputable)
- ⚠️ New patient (P003)
- ✅ Standard procedure (99214 = office visit with exam)
- ⚠️ Needs review but likely legitimate

**Expected Result:**
- Fraud Probability: ~42%
- Is Fraud: 0 (No - borderline but passes)
- Prediction: Legitimate (with caution) ⚠️

**Use Case:** Verify model handles ambiguous cases reasonably

---

### **Claim C004: Legitimate (Established Relationship)**

**Scenario:** Follow-up claim from same patient-provider pair

**Data:**
```json
{
  "claim_amount": 1500,
  "patient_id": "P001",
  "provider_id": "PR001",
  "claim_date": "2024-01-15",
  "procedure_code": "99213"
}
```

**Why Legitimate:**
- ✅ Normal amount ($1,500)
- ✅ Repeat patient (P001 - has history)
- ✅ Repeat provider (PR001 - trusted)
- ✅ Consistent procedure (99213 = office visit)
- ✅ Low fraud risk given history

**Expected Result:**
- Fraud Probability: ~18%
- Is Fraud: 0 (No)
- Prediction: Legitimate ✅

**Use Case:** Verify model considers patient-provider history

---

### **Claim C005: Borderline Case (Ambiguous Signals)**

**Scenario:** Mixed features - some normal, some suspicious

**Data:**
```json
{
  "claim_amount": 8000,
  "patient_id": "P005",
  "provider_id": "PR005",
  "claim_date": "2024-01-15",
  "procedure_code": "99215"
}
```

**Why Borderline:**
- ⚠️ Elevated amount ($8,000 significantly above average)
- ⚠️ New patient (P005 - limited history)
- ⚠️ New provider (PR005 - unknown)
- ✅ Higher complexity procedure (99215 = comprehensive visit)
- ⚠️ Mixed signals require careful analysis

**Expected Result:**
- Fraud Probability: ~52%
- Is Fraud: 1 (Yes - slightly above threshold)
- Prediction: Fraud (but borderline) ⚠️

**Use Case:** Verify model handles edge cases and close calls

---

## 🧪 Test Scenarios

### **Scenario 1: Legitimate Claims Only**
```
Claims to test: C001, C004
Expected results: Both pass as legitimate
Purpose: Verify no false positives
```

### **Scenario 2: Fraudulent Claims Only**
```
Claims to test: C002, C005
Expected results: Both flagged as fraud
Purpose: Verify fraud detection works
```

### **Scenario 3: Mixed Portfolio**
```
Claims to test: C001, C002, C003, C004, C005 (all)
Expected results: 
├─ Frauds: 2 (C002, C005)
├─ Legitimate: 3 (C001, C003, C004)
└─ Accuracy: Matches our training performance
Purpose: Realistic portfolio testing
```

### **Scenario 4: Moderate Risk Cases**
```
Claims to test: C003, C005
Expected results:
├─ Both flagged (one moderate, one high)
├─ But both near threshold
└─ Show model sensitivity
Purpose: Test decision boundary
```

---

## 📈 Testing the Mixed Portfolio (Most Important)

The most realistic test is the **mixed portfolio** (all 5 claims):

### **Step 1: Open Postman**
1. Import `Postman_Collection.json`
2. Set `base_url = http://localhost:8000`

### **Step 2: Start API**
```bash
python -m uvicorn backend.04_fraud_detection_api:app --reload
```

### **Step 3: Run Batch Prediction**
1. Click "Batch Predictions" → "Batch Predict"
2. Click "Send"
3. Review response:

```json
{
  "predictions": [
    {
      "claim_id": "C001",
      "fraud_probability": 0.15,
      "is_fraud": 0,
      "prediction": "Legitimate"
    },
    {
      "claim_id": "C002",
      "fraud_probability": 0.78,
      "is_fraud": 1,
      "prediction": "Fraud"
    },
    {
      "claim_id": "C003",
      "fraud_probability": 0.42,
      "is_fraud": 0,
      "prediction": "Legitimate"
    },
    {
      "claim_id": "C004",
      "fraud_probability": 0.18,
      "is_fraud": 0,
      "prediction": "Legitimate"
    },
    {
      "claim_id": "C005",
      "fraud_probability": 0.52,
      "is_fraud": 1,
      "prediction": "Fraud"
    }
  ],
  "total_processed": 5,
  "frauds_detected": 2,
  "legitimate_count": 3,
  "processing_time_ms": 8.45
}
```

### **Step 4: Verify Results**

| Metric | Actual | Expected | Status |
|--------|--------|----------|--------|
| Total Claims | 5 | 5 | ✅ |
| Frauds Detected | 2 | 2 | ✅ |
| Legitimate Passed | 3 | 3 | ✅ |
| Avg Fraud Prob | 0.41 | ~0.41 | ✅ |
| Processing Time | 8.45ms | <20ms | ✅ |

---

## 📊 Understanding Each Claim

### **Why These 5 Claims?**

1. **C001 + C004:** Both legitimate, different contexts
   - C001 = First time patient
   - C004 = Returning patient
   - Shows model considers patient history

2. **C002:** Clear fraud case
   - Multiple red flags
   - Should have high fraud probability (>0.7)
   - Tests sensitivity

3. **C003 + C005:** Borderline cases
   - Similar fraud probability (~0.4-0.5)
   - Near decision threshold (0.5)
   - Tests specificity

---

## 🎯 How to Use Sample Data

### **For Development:**
```
Run batch prediction frequently
Monitor for consistency
Track performance metrics
```

### **For Debugging:**
```
Run C002 (should always be fraud)
If C002 returns <0.7, model is broken
Easy test to verify system works
```

### **For Demonstration:**
```
Show C001 (normal) → C002 (fraud)
Shows clear contrast
Easy to explain to stakeholders
```

### **For Testing:**
```
Full scenario: all 5 claims
Verify expected fraud count
Confirm model performance
```

---

## 🔄 Creating Your Own Test Cases

### **Steps to Add New Test Case:**

1. **Identify a scenario:**
   ```
   "Very new patient with high amount" = Fraud risk
   "Long-term patient with normal amount" = Legitimate
   ```

2. **Estimate fraud probability:**
   ```
   Based on pattern, what should model predict?
   E.g., "Should be ~0.8 (high fraud)"
   ```

3. **Create claim JSON:**
   ```json
   {
     "claim_amount": 15000,
     "patient_id": "PNEW",
     "provider_id": "PRNEW",
     "claim_date": "2024-01-20"
   }
   ```

4. **Test in Postman:**
   - Use "Predict - Edge Case" request
   - Paste your JSON
   - Click Send
   - Compare result to expectation

5. **Document:**
   - Add to SAMPLE_CLAIMS.json
   - Note why you expect certain result
   - Share findings

---

## ✅ Quality Assurance Checklist

### **Before Deploying Model:**

- [ ] C001 returns fraud_prob < 0.3 (legitimate) ✅
- [ ] C002 returns fraud_prob > 0.7 (fraud) ✅
- [ ] C003 returns fraud_prob 0.3-0.5 (moderate) ✅
- [ ] C004 returns fraud_prob < 0.3 (legitimate) ✅
- [ ] C005 returns fraud_prob > 0.4 (borderline fraud) ✅
- [ ] Batch prediction counts: 2 frauds, 3 legitimate ✅
- [ ] Response time < 20ms ✅
- [ ] No errors in API response ✅

---

## 🚨 When Sample Tests Fail

### **If C002 (fraud) Returns Low Probability:**
```
❌ Problem: Model thinks fraud is legitimate
Action: 
  1. Check model file loaded correctly
  2. Verify features are 35 (not corrupted)
  3. Re-train model
  4. Check for data quality issues
```

### **If All Claims Return ~0.5:**
```
❌ Problem: Model is indecisive
Action:
  1. Check features are computed correctly
  2. Verify model weights/parameters
  3. Check if features are normalized properly
  4. May need retraining with better data
```

### **If Response Time > 100ms:**
```
⚠️ Problem: API is slow
Action:
  1. Check CPU usage
  2. Close other applications
  3. Restart API
  4. Use Docker for isolation
```

---

## 📚 Related Resources

- **API Guide:** See [SCRIPT_04_FRAUD_DETECTION_API.md](../scripts/SCRIPT_04_FRAUD_DETECTION_API.md)
- **Postman Guide:** See [POSTMAN_TESTING_GUIDE.md](POSTMAN_TESTING_GUIDE.md)
- **Model Details:** See [docs/model-training/STEP_4_MODEL_DEPLOYMENT.md](../model-training/STEP_4_MODEL_DEPLOYMENT.md)
- **Feature Engineering:** See [docs/model-training/STEP_1_FEATURE_ENGINEERING.md](../model-training/STEP_1_FEATURE_ENGINEERING.md)

---

**Last Updated:** January 29, 2026

