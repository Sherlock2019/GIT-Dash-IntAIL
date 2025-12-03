#!/usr/bin/env bash
set -e

echo "🧬=========================================================="
# echo "       Starting Git-Dash-IntAIL Dashboard"
echo "       Starting Genestack-dash-INTAIL Dashboard"
echo "==========================================================🧬"

ROOT="$(cd "$(dirname "$0")" && pwd)"
INTEL="$ROOT"
PORT=${PORT:-8600}
SERVER_IP=${SERVER_IP:-"0.0.0.0"}

# Ensure virtual environment exists
if [ ! -d "$INTEL/.venv" ]; then
    echo "📦 Creating virtual environment..."
    python3 -m venv "$INTEL/.venv"
fi

echo "📦 Activating virtual environment..."
source "$INTEL/.venv/bin/activate"

echo "📥 Installing dependencies..."
pip install --upgrade pip -q
pip install -q -r "$INTEL/requirements.txt"

echo "🧠 Generating latest intelligence reports..."
python3 "$INTEL/drift/detect_drift.py" || true
python3 "$INTEL/heatmap/contributor_heatmap.py" || true

echo "📨 Sending notifications (Slack + Teams if configured)..."
python3 "$INTEL/notify/slack_notify.py" || true
python3 "$INTEL/notify/teams_notify.py" || true

echo ""
echo "🌐 Launching dashboard..."
echo "You can connect using:"
echo "  ▶ http://localhost:$PORT"
echo "  ▶ http://$SERVER_IP:$PORT"
echo ""

# Change to project root directory before running streamlit
cd "$INTEL"

streamlit run "$INTEL/dashboard/app.py" \
    --server.port=$PORT \
    --server.address=0.0.0.0

echo "==============================================================="
