# ODCS Agent Make System
# Unified command interface for development, testing, and deployment
# See docs/development/make-system.md for documentation

param(
    [Parameter(Position=0)]
    [string]$Command = "help",
    
    [Parameter(Position=1, ValueFromRemainingArguments=$true)]
    [string[]]$Args
)

# Load modules
. "$PSScriptRoot/scripts/lib/config.ps1"
. "$PSScriptRoot/scripts/lib/output.ps1"
. "$PSScriptRoot/scripts/aws.ps1"
. "$PSScriptRoot/scripts/python.ps1"
. "$PSScriptRoot/scripts/web.ps1"
. "$PSScriptRoot/scripts/server.ps1"

# Get configuration
$Config = Get-OdcsConfig

function Show-Help {
    Write-Header "ODCS Agent Development Commands"
    Write-Host ""
    Write-Host "Server Commands:" -ForegroundColor Yellow
    Write-Host "  server             Start full stack (Python + API + Web) with auto AWS login"
    Write-Host ""
    Write-Host "AWS Commands:" -ForegroundColor Yellow
    Write-Host "  aws-check          Check AWS CLI installation and configuration"
    Write-Host "  aws-login          Login to AWS using SSO"
    Write-Host "  aws-whoami         Show current AWS identity"
    Write-Host "  aws-test-bedrock   Test Bedrock access in $($Config.AwsRegion)"
    Write-Host "  aws-test-claude    Test Claude Sonnet 4.5 model"
    Write-Host ""
    Write-Host "Python Commands:" -ForegroundColor Yellow
    Write-Host "  setup              Complete Python environment setup"
    Write-Host "  install            Install Python dependencies"
    Write-Host "  sync               Sync dependencies with uv.lock"
    Write-Host "  add <package>      Add a new Python dependency"
    Write-Host "  test               Run all tests"
    Write-Host "  test-unit          Run unit tests only"
    Write-Host "  test-integration   Run integration tests only"
    Write-Host "  test-coverage      Run tests with coverage report"
    Write-Host "  lint               Run code quality checks"
    Write-Host "  format             Auto-format Python code"
    Write-Host "  reingest-kb        Reingest knowledge base into FAISS"
    Write-Host "  clean              Clean temporary files"
    Write-Host ""
    Write-Host "Web Commands:" -ForegroundColor Yellow
    Write-Host "  web-install        Install Node.js dependencies"
    Write-Host "  web-dev            Start React web app (frontend only)"
    Write-Host "  web-build          Build for production"
    Write-Host "  web-lint           Lint frontend code"
    Write-Host "  web-format         Format frontend code"
    Write-Host "  web-check          Check and fix frontend code"
    Write-Host "  api-dev            Start Node.js API (backend only)"
    Write-Host "  python-bridge      Start Python bridge (agent only)"
    Write-Host "  web-clean          Clean Node.js artifacts"
    Write-Host ""
    Write-Host "UV Commands:" -ForegroundColor Yellow
    Write-Host "  uv-check           Check UV installation"
    Write-Host "  uv-install         Install UV package manager"
    Write-Host "  venv-create        Create virtual environment"
    Write-Host "  venv-activate      Show venv activation command"
    Write-Host ""
    Write-Host "Configuration:" -ForegroundColor Yellow
    Write-Host "  AWS Profile:       $($Config.AwsProfile)"
    Write-Host "  AWS SSO Profile:   $($Config.AwsSsoProfile)"
    Write-Host "  AWS Region:        $($Config.AwsRegion)"
    Write-Host "  Claude Model:      $($Config.ClaudeModel)"
    Write-Host "  Web Port:          $($Config.WebPort)"
    Write-Host "  API Port:          $($Config.ApiPort)"
    Write-Host "  Python Bridge:     $($Config.PythonBridgePort)"
    Write-Host ""
    Write-Host "Usage: .\make.ps1 [command] [args]" -ForegroundColor Green
    Write-Host ""
    Write-Host "Documentation: docs/development/make-system.md" -ForegroundColor Cyan
}

function Invoke-Validate {
    Write-Header "Complete Environment Validation"
    
    $success = $true
    $results = @()
    
    # Test 1: UV
    Write-Step "1/6 UV Package Manager..."
    if (Test-UvInstalled) {
        $results += "PASS: UV installed"
    } else {
        $results += "WARN: UV not installed (optional)"
    }
    
    # Test 2: AWS CLI
    Write-Step "2/6 AWS CLI..."
    if (Test-AwsCliInstalled) {
        $results += "PASS: AWS CLI installed"
    } else {
        $results += "FAIL: AWS CLI not installed"
        $success = $false
    }
    
    # Test 3: AWS Profile
    Write-Step "3/6 AWS Profile..."
    if (Test-AwsProfileConfigured) {
        $results += "PASS: AWS profile configured"
    } else {
        $results += "FAIL: AWS profile not configured"
        $success = $false
    }
    
    # Test 4: AWS Credentials
    Write-Step "4/6 AWS Credentials..."
    if (Test-AwsCredentials) {
        $results += "PASS: AWS credentials valid"
    } else {
        $results += "FAIL: AWS credentials invalid"
        $success = $false
    }
    
    # Test 5: Bedrock
    Write-Step "5/6 Bedrock Access..."
    if (Test-BedrockAccess) {
        $results += "PASS: Bedrock access confirmed"
    } else {
        $results += "FAIL: Bedrock access failed"
        $success = $false
    }
    
    # Test 6: Claude
    Write-Step "6/6 Claude Model..."
    if (Test-ClaudeModel) {
        $results += "PASS: Claude Sonnet 4.5 working"
    } else {
        $results += "FAIL: Claude model test failed"
        $success = $false
    }
    
    # Summary
    Write-Host ""
    Write-Header "Validation Results"
    foreach ($result in $results) {
        if ($result.StartsWith("PASS:")) {
            Write-ColorOutput $result "Green"
        } elseif ($result.StartsWith("WARN:")) {
            Write-ColorOutput $result "Yellow"
        } else {
            Write-ColorOutput $result "Red"
        }
    }
    
    Write-Host ""
    if ($success) {
        Write-Success "Environment validation successful!"
        Write-ColorOutput "Ready to run: .\make.ps1 server" "Cyan"
    } else {
        Write-ErrorMsg "Environment validation failed"
        Write-WarningMsg "Fix issues above before running"
    }
    
    return $success
}

# Command dispatcher
switch ($Command.ToLower()) {
    "help" { Show-Help }
    
    # Server Commands
    "server" { Start-FullStack }
    "web-full" { Start-FullStack }  # Alias
    
    # AWS Commands
    "aws-check" { 
        $result = Test-AwsCliInstalled
        if ($result) {
            Test-AwsProfileConfigured
        }
    }
    "aws-login" { Invoke-AwsSsoLogin }
    "aws-whoami" { Show-AwsIdentity }
    "aws-test-bedrock" { Test-BedrockAccess }
    "aws-test-claude" { Test-ClaudeModel }
    
    # Python Commands
    "setup" { Invoke-PythonSetup }
    "install" { Install-PythonDependencies }
    "sync" { Sync-PythonDependencies }
    "add" { 
        if ($Args.Count -gt 0) {
            Add-PythonDependency -Package $Args[0]
        } else {
            Write-ErrorMsg "Package name required"
            Write-Host "Usage: .\make.ps1 add package-name"
        }
    }
    "test" { Invoke-AllTests }
    "test-unit" { Invoke-UnitTests }
    "test-integration" { Invoke-IntegrationTests }
    "test-coverage" { Invoke-TestCoverage }
    "lint" { Invoke-PythonLint }
    "format" { Invoke-PythonFormat }
    "reingest-kb" { 
        Write-Header "Reingesting Knowledge Base"
        
        Write-Host "Configuring environment for SSL bypass..." -ForegroundColor Yellow
        
        # Set all possible SSL bypass variables
        $env:PYTHONHTTPSVERIFY = "0"
        $env:CURL_CA_BUNDLE = ""
        $env:REQUESTS_CA_BUNDLE = ""
        $env:SSL_CERT_FILE = ""
        $env:PIP_TRUSTED_HOST = "pypi.org files.pythonhosted.org pypi.python.org"
        $env:UV_INSECURE = "1"
        
        Write-Host "Running reingestion script directly with Python..." -ForegroundColor Cyan
        Write-Host ""
        
        try {
            # Use python directly from venv instead of uv run
            $pythonPath = ".venv\Scripts\python.exe"
            
            if (-not (Test-Path $pythonPath)) {
                Write-ErrorMsg "Virtual environment not found. Run: .\make.ps1 setup"
                return
            }
            
            & $pythonPath backend/scripts/reingest_knowledge_base.py
            
            if ($LASTEXITCODE -eq 0) {
                Write-Host ""
                Write-Success "Knowledge base reingestion completed!"
                Write-Host ""
                Write-Host "Next steps:" -ForegroundColor Cyan
                Write-Host "  1. Restart server: .\make.ps1 server" -ForegroundColor Gray
                Write-Host "  2. Test in UI: 'Genera un contrato ODCS simple'" -ForegroundColor Gray
            } else {
                Write-ErrorMsg "Reingestion failed with exit code: $LASTEXITCODE"
            }
        } catch {
            Write-ErrorMsg "Reingestion failed: $_"
            Write-Host ""
            Write-Host "Error details: $($_.Exception.Message)" -ForegroundColor Red
            throw
        } finally {
            # Clean up environment variables
            Remove-Item Env:\PYTHONHTTPSVERIFY -ErrorAction SilentlyContinue
            Remove-Item Env:\PIP_TRUSTED_HOST -ErrorAction SilentlyContinue
            Remove-Item Env:\UV_INSECURE -ErrorAction SilentlyContinue
        }
    }
    "clean" { Invoke-PythonClean }
    
    # Web Commands
    "web-install" { Install-WebDependencies }
    "web-dev" { Start-WebDev }
    "web-build" { Invoke-WebBuild }
    "web-lint" { Invoke-WebLint }
    "web-format" { Invoke-WebFormat }
    "web-check" { Invoke-WebCheck }
    "api-dev" { Start-ApiDev }
    "python-bridge" { Start-PythonBridge }
    "web-clean" { Invoke-WebClean }
    
    # UV Commands
    "uv-check" { Test-UvInstalled }
    "uv-install" { Install-Uv }
    "venv-create" { New-Venv }
    "venv-activate" { Show-VenvActivation }
    
    # Validation
    "validate" { Invoke-Validate }
    
    default { 
        Write-ErrorMsg "Unknown command: $Command"
        Write-Host ""
        Show-Help 
        exit 1
    }
}

# Exit with appropriate code
if ($LASTEXITCODE -ne 0) {
    exit $LASTEXITCODE
}
