#!/usr/bin/env bash

# Exit immediately if a command exits with a non-zero status
set -e

# Navigate to the project root directory
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$SCRIPT_DIR"

echo "🚀 Starting AI Presentation Generation System..."

# Check if virtual environment exists, if not create it
if [ ! -d "venv" ]; then
    echo "📦 Virtual environment 'venv' not found. Creating one..."
    python3 -m venv venv
    echo "⚡ Installing dependencies from requirements.txt..."
    source venv/bin/activate
    pip install --upgrade pip
    pip install -r requirements.txt
else
    echo "✅ Activating virtual environment..."
    source venv/bin/activate
fi

# Run main application server
echo "🌐 Launching server via python main.py..."
exec python main.py "$@"
