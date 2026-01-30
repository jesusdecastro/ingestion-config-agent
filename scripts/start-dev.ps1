#!/usr/bin/env pwsh
<#
.SYNOPSIS
    Start ODCS services for local development (simplified)

.DESCRIPTION
    Starts Python bridge, Node.js API, and React frontend without AWS checks.
    Use this for local development and testing.

.EXAMPLE
    .\start-dev.ps1
#>

$ErrorActionPreference = "Stop"

# Refresh PATH from system environment
$env:Path = [System.Environment]::GetEnvironmentVariable("Path","Machine") + ";" + [System.Environment]::GetEnvironmentVariable("Path","User")

# Load .env file
function Load-EnvFile {
    param([string]$EnvPath = ".env")
    
    if (-not (Test-Path $EnvPath)) {
        Write-Host "[ERROR] .env file not found at $EnvPath" -ForegroundColor Red
        Write-Host "[INFO] Copy .env.example to .env and update with your settings" -ForegroundColor Yellow
        exit 1
    }
    
    Get-Content $EnvPath | ForEach-Object {
        $line = $_.Trim()
        if ($line -and -not $line.StartsWith("#")) {
            $key, $value = $line -split "=", 2
            if ($key -and $value) {
                [System.Environment]::SetEnvironmentVariable($key.Trim(), $value.Trim())
            }
        }
    }
}

function Write-Header {
    param([string]$Message)
    Write-Host "`n=== $Message ===" -ForegroundColor Cyan
}

function Write-Success {
    param([string]$Message)
    Write-Host "[OK] $Message" -ForegroundColor Green
}

function Write-Info {
    param([string]$Message)
    Write-Host "[INFO] $Message" -ForegroundColor Yellow
}

# Load environment configuration
Load-EnvFile

# Check prerequisites
Write-Header "Checking Prerequisites"

# Check pnpm
if (-not (Get-Command pnpm -ErrorAction SilentlyContinue)) {
    Write-Host "[ERROR] pnpm not found. Install with: npm install -g pnpm" -ForegroundColor Red
    exit 1
}
Write-Success "pnpm found"

# Check Python
if (-not (Get-Command python -ErrorAction SilentlyContinue)) {
    Write-Host "[ERROR] Python not found" -ForegroundColor Red
    exit 1
}
Write-Success "Python found"

# Check UV
if (-not (Get-Command uv -ErrorAction SilentlyContinue)) {
    Write-Info "UV not found, will use python directly"
    $useUv = $false
} else {
    Write-Success "UV found"
    $useUv = $true
}

# Check if dependencies are installed
Write-Header "Checking Dependencies"

if (-not (Test-Path "node_modules")) {
    Write-Info "Installing Node.js dependencies..."
    pnpm install
} else {
    Write-Success "Node.js dependencies installed"
}

# Create .env files if they don't exist
Write-Header "Setting up Environment"

if (-not (Test-Path "apps/api/.env")) {
    Write-Info "Creating apps/api/.env from example..."
    if (Test-Path "apps/api/.env.example") {
        Copy-Item "apps/api/.env.example" "apps/api/.env"
    }
}

if (-not (Test-Path "apps/web/.env.local")) {
    Write-Info "Creating apps/web/.env.local from example..."
    if (Test-Path "apps/web/.env.example") {
        Copy-Item "apps/web/.env.example" "apps/web/.env.local"
    }
}

Write-Success "Environment configured"

# Start services
Write-Header "Starting Services"

$pythonBridgeHost = $env:PYTHON_BRIDGE_HOST
$pythonBridgePort = $env:PYTHON_BRIDGE_PORT
$apiHost = $env:API_HOST
$apiPort = $env:API_PORT
$webHost = $env:WEB_HOST
$webPort = $env:WEB_PORT

Write-Info "Starting Python Agent Bridge on http://${pythonBridgeHost}:${pythonBridgePort}"
Write-Info "Starting Node.js API on http://${apiHost}:${apiPort}"
Write-Info "Starting React Frontend on http://${webHost}:${webPort}"
Write-Host ""
Write-Info "Services will start in separate terminals"
Write-Host ""

$currentPath = Get-Location

# Start Python bridge
Write-Info "1/3 Starting Python bridge..."
if ($useUv) {
    Start-Process powershell -ArgumentList "-NoExit", "-Command", "cd '$currentPath'; uv run --native-tls python apps/api/python_bridge.py"
} else {
    Start-Process powershell -ArgumentList "-NoExit", "-Command", "cd '$currentPath'; python apps/api/python_bridge.py"
}
Start-Sleep -Seconds 5
Write-Success "Python bridge started"

# Start Node.js API
Write-Info "2/3 Starting Node.js API..."
Start-Process powershell -ArgumentList "-NoExit", "-Command", "cd '$currentPath'; pnpm --filter api dev"
Start-Sleep -Seconds 5
Write-Success "Node.js API started"

# Start React frontend
Write-Info "3/3 Starting React frontend..."
Start-Process powershell -ArgumentList "-NoExit", "-Command", "cd '$currentPath'; pnpm --filter web dev"
Start-Sleep -Seconds 3
Write-Success "React frontend started"

Write-Host ""
Write-Success "All services started successfully!"
Write-Host ""
Write-Info "Access the application at: http://${webHost}:${webPort}"
Write-Host ""
Write-Info "Services are running in separate terminal windows:"
Write-Info "  - Python Bridge: http://${pythonBridgeHost}:${pythonBridgePort}"
Write-Info "  - Node.js API: http://${apiHost}:${apiPort}"
Write-Info "  - React Frontend: http://${webHost}:${webPort}"
Write-Host ""
Write-Info "To stop all services, close the individual terminal windows"
Write-Host ""
