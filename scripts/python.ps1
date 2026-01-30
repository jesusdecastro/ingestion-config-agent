# Python operations for ODCS Agent
# Handles UV, venv, dependencies, testing, and code quality

. "$PSScriptRoot/lib/config.ps1"
. "$PSScriptRoot/lib/output.ps1"

$Config = Get-OdcsConfig

function Test-UvInstalled {
    Write-Step "Checking UV installation..."
    try {
        $uvVersion = & $Config.UvCmd --version 2>$null
        if ($LASTEXITCODE -eq 0) {
            Write-Success "UV installed: $uvVersion"
            return $true
        }
    } catch {}
    
    Write-ErrorMsg "UV not installed"
    Write-WarningMsg "Install UV: https://docs.astral.sh/uv/getting-started/installation/"
    Write-Host ""
    Write-Host "Quick install: irm https://astral.sh/uv/install.ps1 | iex" -ForegroundColor Cyan
    return $false
}

function Install-Uv {
    Write-Header "Installing UV Package Manager"
    
    Write-Step "Installing UV via PowerShell..."
    try {
        irm https://astral.sh/uv/install.ps1 | iex
        
        if ($LASTEXITCODE -eq 0) {
            Write-Success "UV installed successfully"
            Write-WarningMsg "Restart your terminal or run: refreshenv"
            return $true
        }
    } catch {
        Write-ErrorMsg "UV installation failed: $_"
    }
    
    return $false
}

function New-Venv {
    Write-Header "Creating Virtual Environment"
    
    if (-not (Test-UvInstalled)) {
        Write-ErrorMsg "UV not installed. Run: .\make.ps1 uv-install"
        return $false
    }
    
    Write-Step "Creating venv at $($Config.VenvPath)..."
    & $Config.UvCmd venv $Config.VenvPath
    
    if ($LASTEXITCODE -eq 0) {
        Write-Success "Virtual environment created"
        Write-Host ""
        Write-ColorOutput "Activate with:" "Cyan"
        Write-Host "  $($Config.VenvPath)\Scripts\Activate.ps1"
        return $true
    }
    
    Write-ErrorMsg "Failed to create virtual environment"
    return $false
}

function Show-VenvActivation {
    Write-Header "Virtual Environment Activation"
    
    if (Test-Path $Config.VenvPath) {
        Write-Success "Virtual environment exists"
        Write-Host ""
        Write-ColorOutput "Activate with:" "Cyan"
        Write-Host "  $($Config.VenvPath)\Scripts\Activate.ps1"
        Write-Host ""
        Write-ColorOutput "Or use UV directly:" "Cyan"
        Write-Host "  uv run python script.py"
    } else {
        Write-WarningMsg "Virtual environment not found"
        Write-Host "Create with: .\make.ps1 venv-create"
    }
}

function Install-PythonDependencies {
    Write-Header "Installing Python Dependencies"
    
    if (-not (Test-UvInstalled)) {
        Write-ErrorMsg "UV not installed. Run: .\make.ps1 uv-install"
        return $false
    }
    
    Write-Step "Installing dependencies with UV..."
    & $Config.UvCmd pip install -r requirements.txt
    
    if ($LASTEXITCODE -eq 0) {
        Write-Success "Dependencies installed"
        return $true
    }
    
    Write-ErrorMsg "Failed to install dependencies"
    return $false
}

function Sync-PythonDependencies {
    Write-Header "Syncing Dependencies"
    
    if (-not (Test-UvInstalled)) {
        Write-ErrorMsg "UV not installed. Run: .\make.ps1 uv-install"
        return $false
    }
    
    Write-Step "Syncing from pyproject.toml..."
    & $Config.UvCmd sync
    
    if ($LASTEXITCODE -eq 0) {
        Write-Success "Dependencies synced"
        return $true
    }
    
    Write-ErrorMsg "Failed to sync dependencies"
    return $false
}

function Add-PythonDependency {
    param([string]$Package)
    
    Write-Header "Adding Dependency"
    
    if (-not (Test-UvInstalled)) {
        Write-ErrorMsg "UV not installed. Run: .\make.ps1 uv-install"
        return $false
    }
    
    if (-not $Package) {
        Write-ErrorMsg "Package name required"
        Write-Host "Usage: .\make.ps1 add package-name"
        return $false
    }
    
    Write-Step "Adding $Package..."
    & $Config.UvCmd add $Package
    
    if ($LASTEXITCODE -eq 0) {
        Write-Success "Package $Package added"
        return $true
    }
    
    Write-ErrorMsg "Failed to add $Package"
    return $false
}

function Invoke-AllTests {
    Write-Header "Running All Tests"
    
    if (Test-UvInstalled) {
        & $Config.UvCmd run pytest
    } else {
        pytest
    }
    
    if ($LASTEXITCODE -eq 0) {
        Write-Success "All tests passed"
        return $true
    }
    
    Write-ErrorMsg "Some tests failed"
    return $false
}

function Invoke-UnitTests {
    Write-Header "Running Unit Tests"
    
    if (Test-UvInstalled) {
        & $Config.UvCmd run pytest backend/tests/unit
    } else {
        pytest backend/tests/unit
    }
    
    if ($LASTEXITCODE -eq 0) {
        Write-Success "Unit tests passed"
        return $true
    }
    
    Write-ErrorMsg "Some unit tests failed"
    return $false
}

function Invoke-IntegrationTests {
    Write-Header "Running Integration Tests"
    
    if (Test-UvInstalled) {
        & $Config.UvCmd run pytest backend/tests/integration
    } else {
        pytest backend/tests/integration
    }
    
    if ($LASTEXITCODE -eq 0) {
        Write-Success "Integration tests passed"
        return $true
    }
    
    Write-ErrorMsg "Some integration tests failed"
    return $false
}

function Invoke-TestCoverage {
    Write-Header "Running Tests with Coverage"
    
    if (Test-UvInstalled) {
        & $Config.UvCmd run pytest --cov=backend --cov-report=html --cov-report=term
    } else {
        pytest --cov=backend --cov-report=html --cov-report=term
    }
    
    if ($LASTEXITCODE -eq 0) {
        Write-Success "Coverage report generated"
        Write-Host ""
        Write-ColorOutput "View report: htmlcov/index.html" "Cyan"
        return $true
    }
    
    Write-ErrorMsg "Coverage generation failed"
    return $false
}

function Invoke-PythonLint {
    Write-Header "Running Code Quality Checks"
    
    $allPassed = $true
    
    # Black
    Write-Step "Checking formatting (Black)..."
    if (Test-UvInstalled) {
        & $Config.UvCmd run black --check backend
    } else {
        black --check backend
    }
    if ($LASTEXITCODE -ne 0) {
        Write-WarningMsg "Black formatting issues found"
        $allPassed = $false
    } else {
        Write-Success "Black check passed"
    }
    
    # isort
    Write-Step "Checking imports (isort)..."
    if (Test-UvInstalled) {
        & $Config.UvCmd run isort --check-only backend
    } else {
        isort --check-only backend
    }
    if ($LASTEXITCODE -ne 0) {
        Write-WarningMsg "isort issues found"
        $allPassed = $false
    } else {
        Write-Success "isort check passed"
    }
    
    # Flake8
    Write-Step "Running linter (flake8)..."
    if (Test-UvInstalled) {
        & $Config.UvCmd run flake8 backend
    } else {
        flake8 backend
    }
    if ($LASTEXITCODE -ne 0) {
        Write-WarningMsg "Flake8 issues found"
        $allPassed = $false
    } else {
        Write-Success "Flake8 check passed"
    }
    
    # Mypy
    Write-Step "Type checking (mypy)..."
    if (Test-UvInstalled) {
        & $Config.UvCmd run mypy backend
    } else {
        mypy backend
    }
    if ($LASTEXITCODE -ne 0) {
        Write-WarningMsg "Mypy issues found"
        $allPassed = $false
    } else {
        Write-Success "Mypy check passed"
    }
    
    Write-Host ""
    if ($allPassed) {
        Write-Success "All checks passed"
    } else {
        Write-WarningMsg "Some checks failed - run: .\make.ps1 format"
    }
    
    return $allPassed
}

function Invoke-PythonFormat {
    Write-Header "Auto-formatting Code"
    
    # Black
    Write-Step "Formatting with Black..."
    if (Test-UvInstalled) {
        & $Config.UvCmd run black backend
    } else {
        black backend
    }
    if ($LASTEXITCODE -eq 0) {
        Write-Success "Black formatting complete"
    }
    
    # isort
    Write-Step "Sorting imports with isort..."
    if (Test-UvInstalled) {
        & $Config.UvCmd run isort backend
    } else {
        isort backend
    }
    if ($LASTEXITCODE -eq 0) {
        Write-Success "Import sorting complete"
    }
    
    Write-Success "Code formatting complete"
}

function Invoke-PythonClean {
    Write-Header "Cleaning Python Artifacts"
    
    Write-Step "Removing cache files..."
    Get-ChildItem -Path . -Include __pycache__,*.pyc,*.pyo -Recurse -Force | 
        Remove-Item -Force -Recurse -ErrorAction SilentlyContinue
    Write-Success "Cache cleaned"
    
    Write-Step "Removing test artifacts..."
    Remove-Item -Path .pytest_cache -Recurse -Force -ErrorAction SilentlyContinue
    Remove-Item -Path .coverage -Force -ErrorAction SilentlyContinue
    Remove-Item -Path htmlcov -Recurse -Force -ErrorAction SilentlyContinue
    Write-Success "Test artifacts cleaned"
    
    Write-Step "Removing build artifacts..."
    Remove-Item -Path build -Recurse -Force -ErrorAction SilentlyContinue
    Remove-Item -Path dist -Recurse -Force -ErrorAction SilentlyContinue
    Remove-Item -Path *.egg-info -Recurse -Force -ErrorAction SilentlyContinue
    Write-Success "Build artifacts cleaned"
    
    Write-Step "Removing temp files..."
    Remove-Item -Path claude_test_*.json -Force -ErrorAction SilentlyContinue
    Write-Success "Temp files cleaned"
    
    Write-Success "Cleanup complete"
}

function Invoke-PythonSetup {
    Write-Header "Complete Python Setup"
    
    $success = $true
    
    # UV
    Write-Step "1/3 Checking UV..."
    if (-not (Test-UvInstalled)) {
        Write-WarningMsg "Installing UV..."
        if (-not (Install-Uv)) {
            $success = $false
        }
    }
    
    # Venv
    Write-Step "2/3 Checking venv..."
    if (-not (Test-Path $Config.VenvPath)) {
        Write-WarningMsg "Creating venv..."
        if (-not (New-Venv)) {
            $success = $false
        }
    } else {
        Write-Success "Venv exists"
    }
    
    # Dependencies
    Write-Step "3/3 Installing dependencies..."
    if (-not (Install-PythonDependencies)) {
        $success = $false
    }
    
    Write-Host ""
    if ($success) {
        Write-Success "Python setup complete"
    } else {
        Write-ErrorMsg "Setup encountered issues"
    }
    
    return $success
}
