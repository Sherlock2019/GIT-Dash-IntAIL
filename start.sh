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

echo "🧬=========================================================="
echo "       Starting Genestack-dash-INTAIL Dashboard"
echo "==========================================================🧬"
echo "Working directory: $(pwd)"
echo "Python version: $(python3 --version)"
echo ""

# Kill any existing Streamlit processes on the target port
echo "🔍 Checking for existing processes on port $PORT..."
EXISTING_PID=$(lsof -ti:$PORT 2>/dev/null || true)
if [ ! -z "$EXISTING_PID" ]; then
    echo "⚠️  Found existing process(es) on port $PORT: $EXISTING_PID"
    echo "🔪 Killing existing process(es)..."
    kill -9 $EXISTING_PID 2>/dev/null || true
    sleep 2
    echo "✅ Port $PORT is now free"
else
    echo "✅ Port $PORT is available"
fi

# Also kill any streamlit processes that might be running
STREAMLIT_PIDS=$(pgrep -f "streamlit run" 2>/dev/null || true)
if [ ! -z "$STREAMLIT_PIDS" ]; then
    echo "🔪 Killing existing Streamlit processes: $STREAMLIT_PIDS"
    kill -9 $STREAMLIT_PIDS 2>/dev/null || true
    sleep 1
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
echo "Checking for required files..."
echo "  version_inventory.py: $([ -f version_inventory.py ] && echo '✅' || echo '❌')"
echo "  openstack_repo_scanner.py: $([ -f openstack_repo_scanner.py ] && echo '✅' || echo '❌')"
echo "  dashboard/app.py: $([ -f dashboard/app.py ] && echo '✅' || echo '❌')"
echo ""

echo "🧠 Generating latest intelligence reports..."
python3 "$SCRIPT_DIR/drift/detect_drift.py" || true
python3 "$SCRIPT_DIR/heatmap/contributor_heatmap.py" || true

echo "📨 Sending notifications (Slack + Teams if configured)..."
python3 "$SCRIPT_DIR/notify/slack_notify.py" || true
python3 "$SCRIPT_DIR/notify/teams_notify.py" || true

echo ""
echo "🌐 Launching dashboard..."
echo "You can connect using:"
echo "  ▶ http://localhost:$PORT"
echo "  ▶ http://$SERVER_IP:$PORT"
echo ""
echo "================================================"
echo ""

# Run streamlit from the project root with relative path
streamlit run dashboard/app.py \
    --server.port=$PORT \
    --server.address=$SERVER_IP

echo "==============================================================="
