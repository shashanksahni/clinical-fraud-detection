# Script Troubleshooting Guide

## Problems & Solutions

---

## 🔴 ModuleNotFoundError

### Problem:
```
ModuleNotFoundError: No module named 'pandas'
ModuleNotFoundError: No module named 'scikit_learn'
ModuleNotFoundError: No module named 'xgboost'
```

### Solution:

**Step 1: Check Python version**
```bash
python --version
# Should be 3.8 or higher
```

**Step 2: Install requirements**
```bash
pip install -r requirements.txt
```

**Step 3: Verify installation**
```bash
python -c "import pandas; import sklearn; import xgboost; print('All modules OK')"
```

**If still failing:**
```bash
# Try using pip3 instead
pip3 install -r requirements.txt

# Or upgrade pip first
python -m pip install --upgrade pip
pip install -r requirements.txt
```

---

## 🔴 FileNotFoundError

### Problem:
```
FileNotFoundError: [Errno 2] No such file or directory: 'data/consolidated_claims.csv'
```

### Cause:
You're trying to run Step 2 or 3 before Step 1.

### Solution:
**Run scripts in order:**
```bash
# Step 1 (must be first)
python scripts/01_consolidate_data.py

# Step 2 (after Step 1)
python scripts/02_feature_engineering.py

# Step 3 (after Step 2)
python scripts/03_model_training.py
```

---

## 🔴 CSV File Not Found (data/patients.csv, etc.)

### Problem:
```
FileNotFoundError: data/patients.csv
FileNotFoundError: data/providers.csv
FileNotFoundError: data/clinical_claims.csv
```

### Cause:
Input data files are missing.

### Solution:

**Check if files exist:**
```bash
ls data/patients.csv
ls data/providers.csv
ls data/clinical_claims.csv
```

**If missing, they need to be created first:**
```bash
# Make sure data/ folder exists
mkdir -p data

# Then run the consolidation script
python scripts/01_consolidate_data.py
```

---

## 🔴 Port 8000 Already in Use

### Problem:
```
Address already in use
Port 8000 is already allocated
```

### Cause:
Another application is using port 8000.

### Solution:

**Option 1: Use a different port**
```bash
python -m uvicorn backend.04_fraud_detection_api:app --port 8001
```

**Option 2: Kill the process using port 8000**

**Windows:**
```bash
netstat -ano | findstr :8000
taskkill /PID <PID> /F
```

**Mac/Linux:**
```bash
lsof -i :8000
kill -9 <PID>
```

**Option 3: Restart your computer**

---

## 🔴 OutOfMemory Error

### Problem:
```
MemoryError
Killed (Out of memory)
```

### Cause:
Your system doesn't have enough RAM for the data.

### Solution:

**Option 1: Close other applications**
- Close browsers, IDEs, other heavy apps
- Check Task Manager (Windows) or Activity Monitor (Mac)

**Option 2: Use Docker with memory limits**
```bash
docker-compose up
# Docker uses controlled memory (512 MB)
```

**Option 3: Process data in chunks**
Modify scripts to process data in smaller batches (ask for help).

---

## 🔴 Permission Denied (Writing to data/ folder)

### Problem:
```
PermissionError: [Errno 13] Permission denied: 'data/consolidated_claims.csv'
```

### Cause:
You don't have write permissions to the data/ folder.

### Solution:

**Windows:**
```bash
# Right-click data/ folder → Properties → Security
# Give your user "Modify" permissions
```

**Mac/Linux:**
```bash
chmod 755 data/
chmod 644 data/*
```

---

## 🔴 "Unexpected Exception" in Model Training

### Problem:
```
ValueError: The number of features in X is different from the number of features in y
XGBoost Error: Expected 35 features but got 30
```

### Cause:
Feature mismatch between training and model.

### Solution:

**Step 1: Check features file**
```bash
python -c "import pandas as pd; print(pd.read_csv('data/features_for_ml.csv').shape)"
# Should show (2847, 35) - 2847 rows, 35 columns
```

**Step 2: Re-run feature engineering**
```bash
python scripts/02_feature_engineering.py
```

**Step 3: Re-run model training**
```bash
python scripts/03_model_training.py
```

---

## 🔴 API Returns 500 Error / Model Loading Error

### Problem:
```
500 Internal Server Error
RuntimeError: Model file not found
```

### Cause:
The trained model file is missing or corrupted.

### Solution:

**Step 1: Check if model exists**
```bash
ls data/models/random_forest_model.pkl
```

**Step 2: Retrain the model**
```bash
python scripts/03_model_training.py
```

**Step 3: Restart the API**
```bash
python -m uvicorn backend.04_fraud_detection_api:app --reload
```

---

## 🔴 JSON Decoding Error in API

### Problem:
```
JSONDecodeError: Expecting value
Invalid JSON format
```

### Cause:
Your request body is not valid JSON.

### Solution:

**Check your request format:**
```bash
# Wrong:
curl -X POST http://localhost:8000/predict -d "claim_amount=5000"

# Correct:
curl -X POST http://localhost:8000/predict \
  -H "Content-Type: application/json" \
  -d '{"claim_amount": 5000, ...}'
```

**See [SCRIPT_04_FRAUD_DETECTION_API.md](SCRIPT_04_FRAUD_DETECTION_API.md) for correct format**

---

## 🔴 Script Runs Slowly / Hangs

### Problem:
```
Script appears frozen or very slow
Takes > 10 minutes for any step
```

### Cause:
- System running low on resources
- Large dataset causing memory swaps
- CPU throttling

### Solution:

**Step 1: Check system resources**
```bash
# Windows Task Manager
# Mac: Activity Monitor
# Linux: top or htop
```

**Step 2: Close unnecessary applications**

**Step 3: Use Docker (more efficient)**
```bash
docker-compose up
```

**Step 4: Run in background and check progress**
```bash
python scripts/03_model_training.py > output.log 2>&1 &
tail -f output.log  # View progress
```

---

## 🔴 Pip Install Fails

### Problem:
```
ERROR: Could not find a version that satisfies the requirement...
ERROR: No matching distribution found
```

### Cause:
- Internet connection issue
- Outdated pip
- Python version incompatibility

### Solution:

**Step 1: Update pip**
```bash
python -m pip install --upgrade pip
```

**Step 2: Clear pip cache**
```bash
pip cache purge
```

**Step 3: Install requirements again**
```bash
pip install -r requirements.txt
```

**Step 4: Use specific Python version**
```bash
python3.10 -m pip install -r requirements.txt
```

---

## 🔴 Docker-Compose Fails to Start

### Problem:
```
ERROR: Service 'fraud-detection-api' failed to start
Docker daemon not running
Cannot connect to Docker daemon
```

### Cause:
- Docker not installed
- Docker daemon not running
- Docker permissions issue

### Solution:

**Step 1: Check if Docker is installed**
```bash
docker --version
docker-compose --version
```

**Step 2: Start Docker daemon**

**Windows:**
- Open Docker Desktop from Start Menu

**Mac:**
- Open Docker.app from Applications

**Linux:**
```bash
sudo systemctl start docker
```

**Step 3: Fix permissions (Linux/Mac)**
```bash
sudo usermod -aG docker $USER
# Log out and back in
```

**Step 4: Try again**
```bash
docker-compose up
```

---

## 🔴 Model Performance Issues

### Problem:
```
Model accuracy is very low (< 50%)
Predictions don't seem right
```

### Cause:
- Features not created properly
- Data quality issues
- Model not trained on full dataset

### Solution:

**Step 1: Check data quality**
```bash
python -c "
import pandas as pd
df = pd.read_csv('data/features_for_ml.csv')
print(f'Shape: {df.shape}')
print(f'Missing values: {df.isnull().sum().sum()}')
print(f'Duplicates: {df.duplicated().sum()}')
"
```

**Step 2: Re-run feature engineering**
```bash
python scripts/02_feature_engineering.py
```

**Step 3: Check feature statistics**
```bash
# See SCRIPT_02_FEATURE_ENGINEERING.md for expected values
```

**Step 4: Re-run model training**
```bash
python scripts/03_model_training.py
```

---

## 🟡 Warnings (Not Critical)

### "FutureWarning: ..."

These are non-critical warnings. You can ignore them.

### "Deprecated: ..."

Similar to above. The code still works, but may break in future library versions.

---

## 📞 Can't Find Your Problem?

1. **Check the detailed script guides:**
   - [SCRIPT_01_CONSOLIDATE_DATA.md](SCRIPT_01_CONSOLIDATE_DATA.md)
   - [SCRIPT_02_FEATURE_ENGINEERING.md](SCRIPT_02_FEATURE_ENGINEERING.md)
   - [SCRIPT_03_MODEL_TRAINING.md](SCRIPT_03_MODEL_TRAINING.md)
   - [SCRIPT_04_FRAUD_DETECTION_API.md](SCRIPT_04_FRAUD_DETECTION_API.md)

2. **Check error message carefully** - It usually tells you what's wrong

3. **Check if you've completed all steps in order:**
   - Step 1 → Step 2 → Step 3 → Step 4

4. **Run with verbose output:**
   ```bash
   python -v scripts/01_consolidate_data.py
   ```

5. **Check log files:**
   ```bash
   # If you redirected output to a file
   cat output.log
   ```

---

## ✅ Quick Diagnostic Script

Run this to check everything:

```bash
echo "=== Python ==="
python --version

echo "=== Required Modules ==="
python -c "import pandas, sklearn, xgboost, fastapi, uvicorn; print('✅ All modules OK')"

echo "=== Data Files ==="
ls -la data/patients.csv data/providers.csv data/clinical_claims.csv

echo "=== Consolidated Data ==="
if [ -f data/consolidated_claims.csv ]; then
  python -c "import pandas as pd; print(f'✅ Rows: {len(pd.read_csv(\"data/consolidated_claims.csv\"))}')"
else
  echo "❌ Need to run: python scripts/01_consolidate_data.py"
fi

echo "=== Features ==="
if [ -f data/features_for_ml.csv ]; then
  python -c "import pandas as pd; print(f'✅ Shape: {pd.read_csv(\"data/features_for_ml.csv\").shape}')"
else
  echo "❌ Need to run: python scripts/02_feature_engineering.py"
fi

echo "=== Model ==="
if [ -f data/models/random_forest_model.pkl ]; then
  echo "✅ Model exists"
else
  echo "❌ Need to run: python scripts/03_model_training.py"
fi
```

---

**Still stuck?** Check [README.md](README.md) for overview or ask for help!

