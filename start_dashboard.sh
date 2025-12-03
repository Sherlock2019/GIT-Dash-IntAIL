#!/bin/bash
# Start script for the OpenStack Intelligence Dashboard
# This ensures the app runs from the correct directory

# Get the directory where this script is located
SCRIPT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"

# Change to the project root directory
cd "$SCRIPT_DIR"

echo "================================================"
echo "Starting OpenStack Intelligence Dashboard"
echo "================================================"
echo "Working directory: $(pwd)"
echo "Python version: $(python3 --version)"
echo ""
echo "Checking for required files..."
echo "  version_inventory.py: $([ -f version_inventory.py ] && echo '✅' || echo '❌')"
echo "  openstack_repo_scanner.py: $([ -f openstack_repo_scanner.py ] && echo '✅' || echo '❌')"
echo "  dashboard/app.py: $([ -f dashboard/app.py ] && echo '✅' || echo '❌')"
echo ""
echo "Starting Streamlit..."
echo "================================================"
echo ""

# Run streamlit from the project root
streamlit run dashboard/app.py
