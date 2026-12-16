#!/bin/bash
# Repo Radar MCP Setup Script for macOS/Linux
# Usage: ./setup.sh

set -e

echo "=== Repo Radar MCP Setup ==="
echo ""

# Get script directory
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$SCRIPT_DIR"

# Check Python version
echo "[1/4] Checking Python..."
if command -v python3 &> /dev/null; then
    PYTHON_CMD="python3"
elif command -v python &> /dev/null; then
    PYTHON_CMD="python"
else
    echo "Error: Python not found. Please install Python 3.10+"
    exit 1
fi

PYTHON_VERSION=$($PYTHON_CMD --version 2>&1 | grep -oE '[0-9]+\.[0-9]+')
MAJOR=$(echo $PYTHON_VERSION | cut -d. -f1)
MINOR=$(echo $PYTHON_VERSION | cut -d. -f2)

if [ "$MAJOR" -lt 3 ] || ([ "$MAJOR" -eq 3 ] && [ "$MINOR" -lt 10 ]); then
    echo "Error: Python 3.10+ required, found Python $PYTHON_VERSION"
    exit 1
fi
echo "  Found Python $PYTHON_VERSION"

# Create virtual environment
echo "[2/4] Creating virtual environment..."
if [ -d ".venv" ]; then
    echo "  Virtual environment already exists"
else
    $PYTHON_CMD -m venv .venv
    echo "  Created .venv"
fi

# Activate and install dependencies
echo "[3/4] Installing dependencies..."
source .venv/bin/activate
pip install -e . --quiet
echo "  Dependencies installed"

# Setup .env file
echo "[4/4] Setting up environment..."
if [ ! -f ".env" ]; then
    if [ -f ".env.example" ]; then
        cp .env.example .env
        echo "  Created .env from .env.example"
        echo ""
        echo "  IMPORTANT: Edit .env and add your GITHUB_TOKEN"
        echo "  Get one at: https://github.com/settings/tokens"
    fi
else
    echo "  .env already exists"
fi

echo ""
echo "=== Setup Complete ==="
echo ""
echo "Next steps:"
echo "1. Edit mcp/.env and set your GITHUB_TOKEN"
echo "2. Copy the MCP config from mcp/mcp.json.example to your Kiro settings"
echo "3. Restart Kiro to load the MCP server"
echo ""
