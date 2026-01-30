# Postman Testing Guide

## Overview

This guide explains how to use Postman to test the Clinical Fraud Detection API with sample data.

---

## Step 1: Download & Install Postman

1. Download Postman from: https://www.postman.com/downloads/
2. Install the desktop application
3. Launch Postman

---

## Step 2: Import the Collection

### Method 1: Import JSON File
1. Open Postman
2. Click **"File"** → **"Import"** (or use Ctrl+O)
3. Click **"Upload Files"** button
4. Navigate to: `docs/postman/Postman_Collection.json`
5. Select the file and click **"Import"**

### Method 2: Import via Link
1. Click **"File"** → **"Import"**
2. Go to **"Link"** tab
3. Paste the collection link (if hosted)
4. Click **"Continue"**

---

## Step 3: Configure Environment Variables

### Set Base URL
1. Click the **"Variables"** icon (eye icon) in top right
2. The collection includes a default variable:
   - **base_url** = `http://localhost:8000`
3. If your API runs on a different port/host, update it:
   - `http://localhost:8001` (for different port)
   - `https://api.example.com` (for production)

---

## Step 4: Start the API Server

Before running tests, start the FastAPI server:

```bash
python -m uvicorn backend.04_fraud_detection_api:app --reload
```

Or using Docker:

```bash
docker-compose up
```

Expected output:
```
INFO:     Uvicorn running on http://0.0.0.0:8000
INFO:     Application startup complete
```

---

## Step 5: Run Tests

### Health Check (Start Here)
1. Expand **"Health & Info"** folder
2. Click **"Health Check"**
3. Click **"Send"** button
4. Expected response (200 OK):
```json
{
  "status": "healthy",
  "model": "Random Forest",
  "timestamp": "2024-01-29T10:30:45.123456"
}
```

### Get Model Info
1. Click **"Get Model Info"**
2. Click **"Send"**
3. Expected response includes:
   - Model accuracy: ~0.942
   - Precision: ~0.897
   - Recall: ~0.913
   - F1 Score: ~0.905
   - ROC-AUC: ~0.967

### Single Predictions

#### Legitimate Claim
1. Expand **"Single Predictions"** folder
2. Click **"Predict - Legitimate"**
3. Click **"Send"**
4. Expected response:
```json
{
  "fraud_probability": 0.15,
  "is_fraud": 0,
  "confidence": 0.85,
  "prediction": "Legitimate"
}
```

#### Suspicious Claim
1. Click **"Predict - Suspicious"**
2. Click **"Send"**
3. Expected response:
```json
{
  "fraud_probability": 0.78,
  "is_fraud": 1,
  "confidence": 0.78,
  "prediction": "Fraud"
}
```

#### Edge Case
1. Click **"Predict - Edge Case"**
2. Click **"Send"**
3. Expected response (reasonable prediction)

### Batch Predictions

#### Multiple Claims at Once
1. Expand **"Batch Predictions"** folder
2. Click **"Batch Predict"**
3. Click **"Send"**
4. Expected response:
```json
{
  "predictions": [
    {
      "claim_id": "C001",
      "fraud_probability": 0.15,
      "is_fraud": 0
    },
    {
      "claim_id": "C002",
      "fraud_probability": 0.78,
      "is_fraud": 1
    }
  ],
  "total_processed": 2,
  "frauds_detected": 1
}
```

---

## Step 6: Customize Requests

### Edit a Request
1. Click on any request
2. Modify the **Body** JSON as needed
3. Click **"Send"** to test your changes

### Example: Change Claim Amount
```json
{
  "claim_amount": 50000,  ← Change this
  "patient_id": "P001",
  "provider_id": "PR001",
  "claim_date": "2024-01-29"
}
```

### Save Custom Request
1. Click **"Save as"** button
2. Enter a name: "My Custom Test"
3. Ensure it's saved to the collection

---

## Step 7: View Response Details

Postman displays responses in multiple tabs:

### Response Body
- Shows the JSON response
- Click **"Pretty"** for formatted view
- Click **"Raw"** for unformatted

### Status Codes
| Code | Meaning | Action |
|------|---------|--------|
| 200 | Success | All good! |
| 400 | Bad request | Check JSON syntax |
| 422 | Validation error | Verify data types |
| 500 | Server error | Check API logs |

### Response Time
- Shown in bottom right (ms)
- Single prediction: 2-5ms
- Batch prediction: 5-10ms

---

## Step 8: Test Error Cases

### Missing Field
```json
{
  "claim_amount": 5000,
  // Missing patient_id, provider_id, claim_date
}
```
**Expected:** 422 Validation Error

### Invalid Data Type
```json
{
  "claim_amount": "5000",  // Should be number
  "patient_id": "P001",
  "provider_id": "PR001",
  "claim_date": "2024-01-29"
}
```
**Expected:** 422 Validation Error

### Invalid Date Format
```json
{
  "claim_amount": 5000,
  "patient_id": "P001",
  "provider_id": "PR001",
  "claim_date": "2024/01/29"  // Wrong format
}
```
**Expected:** 422 Validation Error

---

## Step 9: Run All Tests at Once

### Use Collection Runner
1. Click **"Run"** button (play icon)
2. Select your collection: "Fraud Detection API"
3. Click **"Run Collection"**
4. See results for all requests:
   - ✅ Health Check
   - ✅ Model Info
   - ✅ Predict - Legitimate
   - ✅ Predict - Suspicious
   - ✅ Batch Predict

---

## Troubleshooting

### Issue: "Connection Refused"
```
Error: connect ECONNREFUSED 127.0.0.1:8000
```
**Solution:** Ensure API is running
```bash
python -m uvicorn backend.04_fraud_detection_api:app --reload
```

### Issue: "404 Not Found"
```
Status: 404
```
**Solution:** Check URL is correct:
- Correct: `http://localhost:8000/health`
- Wrong: `http://localhost:8000/api/health`

### Issue: "422 Validation Error"
```
status: "error",
detail: "Validation failed"
```
**Solution:** Verify all required fields in request body

### Issue: "500 Internal Server Error"
```
Status: 500
```
**Solution:** Check API logs:
- Model file exists: `data/models/random_forest_model.pkl`
- All required packages installed: `pip install -r requirements.txt`
- Restart API server

### Issue: Very Slow Response (> 1 second)
**Solution:**
- Check if API is in debug mode (slower)
- Close other applications
- Restart the API server
- Use Docker for isolated performance

---

## Best Practices

### 1. Always Test Health First
```
1. Run "Health Check"
2. Verify response is 200
3. Then test predictions
```

### 2. Use Variables for Environment Switching
```
Development: http://localhost:8000
Staging: https://staging-api.example.com
Production: https://api.example.com

Change {{base_url}} variable once for all requests
```

### 3. Document Your Tests
```
In request description, add:
- What this tests
- Expected behavior
- Sample data source
```

### 4. Test Edge Cases
- Minimum claim amount: $0.01
- Maximum claim amount: $1,000,000
- Different providers (trusted vs. suspicious)
- Rapid claims from same patient
- Unusual procedures

### 5. Keep Tests Organized
- Health checks in "Health & Info" folder
- Single predictions in "Predictions" folder
- Batch tests in "Batch" folder
- Error tests in "Error Cases" folder

---

## Sample Test Workflow

### Quick Validation (5 minutes)
```
1. Run Health Check
2. Run Get Model Info
3. Run Predict - Suspicious (fraud case)
4. Run Batch Predict
```

### Full Validation (15 minutes)
```
1. Run all Health & Info tests
2. Run each Single Prediction individually
3. Run Batch Predictions
4. Test error cases
```

### Advanced Testing (30+ minutes)
```
1. Use Collection Runner (all requests)
2. Test error handling
3. Test edge cases
4. Performance testing
5. Generate report
```

---

## Next Steps

After successful testing:

1. **API Works!** ✅
   - Predictions are accurate
   - Error handling works
   - Performance is acceptable

2. **Ready for Deployment**
   - Docker containerization (see docs/installation/)
   - CI/CD pipeline (see docs/installation/)
   - Cloud deployment

3. **Ready for Frontend**
   - Build React UI
   - Connect to this API
   - Add user interface

---

## Related Documentation

- **API Details:** See [docs/scripts/SCRIPT_04_FRAUD_DETECTION_API.md](../scripts/SCRIPT_04_FRAUD_DETECTION_API.md)
- **Sample Data:** See [SAMPLE_CLAIMS.json](SAMPLE_CLAIMS.json)
- **Model Info:** See [docs/model-training/STEP_4_MODEL_DEPLOYMENT.md](../model-training/STEP_4_MODEL_DEPLOYMENT.md)
- **Installation:** See [docs/installation/README.md](../installation/README.md)

---

## External Resources

- **Postman Official:** https://www.postman.com/
- **Postman Learning:** https://learning.postman.com/
- **REST API Basics:** https://www.restapitutorial.com/
- **HTTP Status Codes:** https://httpstatuses.com/

---

**Last Updated:** January 29, 2026

