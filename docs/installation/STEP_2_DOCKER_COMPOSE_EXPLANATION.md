# STEP 2: docker-compose.yml - Complete Explanation

**Created:** January 29, 2026  
**File:** `docker-compose.yml` (in project root)  
**Time:** 10 minutes

---

## 📝 What We Just Created

A **docker-compose.yml** file that makes running Docker easy locally!

**Before docker-compose:**
```bash
docker run -p 8000:8000 -v $(pwd):/app -e PYTHONUNBUFFERED=1 fraud-detection:latest
```

**After docker-compose:**
```bash
docker-compose up
```

Much simpler! 🎉

---

## 🔍 Line-by-Line Breakdown

### **Line 1: Version**
```yaml
version: '3.8'
```

**What it does:**
- Specifies Docker Compose format version
- Version 3.8 supports modern Docker features
- Compatible with Docker Engine 19.03+

**Why 3.8?**
- Latest stable version
- Supports health checks
- Supports resource limits
- Widely supported

---

### **Line 3: Services Section**
```yaml
services:
```

**What it does:**
- Defines all services (containers) to run
- We only have one service: `fraud-detection-api`
- Could have multiple (e.g., API + Database)

---

### **Line 5-6: Service Name & Build Configuration**
```yaml
fraud-detection-api:
  build:
    context: .
    dockerfile: Dockerfile
```

**What it does:**
- `fraud-detection-api` = Name of the service
- `build:` = Build Docker image from Dockerfile
- `context: .` = Use current directory
- `dockerfile: Dockerfile` = Use file named "Dockerfile"

**How it works:**
```
When you run: docker-compose up

Docker executes:
1. Reads Dockerfile from current directory
2. Builds image called "fraud-detection-api"
3. Uses that image to create container
```

---

### **Line 9-10: Container Name**
```yaml
container_name: fraud-detection-api
```

**What it does:**
- Gives the container a friendly name
- Makes it easy to reference later

**Why useful:**
```bash
# Without container_name:
docker ps  # Shows: clinical-fraud-detection_fraud-detection-api_1

# With container_name:
docker ps  # Shows: fraud-detection-api
```

---

### **Line 12-15: Port Mapping**
```yaml
ports:
  - "8000:8000"
```

**What it does:**
- Maps host port to container port
- Format: `host:container`
- `8000:8000` = Map port 8000 on your computer to port 8000 in container

**How it works:**
```
Your Computer          Container
─────────────────────────────────
http://localhost:8000  →  port 8000
                           (where FastAPI runs)
```

**Accessing the API:**
- From your computer: `http://localhost:8000/health`
- From another computer: `http://your-ip:8000/health`

---

### **Line 17-25: Volume Mounts**
```yaml
volumes:
  - .:/app
  - /app/__pycache__
  - /app/.pytest_cache
```

**What it does:**
- Mounts local directories inside container
- Changes appear in real-time (live editing!)

**Breaking it down:**

**Line 1: `- .:/app`**
```
Your Computer          Container
─────────────────────────────────
project-root/  ←→  /app/
(all files)         (inside container)
```

When you change a file on your computer:
- Container sees it immediately
- No need to rebuild Docker image
- Perfect for development!

**Lines 2-3: Cache Exclusions**
```yaml
- /app/__pycache__
- /app/.pytest_cache
```

Why exclude them?
- These are Python cache files
- Generated during runtime
- Don't need to sync with your computer
- Keeps things clean

---

### **Line 27-31: Environment Variables**
```yaml
environment:
  PYTHONUNBUFFERED: "1"
  ENV: "development"
```

**What it does:**
- Sets environment variables inside container
- Container can read these values

**PYTHONUNBUFFERED: "1"**
- Tells Python to output logs immediately
- Without it: logs are buffered (delayed)
- With it: see logs in real-time ✅

**ENV: "development"**
- Indicates this is development environment
- Your code can check: `os.getenv('ENV')`
- Useful for conditional logic

---

### **Line 33-35: Interactive Mode**
```yaml
stdin_open: true
tty: true
```

**What it does:**
- Allows you to interact with the container
- Same as `docker run -it`

**Why useful:**
```bash
# With stdin_open and tty:
docker-compose up
# You can press Ctrl+C to stop, send signals, etc.

# Without:
# Would run silently, harder to control
```

---

### **Line 37-38: Restart Policy**
```yaml
restart: unless-stopped
```

**What it does:**
- Automatically restarts container if it crashes
- `unless-stopped` = Restart unless you manually stopped it

**Options:**
- `no` = Don't restart
- `always` = Always restart
- `unless-stopped` = Restart unless manually stopped ✅
- `on-failure` = Restart only on failure

**Why useful:**
- If API crashes: automatically restarts
- Your service stays running
- Production-ready behavior

---

### **Line 40-47: Health Check**
```yaml
healthcheck:
  test: ["CMD", "curl", "-f", "http://localhost:8000/health"]
  interval: 30s
  timeout: 10s
  retries: 3
  start_period: 5s
```

**What it does:**
- Every 30 seconds, checks if container is healthy
- Makes HTTP request to `/health` endpoint
- Fails 3 times = Mark container as unhealthy

**Details:**
- `test` = Command to run (curl -f = fail if not 200)
- `interval` = Check every 30 seconds
- `timeout` = Wait 10 seconds for response
- `retries` = Allow 3 failures before unhealthy
- `start_period` = Give 5 seconds to start before checking

**Check container health:**
```bash
docker-compose ps
# Shows: "healthy" or "unhealthy"
```

---

### **Line 49-63: Resource Limits**
```yaml
deploy:
  resources:
    limits:
      cpus: '1.0'
      memory: 512M
    reservations:
      cpus: '0.5'
      memory: 256M
```

**What it does:**
- Sets CPU and memory limits for container
- Prevents container from consuming all resources

**Limits:**
- `cpus: '1.0'` = Max 1 CPU core
- `memory: 512M` = Max 512MB RAM

**Reservations:**
- `cpus: '0.5'` = Reserve 0.5 CPU
- `memory: 256M` = Reserve 256MB RAM

**Why useful:**
- Prevents runaway containers
- Protects your system
- Important for production

---

### **Line 65-70: Network**
```yaml
networks:
  default:
    name: fraud-detection-network
    driver: bridge
```

**What it does:**
- Creates a Docker network for services
- Services can communicate by name

**Bridge network:**
- Default driver
- Services can ping each other by container name
- Isolated from host machine

---

## 🎯 File Location

```
clinical-fraud-detection/
├── Dockerfile ........................ (Step 1 - already created)
├── docker-compose.yml ............... ✅ CREATED
├── backend/
├── data/
├── scripts/
└── requirements.txt
```

---

## 📊 What This File Does

```
docker-compose.yml
    ↓
When you run: docker-compose up
    ↓
┌──────────────────────────────────┐
│ 1. Read configuration           │
│ 2. Build Docker image (if needed)│
│ 3. Create container             │
│ 4. Map ports (8000:8000)        │
│ 5. Mount volumes (live editing) │
│ 6. Set environment variables    │
│ 7. Start container              │
│ 8. Check health every 30 seconds│
└──────────────────────────────────┘
    ↓
API runs at: http://localhost:8000
```

---

## ✅ Summary

| Aspect | Configuration |
|--------|---------------|
| **Version** | 3.8 (latest stable) |
| **Service** | fraud-detection-api |
| **Build From** | Dockerfile (current directory) |
| **Container Name** | fraud-detection-api |
| **Port** | 8000:8000 |
| **Live Editing** | Yes (volume mount) |
| **Restart** | Automatic (unless-stopped) |
| **Health Check** | Every 30 seconds via `/health` |
| **CPU Limit** | 1 core |
| **Memory Limit** | 512MB |
| **Network** | fraud-detection-network (bridge) |

---

## 🚀 How to Use

### **Start the container:**
```bash
docker-compose up
```

Output:
```
Creating fraud-detection-api ... done
Attaching to fraud-detection-api
fraud-detection-api  | INFO:     Uvicorn running on http://0.0.0.0:8000
fraud-detection-api  | INFO:     Application startup complete
```

### **Access the API:**
```bash
curl http://localhost:8000/health
```

### **Stop the container:**
```bash
Ctrl+C  (in terminal)
```

### **Restart after stopping:**
```bash
docker-compose up
```

### **See container status:**
```bash
docker-compose ps
```

### **View logs:**
```bash
docker-compose logs -f  # Follow logs in real-time
```

### **Stop and remove container:**
```bash
docker-compose down
```

---

## 💡 Key Benefits

✅ **One command to start:** `docker-compose up`  
✅ **Live code editing:** Changes appear immediately  
✅ **Automatic restarts:** If API crashes  
✅ **Health monitoring:** Checks every 30 seconds  
✅ **Resource limits:** Prevents system overload  
✅ **Easy to share:** Config is in git repo  
✅ **Production-ready:** Can use same file in cloud  

---

## 🎉 Done with Step 2!

**Your docker-compose.yml is ready!**

**Next:** Create `.dockerignore` file (Step 3)

---

**Total Time Invested So Far:**
- Step 1: 15 minutes (Dockerfile)
- Step 2: 10 minutes (docker-compose.yml)
- **Total: 25 minutes** ✅

**Remaining:**
- Step 3: .dockerignore (5 min)
- Step 4: Build Docker (20 min)
- Step 5: Test Docker (15 min)
