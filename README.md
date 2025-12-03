# 🧬 Genestack-dash-INTAIL

**A Universal Git Repository Intelligence Dashboard**

Transform **any Git repository** into a fully visual intelligence platform with real-time analytics, contributor insights, branch health monitoring, and AI-powered recommendations.

## 🌟 NEW: Universal Repository Scanner

**Analyze ANY Git repository with just a URL!**

Simply enter any Git repository URL (GitHub, GitLab, Bitbucket, etc.) and the dashboard will:
- ✅ Clone the repository automatically
- ✅ Extract all metrics (commits, contributors, branches, files)
- ✅ Display comprehensive analytics and visualizations
- ✅ Scan for component versions (Helm, Docker, OpenStack, etc.)
- ✅ Analyze repository health and provide recommendations

**No setup required - just paste a URL and click scan!**

📖 **Quick Guide**: See [HOW_TO_SCAN_REPOS.md](HOW_TO_SCAN_REPOS.md) for detailed instructions

---

## 🚀 Quick Start

```bash
# Clone the repository
git clone git@github.com:Sherlock2019/GIT-Dash-IntAIL.git
cd GIT-Dash-IntAIL

# Make start script executable
chmod +x start.sh

# Run the dashboard
./start.sh
```

The dashboard will be available at `http://localhost:8600`

---

## ✨ Features

### 🌐 **Universal Repository Scanner** ⭐ NEW
- **Analyze Any Repository** - Enter any Git URL and scan instantly
- **Automatic Cloning** - No manual setup required
- **Comprehensive Analysis** - All metrics extracted automatically
- **Dynamic Dashboard** - All sections adapt to scanned repository
- **One-Click Reset** - Easy return to dashboard repository
- **Supported Platforms** - GitHub, GitLab, Bitbucket, self-hosted Git

### 🎨 **Theme System**
- **Dark/Light Mode Toggle** - Beautiful BMW-inspired dark theme and bright light theme
- **Neon Blue Section Titles** - Eye-catching section headers
- **Fully Themed Components** - Gauges, charts, tables, and cards adapt to theme

### 📊 **BMW Repo Health Gauges**
- **Commit Frequency** - Track repository activity levels
- **Review Velocity** - Monitor PR merge speed
- **Code Churn Stability** - Analyze code change patterns

### 📈 **Intelligence Dashboard**
- **Contributor Analytics** - Top contributors with medals and detailed breakdowns
- **Branch Intelligence** - Active branches, PR/MR statistics
- **File Volatility Tracking** - Most modified files and risk analysis
- **AI-Generated Insights** - Automated recommendations and risk detection
- **Heatmaps** - Contributor activity visualization
- **Drift Detection** - Kubernetes/Helm configuration drift analysis

### 🔔 **Notifications**
- Slack webhook integration
- Microsoft Teams message cards

---

## 📁 Directory Structure

```
GIT-Dash-IntAIL/
├── dashboard/          # Streamlit UI application
│   ├── app.py         # Main dashboard application
│   ├── theme_manager.py      # Dark/light theme system
│   ├── bmw_repo_health_gauges.py  # BMW-style health gauges
│   ├── repo_health_metrics.py     # Git-based KPI calculations
│   └── capture_dashboard.py  # Screenshot capture utility
├── drift/             # Kubernetes drift detection
├── heatmap/           # Contributor activity heatmap generator
├── notify/            # Slack + Teams notifications
├── scripts/           # Utility scripts
├── start.sh           # Launch script
└── requirements.txt   # Python dependencies
```

---

## 🔧 Requirements

- Python 3.10+
- Git
- Virtual environment (auto-created by start.sh)

---

## 🎯 Usage

### Basic Usage

```bash
./start.sh
```

### Custom Port

```bash
PORT=9000 ./start.sh
```

### Custom Server IP

```bash
SERVER_IP=192.168.1.100 PORT=8600 ./start.sh
```

---

## 🎨 Theme Customization

The dashboard includes a comprehensive theme system:

- **Light Theme**: Bright, high-contrast colors
- **Dark Theme**: BMW-inspired neon glow effects
- **Theme Toggle**: Switch between themes using the toggle at the top

Section titles automatically adapt:
- **Dark Mode**: Neon blue (#00FFFF)
- **Light Mode**: IBM blue (#006699)

---

## 📊 Dashboard Components

### 🏎️ BMW Repo Health Gauges
Real Git-based KPIs:
- Commit frequency scoring
- PR review velocity analysis
- Code churn stability metrics

### 🏆 Top Contributors Recognition
- Gold, Silver, Bronze medals for top 3 contributors
- Detailed contribution breakdown (branches, files)
- Thank you messages

### 📋 Key Metrics Overview
- Top 5 Files percentage
- Top 5 Contributors percentage
- Top 5 Branches percentage

### 🔍 SO WHAT: AI Findings
- AI Analysis of modified files
- Issue trend summary
- Suggested actions

### ❓ What Now?
- Recommended actions table
- Priority-based sorting
- Actionable insights

---

## 🔔 Notifications Setup

### Slack

```bash
export SLACK_WEBHOOK_URL="https://hooks.slack.com/services/YOUR/WEBHOOK/URL"
```

### Microsoft Teams

```bash
export TEAMS_WEBHOOK_URL="https://outlook.office.com/webhook/YOUR/WEBHOOK/URL"
```

---

## 🛠️ Development

### Install Development Dependencies

```bash
source .venv/bin/activate
pip install -r requirements.txt
```

### Run Dashboard in Development Mode

```bash
streamlit run dashboard/app.py --server.port=8600
```

---

## 📝 License

See LICENSE file for details.

---

## 🤝 Contributing

Contributions welcome! Please feel free to submit a Pull Request.

---

## 📧 Support

For issues and questions, please open an issue on GitHub.

---

**Made with ❤️ for DevOps, SRE, and Engineering Teams**
