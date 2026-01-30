# Fraud Detection API Guide

## Overview

FastAPI-based REST API for serving real-time fraud detection predictions from the trained Random Forest model.

**API Server:** `backend/04_fraud_detection_api.py`  
**Framework:** FastAPI + Uvicorn  
**Model:** Random Forest (trained & serialized)  
**Port:** 8000 (default)

---

## Quick Start

### 1. Install Dependencies
```bash
pip install -r backend/requirements.txt
```

### 2. Run API Server
```bash
# Option 1: Direct Python
python backend/04_fraud_detection_api.py

# Option 2: Uvicorn with auto-reload
uvicorn backend.04_fraud_detection_api:app --reload --host 0.0.0.0 --port 8000

# Option 3: Production mode (no reload)
uvicorn backend.04_fraud_detection_api:app --host 0.0.0.0 --port 8000 --workers 4
```

### 3. Access API
- **Interactive Docs:** http://localhost:8000/api/docs (Swagger UI)
- **Alternative Docs:** http://localhost:8000/api/redoc (ReDoc)
- **API Root:** http://localhost:8000/

---

## API Endpoints

### 1. Health Check

**Endpoint:** `GET /health`

Check if API is running and model is loaded.

**Response:**
```json
{
  "status": "healthy",
  "model_loaded": true,
  "timestamp": "2026-01-29T15:30:45.123456",
  "api_version": "1.0.0"
}
```

---

### 2. Model Information

**Endpoint:** `GET /model/info`

Get details about the trained model.

**Response:**
```json
{
  "model_name": "Random Forest",
  "model_type": "Ensemble (Decision Trees)",
  "training_date": "2026-01-29 15:30:20",
  "accuracy": 0.9450,
  "precision": 0.8230,
  "recall": 0.7680,
  "f1_score": 0.7940,
  "auc_roc": 0.8520,
  "num_features": 30,
  "feature_names": ["days_to_claim", "is_backdated", ...],
  "top_10_features": {
    "is_backdated": 0.1850,
    "claim_fully_denied": 0.1420,
    ...
  }
}
```

---

### 3. Single Claim Prediction

**Endpoint:** `POST /predict`

Predict fraud probability for a single claim.

**Request Body:**
```json
{
  "days_to_claim": 5,
  "is_backdated": 0,
  "days_since_enrollment": 120,
  "same_day_claim": 0,
  "late_claim": 0,
  "claim_month": 1,
  "claim_amount": 1500.00,
  "approved_amount": 1500.00,
  "amount_deviation_from_provider_avg": 0.15,
  "amount_deviation_from_patient_avg": 0.10,
  "approval_ratio": 1.0,
  "claim_denied": 0,
  "claim_fully_denied": 0,
  "amount_outlier": 0,
  "extreme_amount": 0,
  "provider_status_risk": 0.1,
  "provider_complaint_ratio": 0.05,
  "provider_high_complaints": 0,
  "provider_license_inactive": 0,
  "provider_claim_frequency_risk": 0,
  "patient_elderly": 1,
  "patient_very_young": 0,
  "patient_new": 0,
  "patient_high_claim_frequency": 0,
  "patient_inactive": 0,
  "patient_baseline_risk": 0.1,
  "num_procedures": 1,
  "multiple_procedures": 0,
  "excessive_procedures": 0,
  "fraud_risk_score_normalized": 15.5
}
```

**Query Parameters:**
- `claim_id` (optional): Identifier for tracking

**Response:**
```json
{
  "claim_id": "CLM_12345",
  "fraud_probability": 0.0892,
  "fraud_prediction": 0,
  "risk_level": "LOW",
  "confidence": 0.8216,
  "timestamp": "2026-01-29T15:30:45.123456",
  "explanation": "Claim appears legitimate. Fraud probability: 8.9%"
}
```

**Risk Levels:**
- `LOW`: 0.0 - 0.30 (Probability < 30%)
- `MEDIUM`: 0.30 - 0.50 (Probability 30-50%)
- `HIGH`: 0.50 - 0.75 (Probability 50-75%)
- `CRITICAL`: 0.75 - 1.0 (Probability > 75%)

---

### 4. Batch Prediction

**Endpoint:** `POST /predict/batch`

Predict fraud for multiple claims at once.

**Request Body:**
```json
{
  "claims": [
    {
      "days_to_claim": 5,
      "is_backdated": 0,
      ...
    },
    {
      "days_to_claim": -3,
      "is_backdated": 1,
      ...
    }
  ],
  "threshold": 0.5
}
```

**Parameters:**
- `claims` (required): Array of claim objects
- `threshold` (optional): Only return predictions >= threshold (default: 0.5)

**Response:**
```json
{
  "total_claims": 100,
  "fraud_count": 8,
  "legitimate_count": 92,
  "avg_fraud_probability": 0.1245,
  "predictions": [
    {
      "claim_id": "claim_0",
      "fraud_probability": 0.8520,
      "fraud_prediction": 1,
      "risk_level": "CRITICAL",
      "confidence": 0.7040,
      "timestamp": "2026-01-29T15:30:45.123456",
      "explanation": "Fraud risk detected. Risk factors: claim submitted before service date, claim fully denied by insurer. Fraud probability: 85.2%"
    }
  ],
  "timestamp": "2026-01-29T15:30:45.123456"
}
```

---

## Usage Examples

### Python Client
```python
import requests
import json

BASE_URL = "http://localhost:8000"

# 1. Health Check
response = requests.get(f"{BASE_URL}/health")
print(response.json())

# 2. Get Model Info
response = requests.get(f"{BASE_URL}/model/info")
model_info = response.json()
print(f"Model Accuracy: {model_info['accuracy']}")

# 3. Single Prediction
claim = {
    "days_to_claim": 5,
    "is_backdated": 0,
    "days_since_enrollment": 120,
    # ... rest of fields
}

response = requests.post(
    f"{BASE_URL}/predict",
    json=claim,
    params={"claim_id": "CLM_12345"}
)

prediction = response.json()
print(f"Fraud Probability: {prediction['fraud_probability']:.1%}")
print(f"Risk Level: {prediction['risk_level']}")

# 4. Batch Prediction
claims = [
    {...},
    {...}
]

response = requests.post(
    f"{BASE_URL}/predict/batch",
    json={"claims": claims, "threshold": 0.5}
)

batch_results = response.json()
print(f"Total Frauds Detected: {batch_results['fraud_count']}")
```

### cURL Examples
```bash
# Health Check
curl http://localhost:8000/health

# Model Info
curl http://localhost:8000/model/info

# Single Prediction
curl -X POST http://localhost:8000/predict \
  -H "Content-Type: application/json" \
  -d @claim.json \
  -G --data-urlencode "claim_id=CLM_12345"

# Batch Prediction
curl -X POST http://localhost:8000/predict/batch \
  -H "Content-Type: application/json" \
  -d @batch_claims.json
```

---

## Error Handling

### Error Responses

**503 Service Unavailable** - Model not loaded
```json
{
  "detail": "Model not loaded"
}
```

**400 Bad Request** - Invalid input
```json
{
  "detail": "Invalid feature values"
}
```

**500 Internal Server Error**
```json
{
  "detail": "Error message"
}
```

---

## API Architecture

### Request Flow
```
Client Request
    ↓
FastAPI Route Handler
    ↓
Input Validation (Pydantic)
    ↓
Feature Preparation
    ↓
Random Forest Prediction
    ↓
Post-Processing (Risk Level, Explanation)
    ↓
JSON Response
```

### Model Loading
```
API Startup
    ↓
Load Random Forest Model from disk
    ↓
Load Feature Names
    ↓
Load Model Metadata (from Excel)
    ↓
Ready for Predictions
```

---

## Performance Considerations

### Single Prediction
- **Latency:** ~10-50ms per claim
- **Throughput:** 20-100 predictions/second (single process)

### Batch Prediction
- **Throughput:** 1000+ predictions/second
- **Optimal batch size:** 100-1000 claims

### Scaling
```
For Higher Throughput:

Option 1: Multiple Workers
uvicorn backend.04_fraud_detection_api:app --workers 4

Option 2: Load Balancer (Nginx)
Distribute requests across multiple API instances

Option 3: Container Orchestration (Docker + Kubernetes)
Automatically scale based on demand
```

---

## Feature Requirements

### All 30 Features Required
Each prediction request must include all features in correct format:

**Temporal Features (6):**
- days_to_claim
- is_backdated
- days_since_enrollment
- same_day_claim
- late_claim
- claim_month

**Amount Features (9):**
- claim_amount
- approved_amount
- amount_deviation_from_provider_avg
- amount_deviation_from_patient_avg
- approval_ratio
- claim_denied
- claim_fully_denied
- amount_outlier
- extreme_amount

**Provider Features (5):**
- provider_status_risk
- provider_complaint_ratio
- provider_high_complaints
- provider_license_inactive
- provider_claim_frequency_risk

**Patient Features (6):**
- patient_elderly
- patient_very_young
- patient_new
- patient_high_claim_frequency
- patient_inactive
- patient_baseline_risk

**Behavioral Features (3):**
- num_procedures
- multiple_procedures
- excessive_procedures

**Composite Score (1):**
- fraud_risk_score_normalized

---

## Integration with Frontend

### React Example
```javascript
// Predict fraud for a claim
const predictFraud = async (claimData) => {
  const response = await fetch('http://localhost:8000/predict', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(claimData)
  });
  
  const prediction = await response.json();
  return prediction;
};

// Display risk level with color coding
const getRiskColor = (riskLevel) => {
  switch(riskLevel) {
    case 'CRITICAL': return 'red';
    case 'HIGH': return 'orange';
    case 'MEDIUM': return 'yellow';
    case 'LOW': return 'green';
    default: return 'gray';
  }
};
```

---

## Monitoring & Logging

### API Logs
All predictions are logged with:
- Claim ID
- Fraud Probability
- Risk Level
- Timestamp
- Error details (if any)

### Example Log
```
2026-01-29 15:30:45 - INFO - ✓ Prediction: claim_id=CLM_12345, fraud_prob=0.085, risk=LOW
2026-01-29 15:30:46 - INFO - ✓ Batch prediction: total=100, fraud=8, avg_prob=0.124
```

### Health Check Monitoring
Periodically check `/health` endpoint to ensure API availability:
```bash
# Every 30 seconds
watch -n 30 'curl http://localhost:8000/health'
```

---

## Security Considerations

### CORS Settings
Currently configured to accept requests from all origins:
```python
allow_origins=["*"]
```

**For Production:** Restrict to specific domains
```python
allow_origins=["https://yourfrontend.com"]
```

### Authentication (Optional)
Add JWT token validation:
```python
from fastapi import Depends
from fastapi.security import HTTPBearer

security = HTTPBearer()

@app.post("/predict")
async def predict(claim: ClaimInput, credentials = Depends(security)):
    # Verify token
    pass
```

### Rate Limiting (Optional)
```python
from slowapi import Limiter
from slowapi.util import get_remote_address

limiter = Limiter(key_func=get_remote_address)

@app.post("/predict")
@limiter.limit("100/minute")
async def predict(claim: ClaimInput):
    pass
```

---

## Deployment

### Docker Container
```dockerfile
FROM python:3.12-slim

WORKDIR /app
COPY backend/requirements.txt .
RUN pip install -r requirements.txt

COPY . .

CMD ["uvicorn", "backend.04_fraud_detection_api:app", "--host", "0.0.0.0", "--port", "8000"]
```

### Deploy to Production
```bash
# Build Docker image
docker build -t fraud-detection-api:1.0 .

# Run container
docker run -p 8000:8000 fraud-detection-api:1.0

# Run with GPU support
docker run --gpus all -p 8000:8000 fraud-detection-api:1.0
```

---

## Troubleshooting

### Model Not Found
**Error:** `FileNotFoundError: Model not found`
**Solution:** Ensure model training completed successfully and `random_forest_model.pkl` exists in `data/models/`

### Feature Mismatch
**Error:** `Error preparing features`
**Solution:** Verify all 30 features are included in request in correct format

### Port Already in Use
**Error:** `Address already in use: ('0.0.0.0', 8000)`
**Solution:** 
```bash
# Use different port
uvicorn backend.04_fraud_detection_api:app --port 8001
```

---

## References

- **FastAPI Documentation:** https://fastapi.tiangolo.com/
- **Pydantic Documentation:** https://docs.pydantic.dev/
- **Uvicorn Documentation:** https://www.uvicorn.org/

**Last Updated:** 2026-01-29
