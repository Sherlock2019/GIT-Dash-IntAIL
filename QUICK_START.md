# Quick Start Guide

## TL;DR - Start the Dashboard

```bash
cd /home/dzoan/GIT-Dash-IntAIL
./start_dashboard.sh
```

## The Problem You Had

You saw these warnings:
- ⚠️ Version inventory scanner not available
- ⚠️ Repository scanner not available

## What Was Wrong

1. Missing Python package: `seaborn` (now installed ✅)
2. Misleading error messages (now fixed ✅)

## What Was Fixed

- ✅ Installed `seaborn` package
- ✅ Updated error messages in the dashboard
- ✅ Created helper scripts for easy startup
- ✅ Added diagnostic tools

## Files You Can Use

| File | Purpose |
|------|---------|
| `start_dashboard.sh` | Start the dashboard (recommended) |
| `check_dashboard_setup.py` | Verify everything is working |
| `DASHBOARD_SETUP.md` | Detailed setup guide |

## Verify Setup

```bash
cd /home/dzoan/GIT-Dash-IntAIL
python3 check_dashboard_setup.py
```

Should show: **✅ ALL CHECKS PASSED!**

## Start Dashboard

```bash
cd /home/dzoan/GIT-Dash-IntAIL
./start_dashboard.sh
```

The warnings should be gone! 🎉

## If You Still Have Issues

1. Make sure you're in the right directory:
   ```bash
   cd /home/dzoan/GIT-Dash-IntAIL
   pwd  # Should show: /home/dzoan/GIT-Dash-IntAIL
   ```

2. Run diagnostics:
   ```bash
   python3 check_dashboard_setup.py
   ```

3. Enable debug mode:
   ```bash
   DEBUG_IMPORTS=true streamlit run dashboard/app.py
   ```

## What the Dashboard Can Do Now

With the scanners working, you can:

- 📦 **Scan for all component versions** (Helm, Kustomize, containers, etc.)
- 🔍 **Scan OpenStack components** in your repository
- 🔄 **Analyze compatibility** between components
- 📊 **View recommendations** for your stack

Click the "🔄 Run New Scan" or "🔄 Run Repository Scan" buttons in the dashboard!
