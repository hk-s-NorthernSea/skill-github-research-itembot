# Repo Radar MCP Setup Script for Windows
# Usage: .\setup.ps1

$ErrorActionPreference = "Stop"

Write-Host "=== Repo Radar MCP Setup ===" -ForegroundColor Cyan
Write-Host ""

# Check Python version
Write-Host "[1/4] Checking Python..." -ForegroundColor Yellow
try {
    $pythonVersion = python --version 2>&1
    if ($pythonVersion -match "Python (\d+)\.(\d+)") {
        $major = [int]$Matches[1]
        $minor = [int]$Matches[2]
        if ($major -lt 3 -or ($major -eq 3 -and $minor -lt 10)) {
            Write-Host "Error: Python 3.10+ required, found $pythonVersion" -ForegroundColor Red
            exit 1
        }
        Write-Host "  Found $pythonVersion" -ForegroundColor Green
    }
} catch {
    Write-Host "Error: Python not found. Please install Python 3.10+" -ForegroundColor Red
    exit 1
}

# Create virtual environment
Write-Host "[2/4] Creating virtual environment..." -ForegroundColor Yellow
$venvPath = Join-Path $PSScriptRoot ".venv"
if (Test-Path $venvPath) {
    Write-Host "  Virtual environment already exists" -ForegroundColor Green
} else {
    python -m venv $venvPath
    Write-Host "  Created .venv" -ForegroundColor Green
}

# Activate and install dependencies
Write-Host "[3/4] Installing dependencies..." -ForegroundColor Yellow
$activateScript = Join-Path $venvPath "Scripts\Activate.ps1"
& $activateScript
pip install -e . --quiet
Write-Host "  Dependencies installed" -ForegroundColor Green

# Setup .env file
Write-Host "[4/4] Setting up environment..." -ForegroundColor Yellow
$envFile = Join-Path $PSScriptRoot ".env"
$envExample = Join-Path $PSScriptRoot ".env.example"
if (-not (Test-Path $envFile)) {
    if (Test-Path $envExample) {
        Copy-Item $envExample $envFile
        Write-Host "  Created .env from .env.example" -ForegroundColor Green
        Write-Host ""
        Write-Host "  IMPORTANT: Edit .env and add your GITHUB_TOKEN" -ForegroundColor Yellow
        Write-Host "  Get one at: https://github.com/settings/tokens" -ForegroundColor Yellow
    }
} else {
    Write-Host "  .env already exists" -ForegroundColor Green
}

Write-Host ""
Write-Host "=== Setup Complete ===" -ForegroundColor Cyan
Write-Host ""
Write-Host "Next steps:" -ForegroundColor White
Write-Host "1. Edit mcp/.env and set your GITHUB_TOKEN" -ForegroundColor White
Write-Host "2. Copy the MCP config from mcp/mcp.json.example to your Kiro settings" -ForegroundColor White
Write-Host "3. Restart Kiro to load the MCP server" -ForegroundColor White
Write-Host ""
