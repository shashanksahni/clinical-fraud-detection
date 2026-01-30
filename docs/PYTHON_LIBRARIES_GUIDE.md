# PYTHON LIBRARIES REQUIRED FOR FRAUD DETECTION SYSTEM

## Quick Answer

**Required Libraries:**
```
pandas >= 1.3.0
numpy >= 1.21.0
```

**Built-in Libraries (No Installation Needed):**
```
os
pathlib
datetime
logging
```

---

## DETAILED BREAKDOWN

### LIBRARIES TO INSTALL (External)

#### 1. **pandas** - Data Manipulation & Analysis
```
What it does: Read/write CSV files, merge tables, filter data
Installation: pip install pandas
Current version: 2.0+ (recommended for 2024)
```

**Why we need it:**
- Read CSV files: `pd.read_csv()`
- Merge tables: `pd.concat()`, `.merge()`
- Access columns: `df['column_name']`
- Data validation: `.isnull()`, `.value_counts()`

**Code examples from script:**
```python
import pandas as pd

# Read CSV
df = pd.read_csv('file.csv')

# Merge data
result = pd.concat([claims1, claims2])

# Check missing values
missing = df.isnull().sum()

# Count fraud cases
fraud_counts = df['is_fraud'].value_counts()
```

---

#### 2. **numpy** - Numerical Computing
```
What it does: Mathematical operations, array handling
Installation: pip install numpy
Current version: 1.20+ 
Note: Usually installed automatically with pandas
```

**Why we need it:**
- Mathematical calculations
- Working with arrays and matrices
- Numerical operations on large datasets

**Code examples:**
```python
import numpy as np

# Used internally by pandas for calculations
# You rarely use it directly in this script
```

---

### BUILT-IN LIBRARIES (No Installation)

These come with Python by default:

#### 3. **os** - Operating System Operations
```python
import os

What it does:
- Check if files exist
- Get current directory
- Navigate file system
```

---

#### 4. **pathlib** (from Path) - File Path Handling
```python
from pathlib import Path

What it does:
- Handle file paths cross-platform
- Works on Windows, Mac, Linux
- Safer than string concatenation

Example:
data_dir = Path('c:/users/data')
file = data_dir / 'claims.csv'  # Works on all OS
```

---

#### 5. **datetime** - Date & Time Handling
```python
from datetime import datetime

What it does:
- Work with dates
- Convert text to date objects
- Timestamp operations

Example:
now = datetime.now()  # Get current date/time
```

---

#### 6. **logging** - Progress Messages & Debugging
```python
import logging

What it does:
- Print status messages with timestamps
- Help debug issues
- Track script execution

Example:
logger.info("Loaded 100 claims")
# Output: 2024-01-27 10:30:45,123 - INFO - Loaded 100 claims
```

---

## INSTALLATION INSTRUCTIONS

### **Step 1: Install Python**

Make sure you have Python 3.8+ installed:

```powershell
# Check Python version
python --version
# Output: Python 3.11.0 (or similar)
```

If not installed, download from: https://www.python.org/downloads/

---

### **Step 2: Install Required Libraries**

#### **Option A: Install Individually**

```powershell
# Install pandas (includes numpy)
pip install pandas

# Or specifically:
pip install pandas numpy
```

#### **Option B: Use Requirements File**

Create `requirements.txt` in your project:
```
pandas>=1.3.0
numpy>=1.21.0
```

Then install all at once:
```powershell
pip install -r requirements.txt
```

---

### **Step 3: Verify Installation**

```powershell
# Check pandas
python -c "import pandas; print(pandas.__version__)"
# Output: 2.0.0 (or similar)

# Check numpy
python -c "import numpy; print(numpy.__version__)"
# Output: 1.24.0 (or similar)
```

---

## COMPLETE REQUIREMENTS.TXT FILE

I'll create this file for your project:

**File: requirements.txt**
```
# Data Processing Libraries
pandas>=1.3.0
numpy>=1.21.0

# Optional (for future features)
# scikit-learn>=1.0.0  # For ML models
# xgboost>=1.5.0       # For fraud detection
# fastapi>=0.95.0      # For API
# sqlalchemy>=2.0.0    # For database
```

---

## INSTALLATION TROUBLESHOOTING

### Problem 1: "python command not found"

**Solution:**
```powershell
# Use python3 instead
python3 --version

# Or use full path (Windows example)
C:\Python311\python.exe --version
```

---

### Problem 2: "No module named pandas"

**Solution:**
```powershell
# Check Python path
python -m pip --version

# Reinstall pandas
python -m pip install --upgrade pandas
```

---

### Problem 3: Permission Denied (macOS/Linux)

**Solution:**
```bash
# Use --user flag
pip install --user pandas numpy

# Or use virtual environment
python3 -m venv venv
source venv/bin/activate
pip install pandas numpy
```

---

### Problem 4: Different Python Versions

**Solution:**
```powershell
# Check which Python runs by default
where python
# Output: C:\Users\...\Python39\python.exe

# Use specific version
python3.11 -m pip install pandas
```

---

## LIBRARY VERSIONS & COMPATIBILITY

| Library | Min Version | Recommended | Why |
|---------|------------|-------------|-----|
| pandas | 1.3.0 | 2.0+ | Better performance, new features |
| numpy | 1.21.0 | 1.24+ | Compatibility with pandas 2.0 |
| Python | 3.8 | 3.10+ | Modern syntax support |

---

## COMPLETE SETUP SCRIPT

### Windows PowerShell:

```powershell
# Step 1: Check Python
python --version

# Step 2: Install libraries
python -m pip install pandas numpy

# Step 3: Verify
python -c "import pandas; import numpy; print('✓ All libraries installed')"

# Step 4: Run the consolidation script
python scripts/01_consolidate_data.py
```

### macOS/Linux:

```bash
# Step 1: Check Python
python3 --version

# Step 2: Install libraries
pip3 install pandas numpy

# Step 3: Verify
python3 -c "import pandas; import numpy; print('✓ All libraries installed')"

# Step 4: Run the consolidation script
python3 scripts/01_consolidate_data.py
```

---

## WHAT EACH LIBRARY IS USED FOR IN THE SCRIPT

### pandas - Used in Every Method:

```python
# In load_data():
clinical_claims = pd.read_csv(path)
self.claims_df = pd.concat([clinical_claims, suspicious_claims])

# In consolidate_data():
consolidated = self.claims_df.merge(
    self.providers_df,
    on='provider_id',
    how='left'
)

# In data_quality_check():
missing_values = self.consolidated_df.isnull().sum()
fraud_counts = self.consolidated_df['is_fraud'].value_counts()
```

### numpy - Used Internally by pandas

```python
# Pandas uses numpy internally for:
# - Array operations
# - Mathematical calculations
# - Numerical comparisons

# You don't directly use numpy in this script,
# but pandas depends on it
```

### os & pathlib - For File Operations

```python
from pathlib import Path

# Getting project root directory
project_root = Path(__file__).parent.parent

# Creating file paths
data_dir = project_root / 'data'
output_file = data_dir / 'consolidated_claims.csv'
```

### datetime - For Timestamps in Logging

```python
from datetime import datetime

# Used internally by logging to add timestamps
logger.info("Starting process...")
# Output: 2024-01-27 10:30:45,123 - INFO - Starting process...
```

### logging - For Progress Messages

```python
import logging

logger.info("✓ Loaded clinical_claims.csv: 100 rows")
logger.error("❌ File not found")
logger.warning("⚠️  Missing values detected")
```

---

## FUTURE DEPENDENCIES (When Building Full System)

When you build the complete fraud detection system, you'll need:

```
# Feature Engineering
scikit-learn>=1.0.0

# Machine Learning Models
xgboost>=1.5.0
lightgbm>=3.3.0

# API Server
fastapi>=0.95.0
uvicorn>=0.21.0

# Database
sqlalchemy>=2.0.0
psycopg2-binary>=2.9.0  # PostgreSQL

# Elasticsearch Integration
elasticsearch>=8.0.0

# Validation & Security
pydantic>=1.9.0

# Frontend (JavaScript, not Python)
# React, Axios, etc.
```

---

## VERIFICATION CHECKLIST

- [ ] Python 3.8+ installed
- [ ] pandas >= 1.3.0 installed
- [ ] numpy >= 1.21.0 installed
- [ ] Can import pandas: `python -c "import pandas"`
- [ ] Can import numpy: `python -c "import numpy"`
- [ ] All CSV files exist in `data/` folder
- [ ] Can run script: `python scripts/01_consolidate_data.py`
- [ ] `consolidated_claims.csv` created successfully

---

## QUICK REFERENCE SUMMARY

```
┌─────────────────────────────────────────┐
│ REQUIRED LIBRARIES                      │
├─────────────────────────────────────────┤
│ ✓ pandas (install with pip)            │
│ ✓ numpy (install with pip)             │
│ ✓ os (built-in)                        │
│ ✓ pathlib (built-in)                   │
│ ✓ datetime (built-in)                  │
│ ✓ logging (built-in)                   │
└─────────────────────────────────────────┘

INSTALL COMMAND:
pip install pandas numpy

VERIFY:
python -c "import pandas, numpy; print('OK')"
```

---

**Ready to install and run the script?** Let me know if you need help with the installation!
