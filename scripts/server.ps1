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
    
    Write-Step "Starting all services..."
    Write-Host "  Python Bridge: http://localhost:$($Config.PythonBridgePort)"
    Write-Host "  API Server:    http://localhost:$($Config.ApiPort)"
    Write-Host "  Web App:       http://localhost:$($Config.WebPort)"
    Write-Host ""
    Write-ColorOutput "This will start 3 processes. Press Ctrl+C to stop all." "Yellow"
    Write-Host ""
    
    # Start Python bridge in background
    Write-Step "1/3 Starting Python bridge..."
    $pythonJob = Start-Job -ScriptBlock {
        param($awsProfile, $awsRegion, $port)
        $env:AWS_PROFILE = $awsProfile
        $env:AWS_REGION = $awsRegion
        $env:AWS_DEFAULT_REGION = $awsRegion
        
        if (Get-Command uv -ErrorAction SilentlyContinue) {
            & uv run python apps/api/python_bridge.py
        } else {
            & python apps/api/python_bridge.py
        }
    } -ArgumentList $Config.AwsProfile, $Config.AwsRegion, $Config.PythonBridgePort
    
    Start-Sleep -Seconds 3
    Write-Success "Python bridge started (Job ID: $($pythonJob.Id))"
    
    # Start API server in background
    Write-Step "2/3 Starting API server..."
    $apiJob = Start-Job -ScriptBlock {
        param($port)
        $env:PORT = $port
        & pnpm --filter api dev
    } -ArgumentList $Config.ApiPort
    
    Start-Sleep -Seconds 3
    Write-Success "API server started (Job ID: $($apiJob.Id))"
    
    # Start web app in foreground
    Write-Step "3/3 Starting web app..."
    Write-Success "All services running!"
    Write-Host ""
    Write-ColorOutput "Open browser: http://localhost:$($Config.WebPort)" "Cyan"
    Write-Host ""
    
    try {
        & $Config.PnpmCmd --filter web dev
    } finally {
        Write-Host ""
        Write-Step "Stopping background services..."
        Stop-Job -Job $pythonJob, $apiJob -ErrorAction SilentlyContinue
        Remove-Job -Job $pythonJob, $apiJob -ErrorAction SilentlyContinue
        Write-Success "All services stopped"
    }
}
