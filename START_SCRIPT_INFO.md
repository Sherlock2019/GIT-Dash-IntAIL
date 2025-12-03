# start.sh Script Information

## ✅ Script Status: CORRECT AND IMPROVED

The `start.sh` script has been checked and improved with better error handling and user feedback.

## What the Script Does

### 1. Environment Setup
- Gets the script directory
- Changes to project root
- Sets PORT (default: 8600) and SERVER_IP (default: 0.0.0.0)

### 2. Process Cleanup
- Checks for existing processes on port 8600
- Kills any existing Streamlit processes
- Ensures clean startup

### 3. Virtual Environment
- Creates `.venv` if it doesn't exist
- Activates the virtual environment
- Upgrades pip
- Installs all dependencies from `requirements.txt`

### 4. File Checks
- Verifies required files exist:
  - ✅ `dashboard/app.py` (REQUIRED)
  - ✅ `version_inventory.py` (optional)
  - ✅ `openstack_repo_scanner.py` (optional)
  - ✅ `dashboard/repo_health_metrics.py` (optional)
  - ✅ `dashboard/bmw_repo_health_gauges.py` (optional)

### 5. Optional Intelligence Reports
- Runs drift detection (if available)
- Generates contributor heatmap (if available)
- Sends Slack notifications (if configured)
- Sends Teams notifications (if configured)

### 6. Dashboard Launch
- Starts Streamlit on specified port
- Shows access URLs
- Displays helpful tips

## Improvements Made

### ✅ Better Error Handling
**Before:**
```bash
python3 "$SCRIPT_DIR/drift/detect_drift.py" || true
```

**After:**
```bash
if [ -f "$SCRIPT_DIR/drift/detect_drift.py" ]; then
    python3 "$SCRIPT_DIR/drift/detect_drift.py" || echo "⚠️  Drift detection skipped (optional)"
else
    echo "ℹ️  Drift detection not available (optional)"
fi
```

### ✅ Required File Check
Added check for `dashboard/app.py`:
```bash
if [ ! -f dashboard/app.py ]; then
    echo "❌ ERROR: dashboard/app.py not found!"
    exit 1
fi
```

### ✅ Better User Feedback
- Shows which files are found/missing
- Indicates which features are optional
- Provides clear instructions
- Shows access URLs prominently

### ✅ Helpful Tips
Added usage instructions:
```
💡 TIP: To analyze any Git repository:
   1. Enter the repository URL in the text box
   2. Click '🔍 Scan This Repo'
   3. Wait for cloning to complete
   4. View comprehensive analytics!
```

## How to Use

### Basic Usage
```bash
./start.sh
```

### Custom Port
```bash
PORT=8080 ./start.sh
```

### Custom Server IP
```bash
SERVER_IP=192.168.1.100 PORT=8080 ./start.sh
```

### Make Executable (if needed)
```bash
chmod +x start.sh
```

## What You'll See

### Startup Output
```
🧬==========================================================
       Starting Genestack-dash-INTAIL Dashboard
       Universal Git Repository Analyzer
==========================================================🧬

📁 Working directory: /home/dzoan/GIT-Dash-IntAIL
🐍 Python version: Python 3.x.x
🌐 Server: 0.0.0.0:8600

🔍 Checking for existing processes on port 8600...
✅ Port 8600 is available

📦 Activating virtual environment...
📥 Installing dependencies...

🔍 Checking for required files...
  version_inventory.py: ✅
  openstack_repo_scanner.py: ✅
  dashboard/app.py: ✅
  dashboard/repo_health_metrics.py: ✅
  dashboard/bmw_repo_health_gauges.py: ✅

🧠 Generating latest intelligence reports...
ℹ️  Drift detection not available (optional)
ℹ️  Heatmap generation not available (optional)

📨 Sending notifications (Slack + Teams if configured)...
ℹ️  Slack notifications not configured (optional)
ℹ️  Teams notifications not configured (optional)

🚀==========================================================
   Launching Dashboard...
==========================================================🚀

📡 You can access the dashboard at:
   ▶ Local:    http://localhost:8600
   ▶ Network:  http://0.0.0.0:8600

💡 TIP: To analyze any Git repository:
   1. Enter the repository URL in the text box
   2. Click '🔍 Scan This Repo'
   3. Wait for cloning to complete
   4. View comprehensive analytics!

🛑 To stop the dashboard: Press Ctrl+C
==========================================================🚀
```

## Troubleshooting

### Issue: Permission Denied
```bash
chmod +x start.sh
```

### Issue: Port Already in Use
The script automatically kills processes on port 8600. If it still fails:
```bash
# Find process using port 8600
lsof -ti:8600

# Kill it manually
kill -9 $(lsof -ti:8600)

# Then run start.sh again
./start.sh
```

### Issue: Python Not Found
```bash
# Check Python installation
which python3
python3 --version

# Install Python if needed (Ubuntu/Debian)
sudo apt update
sudo apt install python3 python3-pip python3-venv
```

### Issue: Dependencies Fail to Install
```bash
# Manually install dependencies
python3 -m pip install --upgrade pip
pip install -r requirements.txt

# Then run start.sh again
./start.sh
```

### Issue: Virtual Environment Issues
```bash
# Remove existing venv
rm -rf .venv

# Run start.sh (will recreate venv)
./start.sh
```

## Environment Variables

### PORT
- **Default:** 8600
- **Usage:** `PORT=8080 ./start.sh`
- **Description:** Port number for the dashboard

### SERVER_IP
- **Default:** 0.0.0.0 (all interfaces)
- **Usage:** `SERVER_IP=127.0.0.1 ./start.sh`
- **Description:** IP address to bind to

## Script Features

### ✅ Automatic Cleanup
- Kills existing processes
- Ensures clean startup
- No manual intervention needed

### ✅ Dependency Management
- Creates virtual environment
- Installs all dependencies
- Upgrades pip automatically

### ✅ Optional Features
- Drift detection (optional)
- Heatmap generation (optional)
- Slack notifications (optional)
- Teams notifications (optional)

### ✅ Error Handling
- Checks for required files
- Provides clear error messages
- Exits gracefully on errors

### ✅ User Feedback
- Shows progress at each step
- Indicates optional vs required features
- Provides helpful tips

## Testing the Script

### Quick Test
```bash
# Run the script
./start.sh

# Wait for "Launching Dashboard..."
# Open browser to http://localhost:8600
# Verify dashboard loads
# Press Ctrl+C to stop
```

### Full Test
```bash
# 1. Run the script
./start.sh

# 2. Wait for dashboard to start
# 3. Open browser to http://localhost:8600
# 4. Enter a test repo URL: https://github.com/octocat/Hello-World
# 5. Click "🔍 Scan This Repo"
# 6. Verify data updates
# 7. Press Ctrl+C to stop
```

## What's Next

After running `./start.sh`:

1. **Open your browser** to http://localhost:8600
2. **Enter a Git repository URL** in the text box at the top
3. **Click "🔍 Scan This Repo"**
4. **Wait for cloning** (shows progress spinner)
5. **View comprehensive data** from the scanned repository
6. **Try the "🔄 Reset" button** to return to dashboard repo

## Summary

✅ **Script is CORRECT and IMPROVED**
✅ **Better error handling added**
✅ **User feedback enhanced**
✅ **Optional features clearly marked**
✅ **Helpful tips included**
✅ **Ready to use!**

---

**Run it now:**
```bash
./start.sh
```

Then open http://localhost:8600 and start analyzing repositories!
