# Git Setup & Push to GitHub - Step by Step

**Goal:** Push your code to GitHub with all files ready for CI/CD

---

## 📋 Files Ready to Push

✅ `.gitignore` - Created
✅ `.github/workflows/build.yml` - Created
✅ `Dockerfile` - Ready
✅ `docker-compose.yml` - Ready
✅ `.dockerignore` - Ready
✅ `requirements.txt` - Fixed
✅ `backend/` - Ready
✅ `scripts/` - Ready
✅ `docs/` - Ready

---

## 🚀 Step 3: Initialize Git Locally

**Run these commands in PowerShell (in your project directory):**

```powershell
# Navigate to project directory
cd "c:\Users\shash\OneDrive\Documents\Projects\Month-6\clinical-fraud-detection"

# Initialize git repository
git init

# Configure git with your name and email
git config --global user.name "Your Name"
git config --global user.email "your-email@gmail.com"
```

**Expected output:**
```
Initialized empty Git repository in C:\Users\shash\...
```

---

## 🎯 Step 4: Add Files and Create First Commit

```powershell
# Add all files to git (except those in .gitignore)
git add .

# Verify files were added
git status

# Create first commit
git commit -m "Initial commit: Fraud detection system with Docker and CI/CD"
```

**Expected output:**
```
[main (root-commit) abc1234] Initial commit: Fraud detection system
 25 files changed, 500 insertions(+)
 create mode 100644 Dockerfile
 create mode 100644 docker-compose.yml
 ...
```

---

## 📤 Step 5: Connect to GitHub and Push

**Run this command (replace USERNAME with your GitHub username):**

```powershell
# Add GitHub repository as remote
git remote add origin https://github.com/USERNAME/clinical-fraud-detection.git

# Rename branch to main (if needed)
git branch -M main

# Push code to GitHub
git push -u origin main
```

**Expected output:**
```
Enumerating objects: 25, done.
Counting objects: 100% (25/25), done.
Delta compression using up to 8 threads
Compressing objects: 100% (20/20), done.
Writing objects: 100% (25/25), 2.50 MB, done.
...
[new branch]      main -> main
Branch 'main' set up to track remote branch 'main' from 'origin'.
```

---

## ✅ Verify Push Successful

**Check on GitHub:**
1. Go to https://github.com/YOUR-USERNAME/clinical-fraud-detection
2. You should see all your files
3. Check `.github/workflows/` - build.yml should be there

**Check Actions tab:**
1. Click "Actions" tab on GitHub
2. You should see "Build and Test Docker Image" workflow
3. It may have already run automatically

---

## 🔑 What These Commands Do

| Command | What It Does |
|---------|--------------|
| `git init` | Creates `.git` folder (hidden) to track changes |
| `git add .` | Stages all files (except in .gitignore) for commit |
| `git commit -m "..."` | Creates a snapshot of your code |
| `git remote add origin URL` | Connects local repo to GitHub |
| `git push -u origin main` | Uploads code to GitHub |

---

## 📊 Your Repository Structure on GitHub (After Push)

```
GitHub: clinical-fraud-detection
├── .github/
│   └── workflows/
│       └── build.yml         ✅ CI/CD workflow
├── backend/                  ✅ API code
├── scripts/                  ✅ Data scripts
├── docs/                     ✅ Documentation
├── Dockerfile                ✅ Container config
├── docker-compose.yml        ✅ Local dev
├── .dockerignore             ✅ Exclude files
├── requirements.txt          ✅ Dependencies
├── .gitignore                ✅ Ignore patterns
└── README.md (auto-created)
```

---

## 🚨 Common Issues & Solutions

### **Issue: "fatal: not a git repository"**
**Solution:** Run `git init` first in your project directory

### **Issue: "Authentication failed"**
**Solution:** Use token instead of password:
1. Go to GitHub → Settings → Developer settings → Personal access tokens
2. Generate new token
3. Use token as password when pushing

### **Issue: "Permission denied (publickey)"**
**Solution:** Use HTTPS URL instead of SSH:
```powershell
git remote add origin https://github.com/USERNAME/clinical-fraud-detection.git
```

### **Issue: "Branch 'main' doesn't exist"**
**Solution:** Create main branch:
```powershell
git branch -M main
```

---

## 🎬 GitHub Actions Automatic Run

**After you push, GitHub Actions will:**
1. ✅ Read `.github/workflows/build.yml`
2. ✅ Build Docker image
3. ✅ Run tests
4. ✅ Show results in Actions tab

**View results:**
- Click "Actions" tab on GitHub repository
- See all workflow runs
- Click on run to see details and logs

---

## 📝 Next Steps (After Push)

1. ✅ Code pushed to GitHub
2. ✅ GitHub Actions runs automatically
3. ✅ Monitor workflow in Actions tab
4. ✅ View build logs
5. ✅ Fix any errors in workflow

---

## 🎯 Your Commands (Copy & Paste Ready)

```powershell
# Step 1: Navigate to directory
cd "c:\Users\shash\OneDrive\Documents\Projects\Month-6\clinical-fraud-detection"

# Step 2: Initialize and configure
git init
git config --global user.name "Your Name"
git config --global user.email "your-email@gmail.com"

# Step 3: Add files and commit
git add .
git commit -m "Initial commit: Fraud detection system with Docker and CI/CD"

# Step 4: Push to GitHub (replace USERNAME)
git remote add origin https://github.com/USERNAME/clinical-fraud-detection.git
git branch -M main
git push -u origin main
```

---

**Ready to push?** Tell me your GitHub username and I'll guide you through it! 🚀

