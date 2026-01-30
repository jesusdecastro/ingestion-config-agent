# Web operations for ODCS Agent
# Handles pnpm, React frontend, Node.js API, and Python bridge

. "$PSScriptRoot/lib/config.ps1"
. "$PSScriptRoot/lib/output.ps1"

$Config = Get-OdcsConfig

function Test-PnpmInstalled {
    Write-Step "Checking pnpm installation..."
    try {
        $pnpmVersion = & $Config.PnpmCmd --version 2>$null
        if ($LASTEXITCODE -eq 0) {
            Write-Success "pnpm installed: $pnpmVersion"
            return $true
        }
    } catch {}
    
    Write-ErrorMsg "pnpm not installed"
    Write-WarningMsg "Install pnpm: npm install -g pnpm"
    return $false
}

function Install-WebDependencies {
    Write-Header "Installing Node.js Dependencies"
    
    if (-not (Test-PnpmInstalled)) {
        return $false
    }
    
    Write-Step "Installing with pnpm..."
    & $Config.PnpmCmd install
    
    if ($LASTEXITCODE -eq 0) {
        Write-Success "Dependencies installed"
        return $true
    }
    
    Write-ErrorMsg "Failed to install dependencies"
    return $false
}

function Start-WebDev {
    Write-Header "Starting React Web App"
    
    if (-not (Test-PnpmInstalled)) {
        return $false
    }
    
    Write-Step "Starting Vite dev server..."
    Write-Host "  URL: http://localhost:$($Config.WebPort)"
    Write-Host ""
    Write-ColorOutput "Press Ctrl+C to stop" "Yellow"
    Write-Host ""
    
    & $Config.PnpmCmd --filter web dev
}

function Start-ApiDev {
    Write-Header "Starting Node.js API Server"
    
    # Load AWS environment
    . "$PSScriptRoot/aws.ps1"
    Set-AwsEnvironment
    
    if (-not (Test-PnpmInstalled)) {
        return $false
    }
    
    Write-Step "Starting Fastify API..."
    Write-Host "  URL: http://localhost:$($Config.ApiPort)"
    Write-Host "  Health: http://localhost:$($Config.ApiPort)/health"
    Write-Host ""
    Write-ColorOutput "Press Ctrl+C to stop" "Yellow"
    Write-Host ""
    
    $env:PORT = $Config.ApiPort
    & $Config.PnpmCmd --filter api dev
}

function Start-PythonBridge {
    Write-Header "Starting Python Bridge"
    
    # Load AWS environment
    . "$PSScriptRoot/aws.ps1"
    Set-AwsEnvironment
    
    Write-Step "Starting FastAPI bridge..."
    Write-Host "  URL: http://localhost:$($Config.PythonBridgePort)"
    Write-Host "  Health: http://localhost:$($Config.PythonBridgePort)/health"
    Write-Host ""
    Write-ColorOutput "Press Ctrl+C to stop" "Yellow"
    Write-Host ""
    
    . "$PSScriptRoot/python.ps1"
    if (Test-UvInstalled) {
        & $Config.UvCmd run python apps/api/python_bridge.py
    } else {
        & $Config.PythonCmd apps/api/python_bridge.py
    }
}

function Invoke-WebBuild {
    Write-Header "Building React Web App"
    
    if (-not (Test-PnpmInstalled)) {
        return $false
    }
    
    Write-Step "Building production bundle..."
    & $Config.PnpmCmd build
    
    if ($LASTEXITCODE -eq 0) {
        Write-Success "Build complete"
        Write-Host ""
        Write-ColorOutput "Output:" "Cyan"
        Write-Host "  Web:  apps/web/dist"
        Write-Host "  API:  apps/api/dist"
        return $true
    }
    
    Write-ErrorMsg "Build failed"
    return $false
}

function Invoke-WebLint {
    Write-Header "Linting Frontend Code"
    
    if (-not (Test-PnpmInstalled)) {
        return $false
    }
    
    Write-Step "Running Biome linter..."
    Set-Location "apps/web"
    & $Config.PnpmCmd lint
    $result = $LASTEXITCODE
    Set-Location "../.."
    
    if ($result -eq 0) {
        Write-Success "Linting passed"
        return $true
    }
    
    Write-WarningMsg "Linting found issues"
    return $false
}

function Invoke-WebFormat {
    Write-Header "Formatting Frontend Code"
    
    if (-not (Test-PnpmInstalled)) {
        return $false
    }
    
    Write-Step "Running Biome formatter..."
    Set-Location "apps/web"
    & $Config.PnpmCmd format
    $result = $LASTEXITCODE
    Set-Location "../.."
    
    if ($result -eq 0) {
        Write-Success "Formatting complete"
        return $true
    }
    
    Write-ErrorMsg "Formatting failed"
    return $false
}

function Invoke-WebCheck {
    Write-Header "Checking Frontend Code"
    
    if (-not (Test-PnpmInstalled)) {
        return $false
    }
    
    Write-Step "Running Biome check with auto-fix..."
    Set-Location "apps/web"
    & $Config.PnpmCmd check:fix
    $result = $LASTEXITCODE
    Set-Location "../.."
    
    if ($result -eq 0) {
        Write-Success "Check complete"
        return $true
    }
    
    Write-WarningMsg "Check found issues that couldn't be auto-fixed"
    return $false
}

function Invoke-WebClean {
    Write-Header "Cleaning Node.js Artifacts"
    
    Write-Step "Removing node_modules..."
    Remove-Item -Path "node_modules" -Recurse -Force -ErrorAction SilentlyContinue
    Remove-Item -Path "apps/web/node_modules" -Recurse -Force -ErrorAction SilentlyContinue
    Remove-Item -Path "apps/api/node_modules" -Recurse -Force -ErrorAction SilentlyContinue
    Remove-Item -Path "packages/shared/node_modules" -Recurse -Force -ErrorAction SilentlyContinue
    Write-Success "node_modules cleaned"
    
    Write-Step "Removing build artifacts..."
    Remove-Item -Path "apps/web/dist" -Recurse -Force -ErrorAction SilentlyContinue
    Remove-Item -Path "apps/api/dist" -Recurse -Force -ErrorAction SilentlyContinue
    Write-Success "Build artifacts cleaned"
    
    Write-Success "Web cleanup complete"
}
