# Test Repository Scanning

## How to Test

1. **Start the dashboard:**
   ```bash
   cd /home/dzoan/GIT-Dash-IntAIL/dashboard
   streamlit run app.py
   ```

2. **Check the sidebar:**
   - Should show: "🔍 Active Repo: Dashboard (current dir)"

3. **Enter a test repository URL:**
   ```
   https://github.com/octocat/Hello-World
   ```

4. **Click "🔍 Scan This Repo"**
   - Should show: "🔄 Cloning repository..."
   - Should show: "✅ Repository cloned successfully!"
   - Should show: "📁 Repository cloned to: temp_repos/Hello-World"
   - Should show: "🔄 Refreshing page to start scan..."
   - Page should automatically refresh

5. **After refresh, check:**
   - Sidebar should show: "🔍 Active Repo: Hello-World"
   - Repository Overview should show: "✅ Currently Analyzing: `temp_repos/Hello-World`"
   - Debug Info (expand it) should show:
     - active_repo_path: `temp_repos/Hello-World`
     - cloned_repo_path: `temp_repos/Hello-World`
     - ANALYZE_REPO_PATH: `temp_repos/Hello-World`
   - Metrics should show data from Hello-World repo:
     - Repository: Hello-World
     - Total Commits: 1 (or similar small number)
     - Contributors: The Octocat

6. **Check all sections:**
   - Top Contributors should show "The Octocat"
   - All git metrics should be from Hello-World repo

7. **Click "🔄 Reset"**
   - Sidebar should show: "🔍 Active Repo: Dashboard (current dir)"
   - Data should return to dashboard repo

## Expected Behavior

### Before Scanning
```
Sidebar: 🔍 Active Repo: Dashboard (current dir)
Overview: 📊 Analyzing Repository: Current directory (dashboard repo)
Contributors: Shows dashboard contributors
```

### After Scanning Hello-World
```
Sidebar: 🔍 Active Repo: Hello-World
Overview: ✅ Currently Analyzing: temp_repos/Hello-World
         📦 Repository: Hello-World
         📝 Total Commits: 1
         👥 Contributors: 1
Contributors: The Octocat (1 commit)
```

### After Reset
```
Sidebar: 🔍 Active Repo: Dashboard (current dir)
Overview: 📊 Analyzing Repository: Current directory (dashboard repo)
Contributors: Shows dashboard contributors again
```

## Troubleshooting

### Issue: Data doesn't update after scanning
**Check:**
1. Open Debug Info expander
2. Verify `active_repo_path` is set to the cloned repo path
3. Verify `ANALYZE_REPO_PATH` matches `active_repo_path`
4. Check browser console for errors (F12)
5. Try hard refresh (Ctrl+Shift+R or Cmd+Shift+R)

### Issue: Clone fails
**Check:**
1. Internet connection
2. Repository URL is correct and public
3. Check error message for details
4. Try a different repository

### Issue: Metrics show wrong data
**Check:**
1. Debug Info shows correct paths
2. Sidebar shows correct active repo
3. Try clicking "Reset" then scanning again
4. Clear browser cache and refresh

## Debug Commands

Check if repository was cloned:
```bash
ls -la /home/dzoan/GIT-Dash-IntAIL/temp_repos/
```

Check git commands work on cloned repo:
```bash
cd /home/dzoan/GIT-Dash-IntAIL
git -C temp_repos/Hello-World log --oneline
git -C temp_repos/Hello-World shortlog -sn --all
```

## Test Different Repositories

### Small Repos (Fast)
```
https://github.com/octocat/Hello-World
https://github.com/octocat/Spoon-Knife
```

### Medium Repos
```
https://github.com/rackerlabs/genestack
```

### Large Repos (Slow)
```
https://github.com/kubernetes/kubernetes
https://github.com/django/django
```

## What Should Change

When you scan a new repository, **ALL** of these should update:

- ✅ Sidebar "Active Repo" indicator
- ✅ Repository Overview section
- ✅ Total commits count
- ✅ Total branches count
- ✅ Total contributors count
- ✅ Latest commit info
- ✅ Top Contributors list
- ✅ Branch Statistics table
- ✅ Most Modified Files
- ✅ Pull Requests
- ✅ Repository Health Gauges
- ✅ Contribution Calendar
- ✅ All charts and visualizations

If ANY of these don't update, there's a bug that needs fixing.
