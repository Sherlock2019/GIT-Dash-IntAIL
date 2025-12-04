#!/usr/bin/env bash
# ==========================================================
# Quick Force Push Script
# Overwrites remote GitHub branch with local changes
# Usage: ./pushonly.sh
# ==========================================================

set -e

echo "🚀 Force pushing local repo to GitHub..."

BRANCH=$(git branch --show-current)

echo "📌 Current branch: $BRANCH"
echo "📦 Adding all changes..."
git add -A

echo "📝 Committing..."
git commit -m "overwrite remote" || echo "ℹ️ Nothing to commit."

echo "⬆️  Force pushing to origin/$BRANCH ..."
git push -f origin "$BRANCH"

echo "✅ Done! Remote has been overwritten with your local version."
