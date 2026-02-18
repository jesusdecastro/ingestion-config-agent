# Server startup orchestration for ODCS Agent
# Starts Python bridge, Node.js API, and React frontend

. "$PSScriptRoot/lib/config.ps1"
. "$PSScriptRoot/lib/output.ps1"
. "$PSScriptRoot/aws.ps1"
. "$PSScriptRoot/python.ps1"
. "$PSScriptRoot/web.ps1"

$Config = Get-OdcsConfig

function Start-FullStack {
    Write-Header "Starting Full Stack Application"
    Set-AwsEnvironment
    
    # Kill existing processes on ports
    Write-Step "Checking for existing processes..."
    $portsToCheck = @(
        @{Port = $Config.PythonBridgePort; Name = "Python Bridge"},
        @{Port = $Config.ApiPort; Name = "API Server"},
        @{Port = $Config.WebPort; Name = "Web App"}
    )
    
    foreach ($portInfo in $portsToCheck) {
        $port = $portInfo.Port
        $name = $portInfo.Name
        
        try {
            $connection = Get-NetTCPConnection -LocalPort $port -ErrorAction SilentlyContinue
            if ($connection) {
                $processId = $connection.OwningProcess
                Write-WarningMsg "Found existing $name process on port $port (PID: $processId)"
                Write-Step "Stopping process..."
                Stop-Process -Id $processId -Force -ErrorAction SilentlyContinue
                Start-Sleep -Milliseconds 500
                Write-Success "Stopped existing $name process"
            }
        } catch {
            # Port not in use, continue
        }
    }
    
    # Check AWS credentials first
    Write-Step "Verifying AWS credentials..."
    if (-not (Test-AwsCredentials)) {
        Write-WarningMsg "AWS credentials not found or expired"
        Write-Step "Attempting AWS SSO login..."
        
        if (-not (Invoke-AwsSsoLogin)) {
            Write-ErrorMsg "AWS SSO login failed"
            Write-WarningMsg "The Python agent will not be able to connect to Bedrock"
            Write-Host ""
            $continue = Read-Host "Continue anyway? (y/n)"
            if ($continue -ne "y") {
                return $false
            }
        }
    }
    
    Write-Success "AWS credentials verified"
    
    # Check prerequisites
    Write-Step "Checking prerequisites..."
    if (-not (Test-PnpmInstalled)) {
        Write-ErrorMsg "pnpm not installed"
        return $false
    }
    
    Write-Step "Starting all services in separate terminals..."
    Write-Host "  Python Bridge: http://localhost:$($Config.PythonBridgePort)"
    Write-Host "  API Server:    http://localhost:$($Config.ApiPort)"
    Write-Host "  Web App:       http://localhost:$($Config.WebPort)"
    Write-Host ""
    Write-ColorOutput "Services will start in 3 separate terminal windows" "Yellow"
    Write-Host ""
    
    $currentPath = Get-Location
    
    # Refresh PATH for subprocesses
    $env:Path = [System.Environment]::GetEnvironmentVariable("Path","Machine") + ";" + [System.Environment]::GetEnvironmentVariable("Path","User")
    
    # Start Python bridge in new terminal
    Write-Step "1/3 Starting Python bridge..."
    Start-Process powershell -ArgumentList "-NoExit", "-Command", @"
`$env:AWS_PROFILE = '$($Config.AwsProfile)'
`$env:AWS_REGION = '$($Config.AwsRegion)'
`$env:AWS_DEFAULT_REGION = '$($Config.AwsRegion)'
cd '$currentPath'
Write-Host 'Activating Python virtual environment...' -ForegroundColor Cyan
.\.venv\Scripts\Activate.ps1
Write-Host 'Starting Python bridge on port 8000...' -ForegroundColor Green
python apps/api/python_bridge.py
"@
    Start-Sleep -Seconds 3
    Write-Success "Python bridge started in new terminal"
    
    # Start API server in new terminal
    Write-Step "2/3 Starting API server..."
    Start-Process powershell -ArgumentList "-NoExit", "-Command", @"
`$env:PORT = '$($Config.ApiPort)'
cd '$currentPath'
Write-Host 'Starting Node.js API server on port $($Config.ApiPort)...' -ForegroundColor Green
npm --prefix apps/api run dev
"@
    Start-Sleep -Seconds 3
    Write-Success "API server started in new terminal"
    
    # Start web app in new terminal
    Write-Step "3/3 Starting React frontend..."
    Start-Process powershell -ArgumentList "-NoExit", "-Command", @"
cd '$currentPath'
Write-Host 'Starting React frontend on port $($Config.WebPort)...' -ForegroundColor Green
npm --prefix apps/web run dev
"@
    Start-Sleep -Seconds 2
    Write-Success "React frontend started in new terminal"
    
    Write-Host ""
    Write-Success "All services started successfully!"
    Write-Host ""
    Write-ColorOutput "Access the application at: http://localhost:$($Config.WebPort)" "Cyan"
    Write-Host ""
    Write-ColorOutput "Services are running in separate terminal windows:" "Yellow"
    Write-Host "  - Python Bridge: http://localhost:$($Config.PythonBridgePort)"
    Write-Host "  - Node.js API: http://localhost:$($Config.ApiPort)"
    Write-Host "  - React Frontend: http://localhost:$($Config.WebPort)"
    Write-Host ""
    Write-ColorOutput "To stop all services, close the individual terminal windows" "Yellow"
    Write-Host ""
}
