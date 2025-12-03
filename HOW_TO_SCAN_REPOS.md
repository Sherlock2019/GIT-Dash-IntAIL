# How to Scan Any Git Repository

## Quick Start Guide

### Step 1: Launch the Dashboard
```bash
cd dashboard
streamlit run app.py
```

### Step 2: Enter Repository URL
At the top of the dashboard, you'll see:

```
🔗 Git Repository URL
┌─────────────────────────────────────────────────────┐
│ Enter Git Repository URL to analyze                 │
│ https://github.com/rackerlabs/genestack             │
└─────────────────────────────────────────────────────┘
[🔍 Scan This Repo]  [🔄 Reset]
```

**Supported URL formats:**
- HTTPS: `https://github.com/user/repo`
- SSH: `git@github.com:user/repo.git` (auto-converted)
- Git protocol: `git://example.com/repo` (auto-converted)

### Step 3: Click "Scan This Repo"
The dashboard will:
1. Clone the repository (shallow clone for speed)
2. Store it in `temp_repos/` directory
3. Automatically start analyzing it

### Step 4: View All Data
Once scanning is complete, you'll see comprehensive data:

#### 📊 Repository Overview
```
✅ Currently Analyzing: temp_repos/genestack

┌──────────────┬──────────────┬──────────────┬──────────────┐
│ 📦 Repository│ 📝 Commits   │ 🌿 Branches  │ 👥 Contributors│
│ genestack   │ 1,234        │ 15           │ 42            │
└──────────────┴──────────────┴──────────────┴──────────────┘

🕐 Latest Commit: abc1234 - Fix bug in deployment (2 hours ago by John Doe)
```

#### All Dashboard Sections Show Scanned Repo Data:
- ✅ **Contributors**: Top contributors from scanned repo
- ✅ **Branches**: Branch statistics from scanned repo
- ✅ **Commits**: Commit history from scanned repo
- ✅ **Files**: Most modified files from scanned repo
- ✅ **Pull Requests**: PR history from scanned repo
- ✅ **Health Metrics**: Repository health scores
- ✅ **Contribution Calendar**: Activity heatmap
- ✅ **Version Inventory**: Component versions found
- ✅ **OpenStack Analysis**: OpenStack compatibility (if applicable)

### Step 5: Reset to Dashboard Repo (Optional)
Click the "🔄 Reset" button to switch back to analyzing the dashboard's own repository.

## Example Repositories to Try

### Popular Open Source Projects
```
https://github.com/kubernetes/kubernetes
https://github.com/django/django
https://github.com/python/cpython
https://github.com/torvalds/linux
```

### OpenStack Projects
```
https://github.com/openstack/nova
https://github.com/openstack/neutron
https://github.com/openstack/keystone
https://github.com/rackerlabs/genestack
```

### Your Own Repositories
```
https://github.com/YOUR_USERNAME/YOUR_REPO
https://gitlab.com/YOUR_USERNAME/YOUR_REPO
```

## What Data is Displayed?

### 1. Repository Overview
- Repository name
- Total commits
- Number of branches
- Number of contributors
- Latest commit information

### 2. Contributor Analysis
- Top 10 contributors by commit count
- Contribution percentages
- Detailed contributor profiles
- Branch contributions per contributor
- Files modified by each contributor

### 3. Branch Statistics
- Top 10 branches by commit count
- Files updated per branch
- Most modified files per branch
- Recent updates per branch
- Branch activity timeline

### 4. File Change Analysis
- Most modified files (top 10)
- Change frequency
- Risk assessment for each file
- Suggestions for high-churn files

### 5. Pull Request History
- Last 10 merged PRs
- PR titles and authors
- Merge dates
- PR activity trends

### 6. Repository Health Metrics
- **Commit Frequency**: Score based on commit activity
- **Review Velocity**: Average PR review time
- **Code Churn Stability**: Code stability score

### 7. Contribution Calendar
- GitHub-style heatmap
- Last 12 months of activity
- Color-coded by contribution intensity
- Per-contributor breakdowns

### 8. Version Inventory
Scans for and displays:
- Helm chart versions
- Docker image versions
- Python package versions
- OpenStack service versions
- Kubernetes manifests
- Ansible roles
- CI/CD pipeline configurations

### 9. OpenStack Compatibility (if applicable)
- OpenStack component versions detected
- Release compatibility analysis
- Version mismatches
- Upgrade recommendations

## Tips & Tricks

### 💡 Tip 1: Large Repositories
For very large repositories (like Linux kernel), the initial clone may take a few minutes. The dashboard uses shallow clones (`--depth 1`) to speed this up.

### 💡 Tip 2: Cached Clones
Once a repository is cloned, it's cached in `temp_repos/`. You can re-analyze it quickly by entering the same URL again.

### 💡 Tip 3: Private Repositories
Currently, only public repositories are supported. For private repos, you would need to:
1. Clone manually to `temp_repos/`
2. Use the file path in the URL field

### 💡 Tip 4: Compare Repositories
To compare multiple repositories:
1. Scan first repository and take screenshots
2. Click "Reset"
3. Scan second repository
4. Compare the metrics side-by-side

### 💡 Tip 5: Export Reports
After scanning, you can export:
- Component inventory (CSV/Markdown)
- OpenStack compatibility report (CSV/JSON)
- Repository health metrics (JSON)

All reports are saved in the `reports/` directory.

## Troubleshooting

### ❌ Clone Failed
**Problem**: "Failed to clone repository"
**Solutions**:
- Check the URL is correct and accessible
- Ensure you have internet connection
- Try using HTTPS instead of SSH format
- Check if the repository is public

### ❌ Timeout Error
**Problem**: "Clone operation timed out"
**Solutions**:
- Repository may be too large
- Try a smaller repository first
- Check your internet speed
- Increase timeout in code if needed

### ❌ No Data Displayed
**Problem**: Dashboard shows empty sections
**Solutions**:
- Ensure repository was cloned successfully
- Check that repository has commits
- Try clicking "Reset" and scanning again
- Refresh the browser page (F5)

### ❌ Permission Denied
**Problem**: "Permission denied" error
**Solutions**:
- Repository may be private
- Clone manually with credentials
- Use a public repository instead

## Advanced Usage

### Analyze Specific Branch
Currently, the dashboard analyzes the default branch. To analyze a specific branch:
1. Clone the repository manually
2. Checkout the desired branch
3. Point the dashboard to that local path

### Analyze Local Repository
To analyze a local repository without cloning:
1. Enter the local path in the URL field (e.g., `/path/to/repo`)
2. Click "Scan This Repo"
3. Dashboard will analyze the local repository

### Batch Analysis
To analyze multiple repositories:
1. Create a script that calls the scanning functions
2. Loop through a list of repository URLs
3. Export reports for each repository
4. Compare results programmatically

## Need Help?

- Check `REPO_SCANNER_UPDATES.md` for technical details
- Review `README.md` for general dashboard information
- Check `DEPLOYMENT_GUIDE.md` for deployment instructions
- Open an issue on GitHub for bugs or feature requests

---

**Happy Repository Scanning! 🚀**
