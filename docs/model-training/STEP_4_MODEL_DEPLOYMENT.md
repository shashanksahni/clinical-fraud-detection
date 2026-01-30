# Step 4: Model Deployment Guide

## Overview

Model deployment is using our trained model in a real application (FastAPI server) to make fraud predictions on new claims.

---

## 🎯 What is Deployment?

**Before Deployment:**
```
Trained Model (in pickle file)
└─ Sitting on disk
└─ Can't predict anything
└─ Just waiting...
```

**After Deployment:**
```
FastAPI Server
├─ Loads trained model into memory
├─ Listens for requests
├─ Receives claims data
├─ Runs predictions
└─ Returns results
```

**Result:** API that clients can call to get fraud predictions

---

## 🏗️ Deployment Architecture

```
User/System
    ↓ (JSON request)
FastAPI Server (port 8000)
    ├─ /health → Health check
    ├─ /model/info → Model information
    ├─ /predict → Single prediction
    └─ /predict/batch → Batch predictions
    ↓ (Load trained model)
Trained Model (random_forest_model.pkl)
    ├─ 300 decision trees
    ├─ All learned patterns
    └─ Ready to score claims
    ↓ (Compute features)
Feature Engineering
    ├─ Create 35 features from claim data
    ├─ Normalize/scale
    └─ Format for model
    ↓
Model Prediction
    ├─ Input: 35 features
    ├─ Process: Run through 300 trees
    └─ Output: Fraud probability (0-1)
    ↓ (JSON response)
User/System
```

---

## 📋 The API Endpoints

### **1. Health Check (GET /health)**

**Purpose:** Verify API is running

**Request:**
```bash
curl http://localhost:8000/health
```

**Response:**
```json
{
    "status": "healthy",
    "model": "Random Forest",
    "model_path": "data/models/random_forest_model.pkl",
    "timestamp": "2024-01-29T10:30:45.123456"
}
```

---

### **2. Model Info (GET /model/info)**

**Purpose:** Get model details

**Request:**
```bash
curl http://localhost:8000/model/info
```

**Response:**
```json
{
    "model_name": "Random Forest Classifier",
    "n_estimators": 300,
    "max_depth": 15,
    "features": 35,
    "accuracy": 0.942,
    "precision": 0.897,
    "recall": 0.913,
    "f1_score": 0.905,
    "roc_auc": 0.967,
    "created_date": "2024-01-29"
}
```

---

### **3. Single Prediction (POST /predict)**

**Purpose:** Predict fraud for one claim

**Request:**
```bash
curl -X POST http://localhost:8000/predict \
  -H "Content-Type: application/json" \
  -d '{
    "claim_amount": 5000,
    "patient_id": "P123",
    "provider_id": "PR456",
    "claim_date": "2024-01-29",
    "procedure_code": "99213",
    "comorbidity_count": 2
  }'
```

**Response:**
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

**Interpretation:**
- `fraud_probability`: 23% chance this is fraud
- `is_fraud`: Prediction = 0 (legitimate, since 0.23 < 0.5)
- `confidence`: 77% confident it's legitimate
- `prediction`: Human-readable result

---

### **4. Batch Prediction (POST /predict/batch)**

**Purpose:** Predict fraud for multiple claims at once

**Request:**
```bash
curl -X POST http://localhost:8000/predict/batch \
  -H "Content-Type: application/json" \
  -d '{
    "claims": [
      {
        "claim_id": "C001",
        "claim_amount": 5000,
        "patient_id": "P123",
        "provider_id": "PR456",
        "claim_date": "2024-01-29"
      },
      {
        "claim_id": "C002",
        "claim_amount": 15000,
        "patient_id": "P124",
        "provider_id": "PR457",
        "claim_date": "2024-01-29"
      }
    ]
  }'
```

**Response:**
```json
{
    "predictions": [
      {
        "claim_id": "C001",
        "fraud_probability": 0.23,
        "is_fraud": 0,
        "prediction": "Legitimate"
      },
      {
        "claim_id": "C002",
        "fraud_probability": 0.78,
        "is_fraud": 1,
        "prediction": "Fraud"
      }
    ],
    "total_processed": 2,
    "frauds_detected": 1,
    "processing_time_ms": 4.23
}
```

---

## 🔄 How Prediction Works

### **Step 1: User Sends Claim**
```json
{
  "claim_amount": 8000,
  "patient_id": "P200",
  "provider_id": "PR300",
  "claim_date": "2024-01-29"
}
```

### **Step 2: Server Receives Request**
- FastAPI validates JSON format
- Ensures all required fields present
- Parses values

### **Step 3: Feature Engineering**
- Creates 35 features from the input:
  - `claim_amount_zscore`: (8000 - mean) / std
  - `days_since_last_claim`: Days since patient's last claim
  - `provider_fraud_rate`: Provider's fraud percentage
  - ... (32 more features)

### **Step 4: Run Through Model**
```
35 Features
    ↓
Random Forest
├─ Tree 1: Feature A → Branch left
├─ Tree 2: Feature C → Branch right
├─ Tree 3: Feature K → Branch left
├─ ... (297 more trees vote)
└─ Final Decision: 85% of trees say FRAUD
```

### **Step 5: Return Prediction**
```json
{
  "fraud_probability": 0.85,
  "is_fraud": 1,
  "confidence": 0.85,
  "prediction": "Fraud"
}
```

---

## 🚀 Starting the API

### **Method 1: Direct Python**

```bash
python -m uvicorn backend.04_fraud_detection_api:app --reload
```

**Output:**
```
INFO:     Uvicorn running on http://127.0.0.1:8000
INFO:     Application startup complete
```

**Access:**
- API: http://localhost:8000
- Docs: http://localhost:8000/docs (interactive)
- ReDoc: http://localhost:8000/redoc (documentation)

### **Method 2: Docker**

```bash
docker-compose up
```

**Output:**
```
fraud-detection-api  | INFO:     Uvicorn running on http://0.0.0.0:8000
fraud-detection-api  | INFO:     Application startup complete
```

---

## 📝 Detailed Code Walkthrough

### **Loading the Model**

```python
import pickle
import os

# Path to saved model
MODEL_PATH = 'data/models/random_forest_model.pkl'

# Load at startup
with open(MODEL_PATH, 'rb') as f:
    model = pickle.load(f)

print(f"✅ Model loaded: {MODEL_PATH}")
```

### **Creating Features**

```python
def create_features(claim_data):
    """Convert raw claim to 35 features"""
    
    features = {}
    
    # Temporal features
    claim_date = pd.to_datetime(claim_data['claim_date'])
    features['claim_month'] = claim_date.month
    features['day_of_week'] = claim_date.dayofweek
    
    # Amount features
    features['claim_amount'] = claim_data['claim_amount']
    features['claim_amount_zscore'] = (
        (claim_data['claim_amount'] - mean_amount) / std_amount
    )
    
    # Provider features (from lookup tables)
    provider_id = claim_data['provider_id']
    features['provider_fraud_rate'] = provider_stats[provider_id]['fraud_rate']
    features['provider_avg_claim'] = provider_stats[provider_id]['avg_amount']
    
    # ... (repeat for all 35 features)
    
    return features
```

### **Making Predictions**

```python
def predict(claim_data):
    """Predict fraud for a claim"""
    
    # Step 1: Create 35 features
    features = create_features(claim_data)
    
    # Step 2: Convert to format model expects
    feature_vector = np.array([features[f] for f in feature_names])
    
    # Step 3: Get prediction from model
    fraud_probability = model.predict_proba([feature_vector])[0][1]
    is_fraud = 1 if fraud_probability > 0.5 else 0
    
    # Step 4: Return result
    return {
        "fraud_probability": round(fraud_probability, 3),
        "is_fraud": is_fraud,
        "confidence": round(max(fraud_probability, 1 - fraud_probability), 3),
        "prediction": "Fraud" if is_fraud else "Legitimate"
    }
```

### **API Endpoint**

```python
from fastapi import FastAPI
from pydantic import BaseModel

app = FastAPI(title="Fraud Detection API")

class ClaimRequest(BaseModel):
    claim_amount: float
    patient_id: str
    provider_id: str
    claim_date: str
    # ... other fields

@app.post("/predict")
def predict_fraud(claim: ClaimRequest):
    """Predict if claim is fraudulent"""
    
    # Convert to dict
    claim_data = claim.dict()
    
    # Get prediction
    result = predict(claim_data)
    
    return result
```

---

## 🧪 Testing the API

### **Test 1: Health Check**

```bash
curl http://localhost:8000/health
```

Expected: `{"status": "healthy", ...}`

### **Test 2: Model Info**

```bash
curl http://localhost:8000/model/info
```

Expected: Model details with accuracy metrics

### **Test 3: Single Prediction (Legitimate)**

```bash
curl -X POST http://localhost:8000/predict \
  -H "Content-Type: application/json" \
  -d '{
    "claim_amount": 2000,
    "patient_id": "P001",
    "provider_id": "PR001",
    "claim_date": "2024-01-29"
  }'
```

Expected: Low fraud probability (0.1-0.3)

### **Test 4: Single Prediction (Suspicious)**

```bash
curl -X POST http://localhost:8000/predict \
  -H "Content-Type: application/json" \
  -d '{
    "claim_amount": 50000,
    "patient_id": "P001",
    "provider_id": "PR999",
    "claim_date": "2024-01-29"
  }'
```

Expected: High fraud probability (0.7-0.9)

### **Test 5: Using Postman**

1. Import `Postman_Collection.json` from docs/
2. Run "Fraud Detection - Health Check"
3. Run "Fraud Detection - Predict"
4. Run other requests to test

---

## 📊 API Response Examples

### **Legitimate Claim**

```json
{
  "fraud_probability": 0.15,
  "is_fraud": 0,
  "confidence": 0.85,
  "prediction": "Legitimate",
  "features_used": 35,
  "processing_time_ms": 2.15
}
```

### **Suspicious Claim**

```json
{
  "fraud_probability": 0.72,
  "is_fraud": 1,
  "confidence": 0.72,
  "prediction": "Fraud",
  "features_used": 35,
  "processing_time_ms": 2.31
}
```

---

## 🔒 Security Considerations

### **For Production:**

1. **Authentication:** Add API key requirement
   ```python
   @app.post("/predict")
   def predict(claim: ClaimRequest, api_key: str = Header(...)):
       if api_key != os.getenv("API_KEY"):
           raise HTTPException(status_code=401)
       return predict_fraud(claim)
   ```

2. **Rate Limiting:** Limit requests per client
3. **Logging:** Log all predictions for audit
4. **Monitoring:** Track API performance
5. **Error Handling:** Don't expose internal errors
6. **HTTPS:** Use HTTPS in production (not HTTP)

---

## 📈 Monitoring

### **What to Monitor:**

1. **Response Time:** Should be < 5ms per prediction
2. **Error Rate:** Should be < 1%
3. **Model Drift:** Monitor if predictions change over time
4. **Feature Quality:** Check if input features are valid

### **Simple Monitoring:**

```python
@app.post("/predict")
def predict(claim: ClaimRequest):
    start_time = time.time()
    
    try:
        result = predict_fraud(claim)
        elapsed = (time.time() - start_time) * 1000
        
        # Log
        logger.info(f"Prediction: {result}, Time: {elapsed}ms")
        
        return result
    except Exception as e:
        logger.error(f"Error: {e}")
        raise HTTPException(status_code=500)
```

---

## 🚨 Common Issues During Deployment

| Issue | Solution |
|-------|----------|
| "Model file not found" | Run `python scripts/03_model_training.py` first |
| "Port 8000 already in use" | Use different port: `--port 8001` |
| "Feature mismatch" | Ensure 35 features created correctly |
| "Prediction takes > 100ms" | Check system resources |
| "API returns 500 error" | Check logs for details |

---

## 🔗 Next Steps

1. **Start the API:**
   ```bash
   python -m uvicorn backend.04_fraud_detection_api:app --reload
   ```

2. **Test endpoints:**
   - Visit http://localhost:8000/docs
   - Use interactive Swagger UI

3. **Test with Postman:**
   - Import `Postman_Collection.json`
   - Run test requests

4. **For Production:**
   - See [docs/installation/](../installation/) for Docker deployment
   - Add authentication
   - Set up monitoring
   - Configure logging

---

## 📚 Additional Resources

- FastAPI docs: https://fastapi.tiangolo.com
- API code: See `backend/04_fraud_detection_api.py`
- Docker deployment: See [docs/installation/](../installation/)
- Testing guide: See `POSTMAN_TESTING_GUIDE.md` (in docs/)

---

**Last Updated:** January 29, 2026

