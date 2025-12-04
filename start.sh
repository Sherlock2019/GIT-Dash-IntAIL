#!/usr/bin/env bash
# Start script for the Genestack Intelligence Dashboard
# Kills existing processes and ensures clean startup

set -e

# Get the directory where this script is located
SCRIPT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"

# Change to the project root directory
cd "$SCRIPT_DIR"

# Configuration
PORT=${PORT:-8600}
SERVER_IP=${SERVER_IP:-"0.0.0.0"}

echo ""
echo "🧬=========================================================="
echo "       Starting Genestack-dash-INTAIL Dashboard"
echo "       Universal Git Repository Analyzer"
echo "==========================================================🧬"
echo ""
echo "📁 Working directory: $(pwd)"
echo "🐍 Python version: $(python3 --version)"
echo "🌐 Server: $SERVER_IP:$PORT"
echo ""

# Kill any existing Streamlit processes on the target port
echo "🔍 Checking for existing processes on port $PORT..."
EXISTING_PID=$(lsof -ti:$PORT 2>/dev/null || true)
if [ ! -z "$EXISTING_PID" ]; then
    echo "⚠️  Found existing process(es) on port $PORT: $EXISTING_PID"
    echo "🔪 Killing existing process(es) on port $PORT..."
    kill -9 $EXISTING_PID 2>/dev/null || true
    sleep 2
    echo "✅ Port $PORT is now free"
else
    echo "✅ Port $PORT is available"
fi

# Also free the default Streamlit UI port (8501) if it differs from $PORT
if [ "$PORT" != "8501" ]; then
    EXTRA_PID=$(lsof -ti:8501 2>/dev/null || true)
    if [ ! -z "$EXTRA_PID" ]; then
        echo "🔪 Killing existing process(es) on default Streamlit port 8501: $EXTRA_PID"
        kill -9 $EXTRA_PID 2>/dev/null || true
        sleep 1
    fi
fi

echo ""

# Ensure virtual environment exists
if [ ! -d "$SCRIPT_DIR/.venv" ]; then
    echo "📦 Creating virtual environment..."
    python3 -m venv "$SCRIPT_DIR/.venv"
fi

echo "📦 Activating virtual environment..."
source "$SCRIPT_DIR/.venv/bin/activate"

echo "📥 Installing dependencies..."
pip install --upgrade pip -q
pip install -q -r "$SCRIPT_DIR/requirements.txt"

echo ""
echo "🔍 Checking for required files..."
echo "  version_inventory.py: $([ -f version_inventory.py ] && echo '✅' || echo '❌ (optional)')"
echo "  openstack_repo_scanner.py: $([ -f openstack_repo_scanner.py ] && echo '✅' || echo '❌ (optional)')"
echo "  dashboard/app.py: $([ -f dashboard/app.py ] && echo '✅' || echo '❌ REQUIRED')"
echo "  dashboard/repo_health_metrics.py: $([ -f dashboard/repo_health_metrics.py ] && echo '✅' || echo '❌ (optional)')"
echo "  dashboard/bmw_repo_health_gauges.py: $([ -f dashboard/bmw_repo_health_gauges.py ] && echo '✅' || echo '❌ (optional)')"
echo ""

# Check if dashboard/app.py exists (required)
if [ ! -f dashboard/app.py ]; then
    echo "❌ ERROR: dashboard/app.py not found!"
    echo "   Please ensure you're running this script from the project root directory."
    exit 1
fi

echo "🧠 Generating latest intelligence reports..."
if [ -f "$SCRIPT_DIR/drift/detect_drift.py" ]; then
    python3 "$SCRIPT_DIR/drift/detect_drift.py" || echo "⚠️  Drift detection skipped (optional)"
else
    echo "ℹ️  Drift detection not available (optional)"
fi

if [ -f "$SCRIPT_DIR/heatmap/contributor_heatmap.py" ]; then
    python3 "$SCRIPT_DIR/heatmap/contributor_heatmap.py" || echo "⚠️  Heatmap generation skipped (optional)"
else
    echo "ℹ️  Heatmap generation not available (optional)"
fi

echo "📨 Sending notifications (Slack + Teams if configured)..."
if [ -f "$SCRIPT_DIR/notify/slack_notify.py" ]; then
    python3 "$SCRIPT_DIR/notify/slack_notify.py" || echo "⚠️  Slack notification skipped (optional)"
else
    echo "ℹ️  Slack notifications not configured (optional)"
fi

if [ -f "$SCRIPT_DIR/notify/teams_notify.py" ]; then
    python3 "$SCRIPT_DIR/notify/teams_notify.py" || echo "⚠️  Teams notification skipped (optional)"
else
    echo "ℹ️  Teams notifications not configured (optional)"
fi

echo ""
echo "🚀=========================================================="
echo "   Launching Dashboard..."
echo "==========================================================🚀"
echo ""
echo "📡 You can access the dashboard at:"
echo "   ▶ Local:    http://localhost:$PORT"
echo "   ▶ Network:  http://$SERVER_IP:$PORT"
echo ""
echo "💡 TIP: To analyze any Git repository:"
echo "   1. Enter the repository URL in the text box"
echo "   2. Click '🔍 Scan This Repo'"
echo "   3. Wait for cloning to complete"
echo "   4. View comprehensive analytics!"
echo ""
echo "🛑 To stop the dashboard: use 'pkill -f \"streamlit run dashboard/app.py\"' or kill the PID shown below"
echo "==========================================================🚀"
echo ""

# Run streamlit from the project root with relative path (background)
LOG_FILE="$SCRIPT_DIR/streamlit.log"
echo "🗒️  Logging to $LOG_FILE"
nohup streamlit run dashboard/app.py \
    --server.port=$PORT \
    --server.address=$SERVER_IP \
    >> "$LOG_FILE" 2>&1 &

APP_PID=$!
echo "✅ Dashboard started in background (PID: $APP_PID)"
echo "📄 Tail logs with: tail -f $LOG_FILE"
echo "==============================================================="
