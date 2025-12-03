# Repository Scanner Updates

## Overview
The dashboard has been updated to scan **any Git repository** input by the user and display **all data** on the page. All metrics, charts, and analysis now dynamically switch to the scanned repository.

## Key Changes

### 1. Dynamic Repository Analysis
- **Before**: Dashboard only analyzed its own repository (the dashboard code itself)
- **After**: Dashboard can clone and analyze ANY external Git repository

### 2. Modified Files

#### `dashboard/app.py`
- Updated `git()` function to accept optional `repo_path` parameter
- Added `ANALYZE_REPO_PATH` variable to track which repository is being analyzed
- Updated ALL git metric extractions to use the active repository path:
  - Contributors analysis
  - Branch statistics
  - Commit history
  - File change tracking
  - Pull request analysis
  - Contribution calendar
  - All other git-based metrics
- Added comprehensive repository overview section showing:
  - Repository name
  - Total commits
  - Number of branches
  - Number of contributors
  - Latest commit information
- Added "Reset" button to switch back to analyzing the dashboard repository
- Updated README display to show README from the scanned repository

#### `dashboard/repo_health_metrics.py`
- Updated `sh()` helper function to accept optional `repo_path` parameter
- Updated all KPI functions to accept and use `repo_path`:
  - `get_commit_frequency(repo_path=None)`
  - `get_review_velocity(repo_path=None)`
  - `get_churn_stability(repo_path=None)`
  - `load_repo_health(repo_path=None)`

#### `dashboard/bmw_repo_health_gauges.py`
- Updated `render_repo_health_gauges()` to accept optional `repo_path` parameter
- Passes `repo_path` to `load_repo_health()` for accurate metrics

### 3. User Workflow

#### Step 1: Enter Repository URL
```
🔗 Git Repository URL
[Enter Git Repository URL to analyze]
[🔍 Scan This Repo] [🔄 Reset]
```

Users can enter any Git repository URL:
- GitHub: `https://github.com/user/repo`
- GitLab: `https://gitlab.com/user/repo`
- SSH format: `git@github.com:user/repo.git` (automatically converted)
- Git protocol: `git://example.com/repo` (automatically converted)

#### Step 2: Repository Cloning
- Dashboard automatically clones the repository to `temp_repos/` directory
- Uses shallow clone (`--depth 1`) for faster performance
- Shows progress with spinner and status messages

#### Step 3: Comprehensive Analysis
Once cloned, the dashboard displays ALL data for the scanned repository:

**Repository Overview Section:**
- Repository name
- Total commits
- Number of branches
- Number of contributors
- Latest commit details

**Git Metrics (All Dynamic):**
- Top 10 contributors with commit counts
- Branch statistics and file changes
- Most modified files with risk analysis
- Pull request history
- Contributor heatmap
- GitHub-style contribution calendar

**Repository Health Gauges:**
- Commit Frequency score
- Review Velocity score
- Code Churn Stability score

**Component Scanning:**
- Version Inventory scan (Helm, Docker, Python packages, etc.)
- OpenStack component compatibility analysis
- Detailed compatibility tables with filters

**Visual Analytics:**
- Contribution charts
- Branch activity graphs
- File change heatmaps
- Time-based activity patterns

#### Step 4: Reset to Dashboard
Click the "🔄 Reset" button to switch back to analyzing the dashboard's own repository.

### 4. Technical Implementation

#### Git Command Execution
All git commands now use the `-C` flag to execute in the target repository:
```python
def git(cmd, repo_path=None):
    if repo_path:
        if cmd.startswith("git "):
            cmd = f"git -C {shlex.quote(str(repo_path))} " + cmd[4:]
    return subprocess.check_output(cmd, shell=True, text=True).strip()
```

#### Session State Management
```python
st.session_state['active_repo_path']  # Currently analyzed repository
st.session_state['cloned_repo_path']  # Path to cloned repository
st.session_state['git_repo_url']      # Repository URL
```

### 5. Benefits

1. **Universal Repository Analysis**: Analyze any Git repository without manual setup
2. **Comprehensive Data Display**: All dashboard sections automatically use the scanned repo
3. **No Code Changes Required**: Users don't need to modify any code
4. **Persistent Analysis**: Cloned repositories remain available for quick re-analysis
5. **Easy Reset**: One-click return to dashboard repository analysis

### 6. Supported Repository Types

- ✅ GitHub repositories
- ✅ GitLab repositories
- ✅ Bitbucket repositories
- ✅ Self-hosted Git servers
- ✅ Any Git repository accessible via HTTPS or SSH

### 7. Example Usage

**Analyze Kubernetes:**
```
https://github.com/kubernetes/kubernetes
```

**Analyze Django:**
```
https://github.com/django/django
```

**Analyze any OpenStack project:**
```
https://github.com/openstack/nova
```

### 8. Performance Considerations

- Shallow clones (`--depth 1`) used for faster cloning
- Cloned repositories cached in `temp_repos/` directory
- Timeout protection (5 minutes for clone operations)
- Graceful error handling for failed clones

### 9. Future Enhancements

Potential improvements:
- Add support for private repositories (authentication)
- Allow branch selection for analysis
- Compare multiple repositories side-by-side
- Export comprehensive reports for scanned repositories
- Add repository comparison metrics

## Testing

To test the changes:

1. Start the dashboard:
   ```bash
   cd dashboard
   streamlit run app.py
   ```

2. Enter a repository URL (e.g., `https://github.com/rackerlabs/genestack`)

3. Click "🔍 Scan This Repo"

4. Wait for cloning to complete

5. Verify all sections show data from the scanned repository:
   - Repository Overview shows correct repo name and stats
   - Contributors list matches the scanned repo
   - Branch information is from the scanned repo
   - All charts and metrics reflect the scanned repo

6. Click "🔄 Reset" to return to dashboard repo analysis

## Conclusion

The dashboard is now a **universal Git repository analyzer** that can scan and display comprehensive data for any repository input by the user. All metrics, charts, and analysis dynamically adapt to the scanned repository, providing a complete view of repository health, activity, and composition.
