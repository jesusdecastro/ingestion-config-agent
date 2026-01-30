#!/usr/bin/env pwsh
<#
.SYNOPSIS
    Start ODCS React IDE (all services)

.DESCRIPTION
    Starts Python agent bridge, Node.js API, and React frontend in separate terminals.
    Loads configuration from .env file.

.EXAMPLE
    .\start-react-ide.ps1
#>

$ErrorActionPreference = "Stop"

# Refresh PATH from system environment
$env:Path = [System.Environment]::GetEnvironmentVariable("Path","Machine") + ";" + [System.Environment]::GetEnvironmentVariable("Path","User")

# Load .env file
function Load-EnvFile {
    param([string]$EnvPath = ".env")
    
    if (-not (Test-Path $EnvPath)) {
        Write-ErrorMsg ".env file not found at $EnvPath"
        Write-Info "Copy .env.example to .env and update with your settings"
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

function Write-ErrorMsg {
    param([string]$Message)
    Write-Host "[ERROR] $Message" -ForegroundColor Red
}

function Write-Info {
    param([string]$Message)
    Write-Host "[INFO] $Message" -ForegroundColor Yellow
}

function Stop-OldProcesses {
    Write-Header "Cleaning Up Old Processes"
    
    # Stop Python bridge (uvicorn on port 8000)
    $pythonProcs = Get-NetTCPConnection -LocalPort 8000 -ErrorAction SilentlyContinue | 
        Select-Object -ExpandProperty OwningProcess -Unique
    
    if ($pythonProcs) {
        foreach ($procId in $pythonProcs) {
            try {
                $proc = Get-Process -Id $procId -ErrorAction SilentlyContinue
                if ($proc) {
                    Write-Info "Stopping Python bridge (PID: $procId)"
                    Stop-Process -Id $procId -Force
                }
            } catch {
                # Process already stopped
            }
        }
    }
    
    # Stop Node API (port 3000)
    $nodeProcs = Get-NetTCPConnection -LocalPort 3000 -ErrorAction SilentlyContinue | 
        Select-Object -ExpandProperty OwningProcess -Unique
    
    if ($nodeProcs) {
        foreach ($procId in $nodeProcs) {
            try {
                $proc = Get-Process -Id $procId -ErrorAction SilentlyContinue
                if ($proc) {
                    Write-Info "Stopping Node API (PID: $procId)"
                    Stop-Process -Id $procId -Force
                }
            } catch {
                # Process already stopped
            }
        }
    }
    
    # Stop React frontend (port 5173)
    $reactProcs = Get-NetTCPConnection -LocalPort 5173 -ErrorAction SilentlyContinue | 
        Select-Object -ExpandProperty OwningProcess -Unique
    
    if ($reactProcs) {
        foreach ($procId in $reactProcs) {
            try {
                $proc = Get-Process -Id $procId -ErrorAction SilentlyContinue
                if ($proc) {
                    Write-Info "Stopping React frontend (PID: $procId)"
                    Stop-Process -Id $procId -Force
                }
            } catch {
                # Process already stopped
            }
        }
    }
    
    # Wait a moment for ports to be released
    if ($pythonProcs -or $nodeProcs -or $reactProcs) {
        Write-Info "Waiting for ports to be released..."
        Start-Sleep -Seconds 2
        Write-Success "Old processes cleaned up"
    } else {
        Write-Success "No old processes found"
    }
}

# Clean up old processes first
Stop-OldProcesses

# Load environment configuration
Load-EnvFile

# Check AWS credentials BEFORE starting services
Write-Header "Checking AWS Credentials"

$awsProfile = $env:AWS_PROFILE
$awsSsoProfile = $env:AWS_SSO_PROFILE

if (-not $awsProfile) {
    $awsProfile = "tribu-aws"
}

if (-not $awsSsoProfile) {
    $awsSsoProfile = "GR_Data"
}

try {
    $identity = aws sts get-caller-identity --profile $awsProfile 2>&1 | Out-String
    if ($LASTEXITCODE -eq 0) {
        Write-Success "AWS credentials valid (profile: $awsProfile)"
        $identityJson = $identity | ConvertFrom-Json
        Write-Info "Account: $($identityJson.Account)"
        Write-Info "User: $($identityJson.Arn)"
    } else {
        Write-ErrorMsg "AWS credentials invalid or expired"
        Write-Info "Attempting AWS SSO login for profile: $awsSsoProfile..."
        
        aws sso login --profile $awsSsoProfile
        
        if ($LASTEXITCODE -eq 0) {
            Write-Success "AWS SSO login successful"
            
            # Verify credentials again
            $identity = aws sts get-caller-identity --profile $awsProfile 2>&1 | Out-String
            if ($LASTEXITCODE -ne 0) {
                Write-ErrorMsg "AWS credentials still invalid after login"
                Write-Info "The Python agent will not be able to connect to Bedrock"
                Write-Host ""
                $continue = Read-Host "Continue anyway? (y/n)"
                if ($continue -ne "y") {
                    exit 1
                }
            }
        } else {
            Write-ErrorMsg "AWS SSO login failed"
            Write-Info "The Python agent will not be able to connect to Bedrock"
            Write-Host ""
            $continue = Read-Host "Continue anyway? (y/n)"
            if ($continue -ne "y") {
                exit 1
            }
        }
    }
} catch {
    Write-ErrorMsg "Could not check AWS credentials: $_"
    Write-Info "Make sure AWS CLI is installed and configured"
    Write-Host ""
    $continue = Read-Host "Continue anyway? (y/n)"
    if ($continue -ne "y") {
        exit 1
    }
}

# Check prerequisites
Write-Header "Checking Prerequisites"

# Check pnpm
if (-not (Get-Command pnpm -ErrorAction SilentlyContinue)) {
    Write-ErrorMsg "pnpm not found. Install with: npm install -g pnpm"
    exit 1
}
Write-Success "pnpm found"

# Check Python
if (-not (Get-Command python -ErrorAction SilentlyContinue)) {
    Write-ErrorMsg "Python not found"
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

if (-not (Test-Path "apps/web/.env")) {
    Write-Info "Creating apps/web/.env from example..."
    if (Test-Path "apps/web/.env.example") {
        Copy-Item "apps/web/.env.example" "apps/web/.env"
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
