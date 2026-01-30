# Postman API Testing

**Purpose:** All tools and guides for testing the Fraud Detection API using Postman

---

## 📚 Quick Navigation

| Document | Purpose |
|----------|---------|
| **POSTMAN_TESTING_GUIDE.md** | Step-by-step guide to use Postman |
| **Postman_Collection.json** | Pre-configured API requests |
| **SAMPLE_CLAIMS.json** | Test data with diverse claim scenarios |
| **SAMPLE_DATA_TESTING_GUIDE.md** | Testing with sample data |

---

## 🎯 What is Postman?

**Postman** is a tool for testing APIs without writing code:
- Send HTTP requests to your API
- See responses in real-time
- Save requests for reuse
- Test with different data
- Verify API behavior

---

## 🚀 Quick Start (5 Minutes)

### **Step 1: Download Postman**
- Visit: https://www.postman.com/downloads/
- Download free version
- Install

### **Step 2: Import Collection**
1. Open Postman
2. Click "Import"
3. Select `Postman_Collection.json` from this folder
4. Click "Import"

### **Step 3: Start API**
```bash
python -m uvicorn backend.04_fraud_detection_api:app --reload
```

Or using Docker:
```bash
docker-compose up
```

### **Step 4: Run Tests**
1. In Postman, click the collection "Fraud Detection API"
2. Click "Run"
3. Run all requests
4. View results

---

## 📋 Available Requests

### **1. Health Check**
```
GET /health
```
- **Purpose:** Verify API is running
- **Expected:** `{"status": "healthy", ...}`
- **Time:** < 10ms

### **2. Model Info**
```
GET /model/info
```
- **Purpose:** Get model details
- **Expected:** Model accuracy, precision, recall
- **Time:** < 10ms

### **3. Predict (Legitimate Claim)**
```
POST /predict
```
- **Purpose:** Predict fraud for normal claim
- **Data:** Low amount, normal provider
- **Expected:** `fraud_probability: 0.15`, `is_fraud: 0`
- **Time:** 2-5ms

### **4. Predict (Suspicious Claim)**
```
POST /predict
```
- **Purpose:** Predict fraud for suspicious claim
- **Data:** High amount, unusual provider
- **Expected:** `fraud_probability: 0.78`, `is_fraud: 1`
- **Time:** 2-5ms

### **5. Predict (Edge Case)**
```
POST /predict
```
- **Purpose:** Test edge cases
- **Data:** Extreme values, unusual combinations
- **Expected:** Reasonable prediction
- **Time:** 2-5ms

### **6. Batch Prediction**
```
POST /predict/batch
```
- **Purpose:** Predict multiple claims at once
- **Data:** Array of 5 diverse claims
- **Expected:** Multiple predictions
- **Time:** 5-10ms

### **7. Error Handling**
```
POST /predict
```
- **Purpose:** Test API error handling
- **Data:** Invalid/missing fields
- **Expected:** Clear error message
- **Time:** < 5ms

---

## 🔍 Postman_Collection.json Explained

**What it contains:**
```json
{
  "info": {
    "name": "Fraud Detection API",
    "description": "API endpoints for fraud detection"
  },
  "request": [
    {
      "name": "Health Check",
      "method": "GET",
      "url": "http://localhost:8000/health"
    },
    {
      "name": "Predict",
      "method": "POST",
      "url": "http://localhost:8000/predict",
      "body": {
        "claim_amount": 5000,
        "patient_id": "P123",
        ...
      }
    }
  ]
}
```

**How it works:**
1. Postman reads the file
2. Creates request tabs
3. Each tab has pre-configured data
4. Click "Send" to test

---

## 📊 Sample Test Data

### **SAMPLE_CLAIMS.json**

Contains 5 diverse test scenarios:

#### **1. Legitimate Claim**
```json
{
  "claim_id": "C001",
  "claim_amount": 2500,
  "patient_id": "P001",
  "provider_id": "PR001",
  "claim_date": "2024-01-15",
  "procedure_code": "99213",
  "status": "Expected: Legitimate"
}
```

#### **2. Suspicious High Amount**
```json
{
  "claim_id": "C002",
  "claim_amount": 50000,
  "patient_id": "P002",
  "provider_id": "PR050",
  "claim_date": "2024-01-15",
  "procedure_code": "99415",
  "status": "Expected: Fraud (unusually high)"
}
```

#### **3. Unusual Provider**
```json
{
  "claim_id": "C003",
  "claim_amount": 3500,
  "patient_id": "P003",
  "provider_id": "PR999",
  "claim_date": "2024-01-15",
  "procedure_code": "99214",
  "status": "Expected: Fraud (unknown provider)"
}
```

#### **4. Rapid Claims**
```json
{
  "claim_id": "C004",
  "claim_amount": 1500,
  "patient_id": "P001",
  "provider_id": "PR001",
  "claim_date": "2024-01-15",
  "procedure_code": "99213",
  "status": "Expected: Possibly Fraud (2nd claim same day)"
}
```

#### **5. Borderline Case**
```json
{
  "claim_id": "C005",
  "claim_amount": 8000,
  "patient_id": "P005",
  "provider_id": "PR005",
  "claim_date": "2024-01-15",
  "procedure_code": "99215",
  "status": "Expected: 50/50 (ambiguous features)"
}
```

---

## 🧪 Testing Workflow

### **Test 1: Verify API Runs**
1. Click "Health Check" request
2. Click "Send"
3. Check response status: `200 OK`
4. Check body: `{"status": "healthy"}`

### **Test 2: Get Model Info**
1. Click "Model Info" request
2. Click "Send"
3. Verify accuracy metrics appear
4. Verify model is "Random Forest"

### **Test 3: Single Prediction**
1. Click "Predict - Legitimate" request
2. Review the JSON body (claim data)
3. Click "Send"
4. Verify response has:
   - `fraud_probability`: between 0 and 1
   - `is_fraud`: 0 or 1
   - `confidence`: between 0 and 1

### **Test 4: Suspicious Prediction**
1. Click "Predict - Fraud" request
2. Review the suspicious claim data
3. Click "Send"
4. Verify `fraud_probability` is HIGH (0.7+)
5. Verify `is_fraud: 1`

### **Test 5: Batch Prediction**
1. Click "Batch Predict" request
2. Review multiple claims in body
3. Click "Send"
4. Verify all claims have predictions
5. Verify `frauds_detected` count

---

## 📈 Understanding Responses

### **Health Check Response**
```json
{
  "status": "healthy",
  "model": "Random Forest",
  "model_path": "data/models/random_forest_model.pkl",
  "timestamp": "2024-01-29T10:30:45.123456"
}
```

### **Prediction Response**
```json
{
  "fraud_probability": 0.23,
  "is_fraud": 0,
  "confidence": 0.77,
  "prediction": "Legitimate",
  "features_used": 35,
  "processing_time_ms": 2.45
}
```

**Understanding:**
- `fraud_probability: 0.23` = 23% chance of fraud
- `is_fraud: 0` = Not flagged as fraud (threshold 0.5)
- `confidence: 0.77` = 77% sure it's legitimate
- `prediction: "Legitimate"` = Readable result
- `processing_time_ms: 2.45` = Took 2.45 milliseconds

---

## 🔄 Testing Workflow in Postman

### **Method 1: Manual Testing**

```
1. Open request
2. Modify body data (optional)
3. Click "Send"
4. Read response
5. Check status code (should be 200)
```

### **Method 2: Automated Collection Run**

```
1. Click collection name (Fraud Detection API)
2. Click "Run" (play button)
3. Runs all requests in sequence
4. Shows results for each
5. Summary of passes/failures
```

### **Method 3: Save Response as Variable**

```
In "Tests" tab:
pm.globals.set("fraud_prob", pm.response.json().fraud_probability);

Use later:
{{fraud_prob}}
```

---

## 💾 Saving Custom Requests

### **Create New Request:**
1. Click "+" to add request
2. Enter name: "My Test"
3. Select method: POST
4. Enter URL: http://localhost:8000/predict
5. Click "Body" tab
6. Enter JSON:
   ```json
   {
     "claim_amount": 5000,
     "patient_id": "P999",
     "provider_id": "PR999",
     "claim_date": "2024-01-29"
   }
   ```
7. Click "Save"

---

## 🔗 Request URLs

All requests point to localhost (your computer):

```
GET  http://localhost:8000/health
GET  http://localhost:8000/model/info
POST http://localhost:8000/predict
POST http://localhost:8000/predict/batch
```

**For production** (after deployment):
```
GET  https://api.example.com/health
GET  https://api.example.com/model/info
POST https://api.example.com/predict
POST https://api.example.com/predict/batch
```

---

## ✅ Checklist: API Ready?

- [ ] Postman installed
- [ ] Collection imported
- [ ] API running locally (or in Docker)
- [ ] Health Check returns 200 OK
- [ ] Model Info shows Random Forest
- [ ] Single prediction works
- [ ] Batch prediction works
- [ ] All 7 requests successful

---

## 🚨 Common Issues

| Problem | Solution |
|---------|----------|
| "Connection refused" | Start API: `python -m uvicorn backend.04_fraud_detection_api:app` |
| "404 Not Found" | Check URL is correct, verify API is running |
| "Invalid JSON" | Check body is valid JSON (use formatter) |
| "500 Server Error" | Check API logs, verify model file exists |
| "Timeout" | Check API is responding, increase timeout in Postman |

**More help:** See [POSTMAN_TESTING_GUIDE.md](POSTMAN_TESTING_GUIDE.md)

---

## 🎯 Next Steps

1. **New to Postman?** Start with [POSTMAN_TESTING_GUIDE.md](POSTMAN_TESTING_GUIDE.md)
2. **Want to test API?** Use [Postman_Collection.json](Postman_Collection.json)
3. **Want sample data?** See [SAMPLE_CLAIMS.json](SAMPLE_CLAIMS.json)
4. **Detailed testing guide?** See [SAMPLE_DATA_TESTING_GUIDE.md](SAMPLE_DATA_TESTING_GUIDE.md)

---

## 📚 Related Documentation

- **API Details:** See [docs/scripts/SCRIPT_04_FRAUD_DETECTION_API.md](../scripts/SCRIPT_04_FRAUD_DETECTION_API.md)
- **Model Deployment:** See [docs/model-training/STEP_4_MODEL_DEPLOYMENT.md](../model-training/STEP_4_MODEL_DEPLOYMENT.md)
- **Feature Engineering:** See [docs/model-training/STEP_1_FEATURE_ENGINEERING.md](../model-training/STEP_1_FEATURE_ENGINEERING.md)
- **Docker Setup:** See [docs/installation/](../installation/)

---

## 🌐 External Resources

- **Postman Official:** https://www.postman.com/
- **Postman Docs:** https://learning.postman.com/
- **REST API Basics:** https://www.restapitutorial.com/

---

**Last Updated:** January 29, 2026

