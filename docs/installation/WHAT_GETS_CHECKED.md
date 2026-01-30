# CI/CD Pipeline - What Gets Checked?

## 🔍 Error Detection Across the Pipeline

### **Stage 1: Code Push to GitHub**
When you push code, GitHub Actions automatically runs checks:

#### ✅ **Syntax Errors** - YES
```python
# This will be caught:
def my_function(  # Missing closing parenthesis
    x: int
):
```
**When caught:** During Python import/test execution  
**Error message:** `SyntaxError: unexpected EOF while parsing`

#### ✅ **Import Errors** - YES
```python
from nonexistent_module import something  # Module doesn't exist
```
**When caught:** When test tries to import your code  
**Error message:** `ModuleNotFoundError: No module named 'nonexistent_module'`

#### ✅ **Type Errors** - YES
```python
x = 5
result = x + "string"  # Can't add int and string
```
**When caught:** During test execution  
**Error message:** `TypeError: unsupported operand type(s) for +: 'int' and 'str'`

#### ✅ **API Response Errors** - YES
```python
# Test catches if API returns wrong status code or response format
response = client.get("/health")
assert response.status_code == 200  # Catches if it returns 500
```

#### ✅ **Model Loading Errors** - YES
```python
# Test will catch if model file is missing or corrupted
from backend.04_fraud_detection_api import app
# If model can't load, test fails immediately
```

---

### **Stage 2: Testing (Pytest)**

The test suite checks:

#### ✅ **All API Endpoints**
```python
def test_health():
    response = client.get("/health")
    assert response.status_code == 200  # ← Catches errors

def test_model_info():
    response = client.get("/model/info")
    assert "accuracy" in response.json()  # ← Catches if field missing

def test_prediction():
    payload = {...30 fields...}
    response = client.post("/predict", json=payload)
    assert response.status_code == 200  # ← Catches if endpoint broken
```

#### ✅ **Data Validation**
```python
# Catches if data types are wrong
def test_invalid_input():
    invalid_payload = {
        "days_to_claim": "not a number",  # Should be int
        ...
    }
    response = client.post("/predict", json=invalid_payload)
    assert response.status_code == 422  # Validation error expected
```

#### ✅ **Model Predictions**
```python
# Catches if model returns invalid values
def test_prediction_output():
    response = client.post("/predict", json=valid_claim)
    data = response.json()
    
    # Check fraud_probability is between 0-1
    assert 0 <= data["fraud_probability"] <= 1
    
    # Check risk_level is valid
    assert data["risk_level"] in ["LOW", "MEDIUM", "HIGH", "CRITICAL"]
    
    # Check timestamp exists
    assert "timestamp" in data
```

#### ✅ **Batch Predictions**
```python
# Catches if batch processing breaks
def test_batch_prediction():
    batch_payload = {
        "claims": [5 claims...],
        "threshold": 0.5
    }
    response = client.post("/predict/batch", json=batch_payload)
    assert response.status_code == 200
    assert response.json()["fraud_count"] >= 0
```

---

### **Stage 3: Docker Build**

When building Docker image, it catches:

#### ✅ **Missing Dependencies**
```dockerfile
RUN pip install -r requirements.txt
# ← If a package doesn't exist or is misspelled, build FAILS
```

#### ✅ **Python Installation Issues**
```dockerfile
FROM python:3.12-slim
# ← If Python can't find your modules, build FAILS
```

#### ✅ **Port/Network Issues**
```dockerfile
EXPOSE 8000
# ← When running, if port is blocked, container fails to start
```

#### ✅ **File Not Found**
```dockerfile
COPY backend/04_fraud_detection_api.py /app/
# ← If file doesn't exist, build FAILS
```

---

## 📊 Error Detection Matrix

| Error Type | Syntax Check | pytest | Docker Build | Docker Run |
|------------|:------------:|:------:|:------------:|:----------:|
| **Syntax Error** | ✅ | ✅ | ✅ | ✅ |
| **Import Error** | ✅ | ✅ | ✅ | ✅ |
| **Type Error** | ❌ | ✅ | ❌ | ✅ |
| **Logic Error** | ❌ | ✅* | ❌ | ✅* |
| **API Response Error** | ❌ | ✅ | ❌ | ✅ |
| **Model Loading Error** | ❌ | ✅ | ❌ | ✅ |
| **Missing Dependency** | ❌ | ✅ | ✅ | ✅ |
| **Missing File** | ❌ | ✅ | ✅ | ✅ |
| **Runtime Error** | ❌ | ✅ | ❌ | ✅ |

*If you write tests for it

---

## 🛑 What Stops the Pipeline?

If ANY of these fail, the entire pipeline stops and doesn't deploy:

### **❌ Test Fails**
```
GitHub Actions Output:
FAILED tests/test_api.py::test_health - AssertionError: expected 200, got 500
Pipeline Status: ❌ FAILED
Docker Build: SKIPPED (tests failed first)
Deployment: BLOCKED
```

### **❌ Docker Build Fails**
```
Docker Output:
ERROR: failed to solve: rpc error: code = Unknown desc = failed to load cache key...
Pipeline Status: ❌ FAILED
Deployment: BLOCKED
```

### **❌ Syntax Error**
```
Python Output:
File "backend/04_fraud_detection_api.py", line 42
    def get_model_info(  
                       ^
SyntaxError: unexpected EOF while parsing
Pipeline Status: ❌ FAILED
```

---

## ✅ What Passes the Pipeline?

Only if ALL checks pass:

```
✅ Code pushed to GitHub
✅ Python syntax is valid
✅ All imports work
✅ All pytest tests pass (API, model, data validation)
✅ Docker builds successfully
✅ Image can run without errors
✅ THEN: Ready to deploy to cloud
```

---

## 📝 Example: Real Error Scenario

Let's say you push this code:

```python
# backend/04_fraud_detection_api.py
def get_prediction(claim: ClaimInput):
    features = prepare_features(claim
    # ^ Missing closing parenthesis
```

**What happens:**

| Stage | What Happens | Status |
|-------|--------------|--------|
| **Step 1: Checkout Code** | GitHub downloads your code | ✅ Passed |
| **Step 2: Install Dependencies** | pip install -r requirements.txt | ✅ Passed |
| **Step 3: Run Tests** | pytest tries to import module | ❌ **FAILED** |
| | **Error:** `SyntaxError: unexpected EOF while parsing` | |
| | GitHub displays red ❌ on your commit | |
| **Step 4: Docker Build** | SKIPPED (tests failed) | ⏭️ Skipped |
| **Deployment** | BLOCKED - doesn't deploy | ❌ Blocked |
| **Notification** | Email shows test failed | 📧 |

---

## 🎯 The Safety Net

The pipeline works like this:

```
Your Code
   ↓
✅ Syntax Check (Python import)
   ↓
✅ Test Execution (pytest)
   ↓
✅ Docker Build
   ↓
✅ All Passed? → Ready to Deploy
❌ Any Failed? → Stop, fix, try again
```

**This means:** Bad code never reaches production!

---

## 🧪 Example Tests We'll Create

### **Test 1: Syntax & Import**
```python
def test_app_imports():
    """Verify the app can be imported without errors"""
    from backend.04_fraud_detection_api import app
    assert app is not None
    # If syntax error exists, this test fails here
```

### **Test 2: Health Endpoint**
```python
def test_health_endpoint():
    """Verify API is healthy"""
    response = client.get("/health")
    assert response.status_code == 200
    # If endpoint is broken, this catches it
```

### **Test 3: Model Loading**
```python
def test_model_loads():
    """Verify model file exists and loads"""
    response = client.get("/model/info")
    assert response.status_code == 200
    assert "accuracy" in response.json()
    # If model file missing or corrupted, this catches it
```

### **Test 4: Prediction Validation**
```python
def test_prediction_validity():
    """Verify predictions are within valid ranges"""
    response = client.post("/predict", json=valid_claim)
    data = response.json()
    
    assert 0 <= data["fraud_probability"] <= 1
    assert data["risk_level"] in ["LOW", "MEDIUM", "HIGH", "CRITICAL"]
    # If predictions are invalid, this catches it
```

### **Test 5: Error Handling**
```python
def test_invalid_data_handling():
    """Verify API rejects invalid data properly"""
    invalid_claim = {
        "days_to_claim": "not_a_number",  # Wrong type
        # ... missing other fields ...
    }
    response = client.post("/predict", json=invalid_claim)
    assert response.status_code == 422  # Validation error
    # If error handling is broken, this catches it
```

---

## 📊 Summary: What Gets Checked?

### **✅ YES, These Get Checked Automatically:**
- Syntax errors
- Import errors
- Type errors (during runtime)
- API endpoint responses
- Model loading
- Data validation
- Prediction validity
- Error handling
- Missing files
- Missing dependencies

### **❌ NO, These Don't Get Checked Automatically:**
- Code documentation quality
- Code style/formatting (unless you add linters)
- Performance optimization
- Security vulnerabilities (unless you add SAST tools)
- Business logic correctness (only if you write tests for it)

### **💡 Pro Tip:**
You can add extra checks:
- **Linting:** `flake8`, `pylint` (code style)
- **Type Checking:** `mypy` (type safety)
- **Security:** `bandit` (vulnerability scanning)
- **Code Coverage:** `pytest-cov` (test coverage)

---

## 🎯 Bottom Line

**When you push code to GitHub:**

1. **Automatically runs:** Syntax check, imports, tests, Docker build
2. **Catches:** 90% of common errors before they reach production
3. **Safety:** Bad code never deploys to cloud
4. **Feedback:** You know immediately if something broke
5. **Time saved:** Catch errors before customers see them

---

**Ready to create the test suite in Step 9?**

Or do you want to understand the pipeline better first?
