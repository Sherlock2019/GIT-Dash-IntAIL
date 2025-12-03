# Dashboard Setup Guide

## Problem Summary

You were seeing these error messages in the dashboard:

```
⚠️ Version inventory scanner not available. Ensure version_inventory.py is in the genestack-intelligence directory.
⚠️ Repository scanner not available. Ensure openstack_repo_scanner.py is in the genestack-intelligence directory.
```

## Root Cause

The error messages were **misleading**. The actual issues were:

1. **Missing Python dependency**: `seaborn` was not installed
2. **Incorrect working directory**: The dashboard must be run from the project root (`/home/dzoan/GIT-Dash-IntAIL`)
3. **Outdated error messages**: The messages referenced an old directory name (`genestack-intelligence`) that no longer exists

## Solution

### 1. Install Missing Dependencies

```bash
cd /home/dzoan/GIT-Dash-IntAIL
pip install seaborn
```

Or install all dependencies:

```bash
pip install -r requirements.txt
```

### 2. Run from Correct Directory

**Always start the dashboard from the project root directory:**

```bash
cd /home/dzoan/GIT-Dash-IntAIL
streamlit run dashboard/app.py
```

### 3. Use the Start Script (Recommended)

We've created a helper script that ensures everything is set up correctly:

```bash
cd /home/dzoan/GIT-Dash-IntAIL
./start_dashboard.sh
```

## Verification

Before starting the dashboard, run the diagnostic script to verify everything is working:

```bash
cd /home/dzoan/GIT-Dash-IntAIL
python3 check_dashboard_setup.py
```

This will check:
- ✅ All required files are present
- ✅ Python modules can be imported
- ✅ All dependencies are installed

## File Locations

The dashboard expects these files in the **project root** directory:

```
/home/dzoan/GIT-Dash-IntAIL/
├── version_inventory.py              ✅ (Component version scanner)
├── openstack_repo_scanner.py         ✅ (OpenStack repository scanner)
├── openstack_compatibility.py        ✅ (Compatibility analyzer)
├── openstack_github_version_resolver.py ✅ (GitHub version resolver)
├── dashboard/
│   └── app.py                        ✅ (Main dashboard)
└── requirements.txt                  ✅ (Python dependencies)
```

## Debugging

If you still see errors, enable debug mode:

```bash
cd /home/dzoan/GIT-Dash-IntAIL
DEBUG_IMPORTS=true streamlit run dashboard/app.py
```

This will print diagnostic information about:
- File paths being used
- Import success/failure
- Python path configuration

## Common Issues

### Issue: "Module not found" errors

**Solution**: Make sure you're in the project root directory:
```bash
cd /home/dzoan/GIT-Dash-IntAIL
```

### Issue: "seaborn not installed"

**Solution**: Install seaborn:
```bash
pip install seaborn
```

### Issue: Dashboard shows old cached state

**Solution**: Clear Streamlit cache:
```bash
streamlit cache clear
```

Or restart the dashboard with `Ctrl+C` and start again.

## What Was Fixed

1. ✅ **Installed missing dependency**: `seaborn` package
2. ✅ **Updated error messages**: Changed from "genestack-intelligence directory" to "project root directory"
3. ✅ **Added debug mode**: Set `DEBUG_IMPORTS=true` to see import diagnostics
4. ✅ **Created start script**: `start_dashboard.sh` ensures correct directory
5. ✅ **Created diagnostic script**: `check_dashboard_setup.py` verifies setup

## Quick Start

```bash
# 1. Navigate to project directory
cd /home/dzoan/GIT-Dash-IntAIL

# 2. Verify setup (optional but recommended)
python3 check_dashboard_setup.py

# 3. Start dashboard
./start_dashboard.sh
```

The dashboard should now load without any "scanner not available" warnings! 🎉
