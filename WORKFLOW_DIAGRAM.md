# Repository Scanner Workflow

## Visual Workflow Diagram

```
┌─────────────────────────────────────────────────────────────────┐
│                    GIT-DASH-INTAIL DASHBOARD                    │
│                  Universal Repository Analyzer                   │
└─────────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────────┐
│  🔗 Git Repository URL                                          │
│  ┌───────────────────────────────────────────────────────────┐ │
│  │ Enter Git Repository URL to analyze                       │ │
│  │ https://github.com/user/repo                              │ │
│  └───────────────────────────────────────────────────────────┘ │
│  [🔍 Scan This Repo]  [🔄 Reset]                               │
└─────────────────────────────────────────────────────────────────┘
                              │
                              ▼
                    User Clicks "Scan This Repo"
                              │
                              ▼
┌─────────────────────────────────────────────────────────────────┐
│  🔄 CLONING REPOSITORY                                          │
│  ┌───────────────────────────────────────────────────────────┐ │
│  │ • Clean and validate URL                                  │ │
│  │ • Create temp_repos/ directory                            │ │
│  │ • Run: git clone --depth 1 <url> temp_repos/<repo_name>  │ │
│  │ • Set active_repo_path in session state                   │ │
│  └───────────────────────────────────────────────────────────┘ │
└─────────────────────────────────────────────────────────────────┘
                              │
                              ▼
                    ✅ Clone Successful
                              │
                              ▼
┌─────────────────────────────────────────────────────────────────┐
│  📊 REPOSITORY OVERVIEW                                         │
│  ┌───────────────────────────────────────────────────────────┐ │
│  │ ✅ Currently Analyzing: temp_repos/repo_name              │ │
│  │                                                            │ │
│  │ ┌──────────┬──────────┬──────────┬──────────┐            │ │
│  │ │ 📦 Repo  │ 📝 Commits│ 🌿 Branches│ 👥 Contributors│    │ │
│  │ │ repo_name│ 1,234    │ 15       │ 42        │            │ │
│  │ └──────────┴──────────┴──────────┴──────────┘            │ │
│  │                                                            │ │
│  │ 🕐 Latest Commit: abc1234 - Fix bug (2h ago by John)     │ │
│  └───────────────────────────────────────────────────────────┘ │
└─────────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────────┐
│  📈 ALL DASHBOARD SECTIONS (Dynamic)                            │
│                                                                 │
│  ┌───────────────────────────────────────────────────────────┐ │
│  │ 👥 TOP CONTRIBUTORS                                       │ │
│  │ • Extracted from scanned repo                             │ │
│  │ • git shortlog -sn --all (in scanned repo)                │ │
│  └───────────────────────────────────────────────────────────┘ │
│                                                                 │
│  ┌───────────────────────────────────────────────────────────┐ │
│  │ 🌿 BRANCH STATISTICS                                      │ │
│  │ • Extracted from scanned repo                             │ │
│  │ • git branch -r (in scanned repo)                         │ │
│  └───────────────────────────────────────────────────────────┘ │
│                                                                 │
│  ┌───────────────────────────────────────────────────────────┐ │
│  │ 📝 COMMIT HISTORY                                         │ │
│  │ • Extracted from scanned repo                             │ │
│  │ • git log (in scanned repo)                               │ │
│  └───────────────────────────────────────────────────────────┘ │
│                                                                 │
│  ┌───────────────────────────────────────────────────────────┐ │
│  │ 📁 FILE CHANGES                                           │ │
│  │ • Most modified files from scanned repo                   │ │
│  │ • Risk analysis and suggestions                           │ │
│  └───────────────────────────────────────────────────────────┘ │
│                                                                 │
│  ┌───────────────────────────────────────────────────────────┐ │
│  │ 🔀 PULL REQUESTS                                          │ │
│  │ • Merge history from scanned repo                         │ │
│  │ • git log --merges (in scanned repo)                      │ │
│  └───────────────────────────────────────────────────────────┘ │
│                                                                 │
│  ┌───────────────────────────────────────────────────────────┐ │
│  │ 🏎 REPOSITORY HEALTH METRICS                              │ │
│  │ • Commit Frequency (from scanned repo)                    │ │
│  │ • Review Velocity (from scanned repo)                     │ │
│  │ • Code Churn Stability (from scanned repo)                │ │
│  └───────────────────────────────────────────────────────────┘ │
│                                                                 │
│  ┌───────────────────────────────────────────────────────────┐ │
│  │ 🔥 CONTRIBUTION CALENDAR                                  │ │
│  │ • GitHub-style heatmap                                    │ │
│  │ • Last 12 months from scanned repo                        │ │
│  └───────────────────────────────────────────────────────────┘ │
│                                                                 │
│  ┌───────────────────────────────────────────────────────────┐ │
│  │ 📦 VERSION INVENTORY                                      │ │
│  │ • Scans scanned repo for components                       │ │
│  │ • Helm, Docker, Python, OpenStack, etc.                   │ │
│  └───────────────────────────────────────────────────────────┘ │
│                                                                 │
│  ┌───────────────────────────────────────────────────────────┐ │
│  │ 🔧 OPENSTACK COMPATIBILITY                                │ │
│  │ • Analyzes OpenStack components in scanned repo           │ │
│  │ • Version compatibility checks                            │ │
│  └───────────────────────────────────────────────────────────┘ │
└─────────────────────────────────────────────────────────────────┘
                              │
                              ▼
                    User Clicks "Reset" (Optional)
                              │
                              ▼
┌─────────────────────────────────────────────────────────────────┐
│  🔄 RESET TO DASHBOARD REPO                                     │
│  ┌───────────────────────────────────────────────────────────┐ │
│  │ • Clear active_repo_path                                  │ │
│  │ • Clear cloned_repo_path                                  │ │
│  │ • Reset scan flags                                        │ │
│  │ • Reload page                                             │ │
│  └───────────────────────────────────────────────────────────┘ │
└─────────────────────────────────────────────────────────────────┘
                              │
                              ▼
                    Back to Dashboard Repo Analysis
```

## Data Flow Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                        USER INPUT                               │
│                  Repository URL or Path                         │
└────────────────────────────┬────────────────────────────────────┘
                             │
                             ▼
┌─────────────────────────────────────────────────────────────────┐
│                    SESSION STATE                                │
│  ┌────────────────────────────────────────────────────────────┐│
│  │ • git_repo_url: "https://github.com/user/repo"            ││
│  │ • cloned_repo_path: "temp_repos/repo"                     ││
│  │ • active_repo_path: "temp_repos/repo"                     ││
│  │ • trigger_repo_clone: True/False                          ││
│  │ • trigger_external_scan: True/False                       ││
│  └────────────────────────────────────────────────────────────┘│
└────────────────────────────┬────────────────────────────────────┘
                             │
                             ▼
┌─────────────────────────────────────────────────────────────────┐
│                    GIT COMMAND WRAPPER                          │
│  ┌────────────────────────────────────────────────────────────┐│
│  │ def git(cmd, repo_path=None):                             ││
│  │     if repo_path:                                         ││
│  │         cmd = f"git -C {repo_path} {cmd}"                 ││
│  │     return subprocess.check_output(cmd, ...)              ││
│  └────────────────────────────────────────────────────────────┘│
└────────────────────────────┬────────────────────────────────────┘
                             │
                             ▼
┌─────────────────────────────────────────────────────────────────┐
│                    ANALYZE_REPO_PATH                            │
│         = st.session_state.get('active_repo_path', None)        │
└────────────────────────────┬────────────────────────────────────┘
                             │
             ┌───────────────┼───────────────┐
             │               │               │
             ▼               ▼               ▼
    ┌────────────┐  ┌────────────┐  ┌────────────┐
    │   Git      │  │  Health    │  │  Scanners  │
    │  Metrics   │  │  Metrics   │  │  (Version, │
    │            │  │            │  │  OpenStack)│
    └──────┬─────┘  └──────┬─────┘  └──────┬─────┘
           │               │               │
           └───────────────┼───────────────┘
                           │
                           ▼
                  ┌────────────────┐
                  │   DASHBOARD    │
                  │    DISPLAY     │
                  └────────────────┘
```

## Key Technical Points

### 1. Git Command Execution
```python
# Before (only current directory):
git("git shortlog -sn --all")

# After (any repository):
git("git shortlog -sn --all", ANALYZE_REPO_PATH)
```

### 2. Repository Path Resolution
```python
# Determine which repo to analyze
ANALYZE_REPO_PATH = st.session_state.get('active_repo_path', None)

# If None: analyze dashboard repo (current directory)
# If set: analyze cloned external repo
```

### 3. Session State Flow
```python
User enters URL
    ↓
st.session_state['git_repo_url'] = url
    ↓
st.session_state['trigger_repo_clone'] = True
    ↓
Clone repository
    ↓
st.session_state['cloned_repo_path'] = clone_path
st.session_state['active_repo_path'] = clone_path
    ↓
All metrics use active_repo_path
    ↓
User clicks Reset
    ↓
st.session_state['active_repo_path'] = None
    ↓
Back to dashboard repo
```

## Example: Scanning Kubernetes

```
Step 1: User Input
URL: https://github.com/kubernetes/kubernetes

Step 2: Clone
$ git clone --depth 1 https://github.com/kubernetes/kubernetes temp_repos/kubernetes

Step 3: Set Active Path
active_repo_path = "temp_repos/kubernetes"

Step 4: Extract Metrics
$ git -C temp_repos/kubernetes shortlog -sn --all
$ git -C temp_repos/kubernetes branch -r
$ git -C temp_repos/kubernetes log --merges
... etc ...

Step 5: Display Results
• Repository: kubernetes
• Commits: 120,000+
• Contributors: 3,000+
• Branches: 50+
• All charts and tables show Kubernetes data
```

## Benefits of This Architecture

1. **Separation of Concerns**: Git commands abstracted through wrapper function
2. **Flexibility**: Easy to switch between repositories
3. **Safety**: Uses shlex.quote for path safety
4. **Consistency**: Single source of truth (active_repo_path)
5. **Maintainability**: Changes in one place affect all metrics
6. **User-Friendly**: Simple UI with clear feedback

## Error Handling

```
Clone Failed
    ↓
Show error message
    ↓
Keep active_repo_path = None
    ↓
Continue with dashboard repo

Timeout
    ↓
Show timeout message
    ↓
Allow user to retry

Invalid URL
    ↓
Show validation error
    ↓
Keep previous state
```

---

This workflow ensures that **all data displayed on the dashboard** comes from the **repository input by the user**, making it a truly universal Git repository analyzer.
