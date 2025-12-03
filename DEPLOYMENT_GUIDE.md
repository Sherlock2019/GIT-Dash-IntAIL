# Deployment Guide - Portable Installation

This guide explains how to deploy the OpenStack Intelligence Dashboard on any server with dynamic paths.

## 🚀 Quick Deployment

The application is now fully portable and can be deployed anywhere. All paths are dynamic and automatically detected.

### Prerequisites

- Python 3.8 or higher
- Git
- Internet connection (for installing dependencies)

### Installation Steps

1. **Clone the repository to your desired location:**
   ```bash
   git clone <your-repo-url> /your/custom/path/GIT-Dash-IntAIL
   cd /your/custom/path/GIT-Dash-IntAIL
   ```

2. **Run the startup script:**
   ```bash
   ./start.sh
   ```
   
   The `start.sh` script will automatically:
   - Create a virtual environment (`.venv`)
   - Install all dependencies
   - Run intelligence gathering scripts
   - Start the dashboard on port 8600

### Alternative: Manual Setup

If you prefer manual control:

```bash
# 1. Navigate to installation directory
cd /your/custom/path/GIT-Dash-IntAIL

# 2. Create virtual environment
python3 -m venv .venv
source .venv/bin/activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Start the dashboard
streamlit run dashboard/app.py
```

## 🔧 Configuration

### Custom Port and Host

You can customize the port and host using environment variables:

```bash
# Custom port (default: 8600)
PORT=9000 ./start.sh

# Custom server IP (default: 0.0.0.0)
SERVER_IP=192.168.1.100 PORT=9000 ./start.sh
```

### Repository Path

All Python scripts now default to the current working directory. No hardcoded paths!

**When running scripts directly:**
```bash
# Run from your project directory
cd /your/custom/path/GIT-Dash-IntAIL

# Scripts will automatically use current directory
python3 version_inventory.py
python3 openstack_repo_scanner.py
python3 openstack_compatibility.py
python3 openstack_github_version_resolver.py
```

**Or specify a custom path:**
```bash
python3 version_inventory.py --repo-path /path/to/your/repo
python3 openstack_repo_scanner.py --repo-path /path/to/your/repo
```

## 📁 Directory Structure

The application expects this structure (relative to installation directory):

```
GIT-Dash-IntAIL/
├── dashboard/
│   ├── app.py                        # Main dashboard application
│   ├── bmw_repo_health_gauges.py     # Health metrics
│   ├── repo_health_metrics.py        # Repository health
│   └── theme_manager.py              # UI theming
├── drift/
│   └── detect_drift.py               # Drift detection
├── heatmap/
│   └── contributor_heatmap.py        # Contributor analysis
├── notify/
│   ├── slack_notify.py               # Slack notifications
│   └── teams_notify.py               # Teams notifications
├── reports/                          # Generated reports (auto-created)
├── .venv/                            # Virtual environment (auto-created)
├── version_inventory.py              # Version scanner
├── openstack_repo_scanner.py         # OpenStack scanner
├── openstack_compatibility.py        # Compatibility analyzer
├── openstack_github_version_resolver.py  # GitHub resolver
├── start.sh                          # Production startup script
├── start_dashboard.sh                # Quick dev startup script
├── check_dashboard_setup.py          # Setup verification
└── requirements.txt                  # Python dependencies
```

## 🔍 Verification

After installation, verify everything is working:

```bash
cd /your/custom/path/GIT-Dash-IntAIL
python3 check_dashboard_setup.py
```

This will check:
- ✅ All required files are present
- ✅ Python imports work correctly
- ✅ All dependencies are installed

## 🌐 Accessing the Dashboard

After starting with `./start.sh`, the dashboard will be available at:

- **Local access:** http://localhost:8600
- **Network access:** http://YOUR_SERVER_IP:8600

Replace `8600` with your custom port if you changed it.

## 🐳 Docker Deployment (Optional)

For containerized deployment, create a `Dockerfile`:

```dockerfile
FROM python:3.11-slim

WORKDIR /app

# Copy application files
COPY . /app/

# Install dependencies
RUN pip install --no-cache-dir -r requirements.txt

# Expose port
EXPOSE 8600

# Run dashboard
CMD ["streamlit", "run", "dashboard/app.py", "--server.port=8600", "--server.address=0.0.0.0"]
```

Build and run:
```bash
docker build -t openstack-dashboard .
docker run -p 8600:8600 openstack-dashboard
```

## 🔐 Security Considerations

1. **Firewall:** Open port 8600 (or your custom port) in your firewall
2. **Network binding:** By default, `start.sh` binds to `0.0.0.0` (all interfaces)
   - For local-only access: `SERVER_IP=127.0.0.1 ./start.sh`
3. **GitHub Token:** For GitHub API access (optional):
   ```bash
   export GITHUB_TOKEN=your_token_here
   ./start.sh
   ```

## 📊 Automated Reports

### Cron Job Setup

To run automated scans, add to crontab:

```bash
# Edit crontab
crontab -e

# Add this line (update path to your installation):
0 0 * * 0 cd /your/custom/path/GIT-Dash-IntAIL && /your/custom/path/GIT-Dash-IntAIL/.venv/bin/python3 version_inventory.py
```

## 🆘 Troubleshooting

### Issue: "Version inventory scanner not available"

**Solution:** Make sure you're running from the project root directory:
```bash
cd /your/custom/path/GIT-Dash-IntAIL
./start.sh
```

### Issue: Port already in use

**Solution:** Use a different port:
```bash
PORT=9000 ./start.sh
```

### Issue: Permission denied on start.sh

**Solution:** Make the script executable:
```bash
chmod +x start.sh start_dashboard.sh
```

### Issue: Module not found errors

**Solution:** Reinstall dependencies:
```bash
source .venv/bin/activate
pip install -r requirements.txt
```

## 📝 Migration from Old Installation

If you're migrating from an old installation with hardcoded paths:

1. **Stop the old instance**
2. **Copy your data:**
   ```bash
   # Copy reports and data
   cp -r /old/path/reports /new/path/GIT-Dash-IntAIL/
   ```
3. **Update any external scripts** that reference the old path
4. **Start the new instance:**
   ```bash
   cd /new/path/GIT-Dash-IntAIL
   ./start.sh
   ```

## ✅ Summary of Changes

All hardcoded paths have been removed:

- ✅ `version_inventory.py` - Now defaults to current directory
- ✅ `openstack_repo_scanner.py` - Now defaults to current directory
- ✅ `openstack_compatibility.py` - Now defaults to current directory
- ✅ `openstack_github_version_resolver.py` - Now defaults to current directory
- ✅ `check_dashboard_setup.py` - Uses dynamic paths
- ✅ `start.sh` - Changes to project root before running
- ✅ All documentation updated with generic paths

The application is now **100% portable** and can be deployed anywhere! 🎉
