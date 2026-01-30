# STEP 1: Dockerfile - Complete Explanation

**Created:** January 29, 2026  
**File:** `Dockerfile` (in project root)  
**Time:** 15 minutes

---

## 📝 What We Just Created

A **Dockerfile** that tells Docker how to:
1. Build a container image for your fraud detection API
2. Install all dependencies
3. Run your FastAPI server
4. Check if the container is healthy

---

## 🔍 Line-by-Line Breakdown

### **Line 1-2: Base Image**
```dockerfile
FROM python:3.12-slim
```

**What it does:**
- Starts with an official Python 3.12 image
- "slim" = smaller image (160MB vs 900MB)
- Includes Python + pip + basic system tools

**Why this one?**
- Latest Python version (matches your local setup)
- Slim = faster downloads and smaller deployment
- Official = maintained and secure

---

### **Line 4: Set Working Directory**
```dockerfile
WORKDIR /app
```

**What it does:**
- Creates `/app` directory inside container
- All future commands run from this directory
- Similar to `cd /app` on your computer

**Why this is important:**
```
Without WORKDIR:
├── /
│   ├── /bin
│   ├── /app
│   ├── /usr
│   └── /your-code (scattered)

With WORKDIR:
/app/
├── backend/
├── data/
├── scripts/
└── requirements.txt
```

---

### **Line 6-7: Copy Requirements**
```dockerfile
COPY requirements.txt .
```

**What it does:**
- Copies `requirements.txt` from your computer
- Pastes it into `/app` directory in container
- The `.` means "current directory" (`/app`)

**Why copy this FIRST?**
- Docker caches layers
- If you only change Python code, Docker skips reinstalling dependencies
- **Faster rebuilds!**

```
First build: pip install (5 minutes)
Change code: pip install SKIPPED (10 seconds)
```

---

### **Line 9-10: Install Dependencies**
```dockerfile
RUN pip install --no-cache-dir -r requirements.txt
```

**What it does:**
- Runs pip inside container
- Installs all packages from `requirements.txt`:
  - fastapi
  - uvicorn
  - pydantic
  - scikit-learn
  - pandas
  - numpy
  - joblib
  - xgboost
  - openpyxl

**What's `--no-cache-dir`?**
- Tells pip not to save downloaded packages in cache
- Reduces image size by ~100MB
- You don't need the cache inside container

---

### **Line 12-13: Copy Application Code**
```dockerfile
COPY . .
```

**What it does:**
- Copies everything from your computer (`first .`)
- Into container's `/app` directory (`second .`)

**What gets copied:**
```
backend/
├── 04_fraud_detection_api.py
├── requirements.txt
├── ...

data/
├── models/
│   └── random_forest_model.pkl
├── consolidated_claims.csv
└── ...

scripts/
├── 01_consolidate_data.py
├── 02_feature_engineering.py
├── 03_model_training.py
└── ...
```

**What doesn't get copied (we'll add `.dockerignore` next step):**
- `.git/` folder (not needed)
- `venv/` (already installed)
- `__pycache__/` (Python cache)
- `.pytest_cache/` (test cache)

---

### **Line 15-16: Expose Port**
```dockerfile
EXPOSE 8000
```

**What it does:**
- Documents that the container listens on port 8000
- **IMPORTANT:** Doesn't actually map the port!

**Think of it like:**
- EXPOSE = "This app uses port 8000"
- Actual port mapping happens at runtime (we'll do that in docker-compose.yml)

**Why document it?**
- Makes it clear what port the app uses
- Helps other developers understand the app

---

### **Line 18-19: Environment Variable**
```dockerfile
ENV PYTHONUNBUFFERED=1
```

**What it does:**
- Tells Python not to buffer output
- Logs appear in real-time in Docker

**Without this:**
```
Container is running...
(no logs for 30 seconds)
Then suddenly: 1000 lines of output
```

**With this:**
```
Container is running...
API started: 127.0.0.1:8000
Model loaded successfully
Waiting for requests...
```

---

### **Lines 21-23: Health Check**
```dockerfile
HEALTHCHECK --interval=30s --timeout=10s --start-period=5s --retries=3 \
    CMD python -c "import requests; requests.get('http://localhost:8000/health')" || exit 1
```

**What it does:**
- Every 30 seconds, Docker calls your `/health` endpoint
- If response is OK: container is HEALTHY ✅
- If response fails 3 times: container is UNHEALTHY ❌

**Options explained:**
- `--interval=30s` = Check every 30 seconds
- `--timeout=10s` = Wait 10 seconds for response
- `--start-period=5s` = Give container 5 seconds to start before checking
- `--retries=3` = Fail 3 times before marking unhealthy

**Why this is useful:**
- Kubernetes automatically restarts unhealthy containers
- Monitoring tools know the app is alive
- Prevents serving traffic to broken containers

---

### **Line 25-26: Default Command**
```dockerfile
CMD ["python", "-m", "uvicorn", "backend.04_fraud_detection_api:app", "--host", "0.0.0.0", "--port", "8000"]
```

**What it does:**
- When you `docker run`, this command executes
- Starts your FastAPI server with uvicorn

**Breaking it down:**
- `python -m uvicorn` = Run uvicorn as Python module
- `backend.04_fraud_detection_api:app` = Import `app` from your file
- `--host 0.0.0.0` = Listen on all network interfaces (important!)
- `--port 8000` = Listen on port 8000

**What happens when you run:**
```bash
docker run -p 8000:8000 fraud-detection:latest
```

Output:
```
INFO:     Uvicorn running on http://0.0.0.0:8000
INFO:     Application startup complete
```

---

## 📊 Dockerfile Structure Summary

```dockerfile
┌─────────────────────────────────────┐
│ FROM python:3.12-slim               │ ← Base image
├─────────────────────────────────────┤
│ WORKDIR /app                        │ ← Set directory
├─────────────────────────────────────┤
│ COPY requirements.txt .             │ ← Copy dependencies
│ RUN pip install ...                 │ ← Install them
├─────────────────────────────────────┤
│ COPY . .                            │ ← Copy code
├─────────────────────────────────────┤
│ EXPOSE 8000                         │ ← Document port
│ ENV PYTHONUNBUFFERED=1              │ ← Set environment
│ HEALTHCHECK ...                     │ ← Health check
├─────────────────────────────────────┤
│ CMD [startup command]               │ ← Default command
└─────────────────────────────────────┘
```

---

## 🎯 What This Dockerfile Does

**When you build it:**
```bash
docker build -t fraud-detection:latest .
```

Docker executes each line:
1. ✅ Downloads Python 3.12-slim image
2. ✅ Sets working directory
3. ✅ Copies requirements.txt
4. ✅ Runs `pip install`
5. ✅ Copies all your code
6. ✅ Exposes port documentation
7. ✅ Sets environment variable
8. ✅ Registers health check
9. ✅ Sets default command

**Result:** A Docker image called `fraud-detection:latest`

**When you run it:**
```bash
docker run -p 8000:8000 fraud-detection:latest
```

Docker:
1. ✅ Creates a container from the image
2. ✅ Maps port 8000
3. ✅ Runs the CMD command
4. ✅ Starts your FastAPI server
5. ✅ Checks health every 30 seconds

**Result:** Your API running inside Docker!

---

## 🔍 File Location

```
clinical-fraud-detection/
├── Dockerfile ........................ ← We created this
├── docker-compose.yml ............... ← Next step
├── .dockerignore .................... ← Next step
├── backend/
│   └── 04_fraud_detection_api.py
├── data/
│   ├── models/
│   │   └── random_forest_model.pkl
│   └── ...
├── scripts/
│   └── ...
└── requirements.txt
```

---

## ✅ Summary: What We Created

| Aspect | Details |
|--------|---------|
| **File** | `Dockerfile` (no extension) |
| **Location** | Project root directory |
| **Lines** | 26 lines (well-commented) |
| **Purpose** | Define Docker container image |
| **Base Image** | python:3.12-slim (160MB) |
| **Port** | 8000 (FastAPI) |
| **Health Check** | Every 30 seconds via `/health` endpoint |
| **Startup Command** | uvicorn server |

---

## 📚 Key Concepts Explained

### **Docker Image vs Container**
- **Image** = Template (like a blueprint)
- **Container** = Running instance (like a built house)
- Dockerfile = Instructions to build the image

### **Layers**
Docker creates layers at each step:
```
Layer 1: Python base (160MB)
Layer 2: Dependencies installed (200MB)
Layer 3: Code copied (5MB)
──────────────────────────
Total Image Size: ~365MB
```

### **COPY vs ADD**
- `COPY` = Copy files (recommended)
- `ADD` = Copy files + extra features (not needed)
- We use `COPY` (simpler, clearer)

### **CMD vs RUN**
- `RUN` = Execute during build (setup)
- `CMD` = Execute when container starts (runtime)

---

## 🚀 What's Next?

**Step 2:** Create `docker-compose.yml`
- Makes it easy to run locally
- Maps ports automatically
- Sets up environment variables
- Mounts folders for live editing

---

## ✨ Why This Dockerfile is Good

✅ **Efficient**
- Uses slim image (smaller)
- Caches dependencies (faster rebuilds)
- No cache in pip (smaller image)

✅ **Maintainable**
- Clear comments
- Logical order (dependencies before code)
- Standard practices

✅ **Production-Ready**
- Health checks
- Unbuffered output
- Proper port configuration

✅ **Development-Friendly**
- Easy to build locally
- Easy to test
- Easy to debug

---

## 📖 Additional Resources

**Docker Documentation:**
- https://docs.docker.com/engine/reference/builder/

**Best Practices:**
- https://docs.docker.com/develop/develop-images/dockerfile_best-practices/

---

## 🎉 Done with Step 1!

**Your Dockerfile is ready!**

**Next:** Move to Step 2 - Create `docker-compose.yml`

Ready to continue? 🚀
