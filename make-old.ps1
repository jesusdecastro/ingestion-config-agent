# ODCS Agent PowerShell Make Script
# Comprehensive commands for AWS Bedrock setup, development, and deployment
# Always uses eu-west-1 (Ireland) region for all AWS services

param(
    [Parameter(Position=0)]
    [string]$Command = "help"
)

# CONFIGURATION - Always use eu-west-1 Ireland for all AWS services
$Global:Config = @{
    AwsProfile = "tribu-aws"
    AwsRegion = "eu-west-1"  # Ireland - primary region for all services
    ClaudeModel = "eu.anthropic.claude-sonnet-4-5-20250929-v1:0"  # Claude Sonnet 4.5 Inference Profile - EU Ireland
    StreamlitPort = 8501
    PythonCmd = "python"
    UvCmd = "uv"
    VenvPath = ".venv"
    # React Web App Configuration
    WebPort = 5173
    ApiPort = 3000
    PythonBridgePort = 8000
    PnpmCmd = "pnpm"
}

function Write-Header {
    param([string]$Title)
    Write-Host ""
    Write-Host "================================================================" -ForegroundColor Cyan
    Write-Host "  $Title" -ForegroundColor Cyan
    Write-Host "================================================================" -ForegroundColor Cyan
}

function Write-Step {
    param([string]$Message)
    Write-Host "-> $Message" -ForegroundColor Blue
}

function Write-Success {
    param([string]$Message)
    Write-Host "+ $Message" -ForegroundColor Green
}

function Write-Error {
    param([string]$Message)
    Write-Host "X $Message" -ForegroundColor Red
}

function Write-Warning {
    param([string]$Message)
    Write-Host "! $Message" -ForegroundColor Yellow
}

function Write-ColorOutput {
    param([string]$Message, [string]$Color)
    switch ($Color.ToLower()) {
        "red" { Write-Host $Message -ForegroundColor Red }
        "green" { Write-Host $Message -ForegroundColor Green }
        "yellow" { Write-Host $Message -ForegroundColor Yellow }
        "blue" { Write-Host $Message -ForegroundColor Blue }
        "cyan" { Write-Host $Message -ForegroundColor Cyan }
        "magenta" { Write-Host $Message -ForegroundColor Magenta }
        default { Write-Host $Message }
    }
}

function Show-Help {
    Write-Header "ODCS Agent Development Commands"
    Write-Host ""
    Write-Host "AWS Commands (eu-west-1 Ireland):" -ForegroundColor Yellow
    Write-Host "  aws-check          Check AWS CLI installation and configuration"
    Write-Host "  aws-login          Login to AWS using SSO (tribu-aws profile)"
    Write-Host "  aws-whoami         Show current AWS identity"
    Write-Host "  aws-test-bedrock   Test Bedrock access in eu-west-1"
    Write-Host "  aws-test-claude    Test Claude Sonnet 4.5 via inference profile in eu-west-1"
    Write-Host ""
    Write-Host "React Web App Commands:" -ForegroundColor Yellow
    Write-Host "  web-install        Install Node.js dependencies with pnpm"
    Write-Host "  web-dev            Start React web app (frontend only)"
    Write-Host "  web-build          Build React web app for production"
    Write-Host "  web-lint           Lint frontend code with Biome"
    Write-Host "  web-format         Format frontend code with Biome"
    Write-Host "  web-check          Check and fix frontend code with Biome"
    Write-Host "  api-dev            Start Node.js API server (backend only)"
    Write-Host "  python-bridge      Start Python bridge for agent integration"
    Write-Host "  web-full           Start full stack (Python bridge + API + Web)"
    Write-Host "  server             Start server (alias for web-full with auto AWS login)"
    Write-Host "  web-clean          Clean Node.js build artifacts"
    Write-Host ""
    Write-Host "Development Commands:" -ForegroundColor Yellow
    Write-Host "  setup              Complete environment setup with UV and AWS validation"
    Write-Host "  install            Install Python dependencies using UV"
    Write-Host "  sync               Sync dependencies with uv.lock file"
    Write-Host "  add                Add a new dependency (usage: .\make.ps1 add package-name)"
    Write-Host "  test               Run all tests with pytest"
    Write-Host "  test-unit          Run unit tests only"
    Write-Host "  test-integration   Run integration tests only"
    Write-Host "  test-coverage      Run tests with coverage report"
    Write-Host "  lint               Run Python code quality checks"
    Write-Host "  format             Auto-format Python code with black and isort"
    Write-Host "  clean              Clean up temporary files and caches"
    Write-Host "  validate           Complete environment validation"
    Write-Host ""
    Write-Host "UV Commands:" -ForegroundColor Yellow
    Write-Host "  uv-check           Check UV installation"
    Write-Host "  uv-install         Install UV package manager"
    Write-Host "  venv-create        Create virtual environment with UV"
    Write-Host "  venv-activate      Show activation command for venv"
    Write-Host ""
    Write-Host "Configuration:" -ForegroundColor Yellow
    Write-Host "  AWS Profile:       $($Global:Config.AwsProfile)"
    Write-Host "  AWS Region:        $($Global:Config.AwsRegion) (Ireland)"
    Write-Host "  Claude Model:      $($Global:Config.ClaudeModel)"
    Write-Host "  Web Port:          $($Global:Config.WebPort)"
    Write-Host "  API Port:          $($Global:Config.ApiPort)"
    Write-Host "  Python Bridge:     $($Global:Config.PythonBridgePort)"
    Write-Host "  Virtual Env:       $($Global:Config.VenvPath)"
    Write-Host ""
    Write-Host "Usage: .\make.ps1 [command]" -ForegroundColor Green
}

function Set-AwsEnvironment {
    Write-Step "Setting AWS environment variables..."
    $env:AWS_PROFILE = $Global:Config.AwsProfile
    $env:AWS_REGION = $Global:Config.AwsRegion
    $env:AWS_DEFAULT_REGION = $Global:Config.AwsRegion
    Write-Success "AWS environment configured for $($Global:Config.AwsProfile) in $($Global:Config.AwsRegion)"
}

function Test-AwsCheck {
    Write-Header "AWS CLI Setup Verification"
    
    # Check AWS CLI installation
    Write-Step "Checking AWS CLI installation..."
    try {
        $awsVersion = aws --version 2>$null
        if ($LASTEXITCODE -eq 0) {
            Write-Success "AWS CLI installed: $awsVersion"
        } else {
            Write-Error "AWS CLI not installed"
            Write-Warning "Please install AWS CLI: https://aws.amazon.com/cli/"
            return $false
        }
    } catch {
        Write-Error "AWS CLI not installed or not in PATH"
        return $false
    }
    
    # Check AWS profile configuration
    Write-Step "Checking AWS profile configuration..."
    try {
        $profileCheck = aws configure list --profile $Global:Config.AwsProfile 2>$null
        if ($LASTEXITCODE -eq 0) {
            Write-Success "AWS Profile $($Global:Config.AwsProfile) configured"
            Write-Host $profileCheck
            return $true
        } else {
            Write-Error "Profile $($Global:Config.AwsProfile) not configured"
            Write-Warning "Please configure AWS SSO profile: aws configure sso --profile $($Global:Config.AwsProfile)"
            return $false
        }
    } catch {
        Write-Error "Failed to check AWS profile configuration"
        return $false
    }
}

function Invoke-AwsLogin {
    Write-Header "AWS SSO Login"
    Set-AwsEnvironment
    
    Write-Step "Checking current AWS SSO login status..."
    
    # Test current credentials
    $identity = aws sts get-caller-identity --profile $Global:Config.AwsProfile 2>$null
    if ($LASTEXITCODE -eq 0) {
        Write-Success "AWS SSO already logged in"
        $identityObj = $identity | ConvertFrom-Json
        Write-Host "  Account: $($identityObj.Account)"
        Write-Host "  User: $($identityObj.Arn)"
        return $true
    }
    
    Write-Step "AWS SSO login required..."
    Write-Warning "Opening browser for SSO authentication..."
    aws sso login --profile $Global:Config.AwsProfile
    
    if ($LASTEXITCODE -eq 0) {
        Write-Success "AWS SSO login successful"
        # Verify login worked
        $identity = aws sts get-caller-identity --profile $Global:Config.AwsProfile 2>$null
        if ($LASTEXITCODE -eq 0) {
            $identityObj = $identity | ConvertFrom-Json
            Write-Host "  Account: $($identityObj.Account)"
            Write-Host "  User: $($identityObj.Arn)"
        }
        return $true
    } else {
        Write-Error "AWS SSO login failed"
        return $false
    }
}

function Show-AwsWhoami {
    Write-Header "Current AWS Identity"
    Set-AwsEnvironment
    
    Write-Step "Retrieving AWS identity information..."
    $identity = aws sts get-caller-identity --profile $Global:Config.AwsProfile 2>$null
    
    if ($LASTEXITCODE -eq 0) {
        $identityObj = $identity | ConvertFrom-Json
        Write-Success "AWS Identity confirmed:"
        Write-Host "  Account ID: $($identityObj.Account)"
        Write-Host "  User ARN:   $($identityObj.Arn)"
        Write-Host "  User ID:    $($identityObj.UserId)"
        Write-Host "  Profile:    $($Global:Config.AwsProfile)"
        Write-Host "  Region:     $($Global:Config.AwsRegion)"
        return $true
    } else {
        Write-Error "Failed to get AWS identity - please run: .\make.ps1 aws-login"
        return $false
    }
}

function Test-BedrockAccess {
    Write-Header "Bedrock Access Test (eu-west-1)"
    Set-AwsEnvironment
    
    Write-Step "Testing Bedrock service access in $($Global:Config.AwsRegion)..."
    
    $models = aws bedrock list-foundation-models --profile $Global:Config.AwsProfile --region $Global:Config.AwsRegion --query 'modelSummaries[?contains(modelId, `claude`)].{ModelId:modelId,ModelName:modelName,Status:modelLifecycle.status}' --output table 2>$null
    
    if ($LASTEXITCODE -eq 0) {
        Write-Success "Bedrock access confirmed in $($Global:Config.AwsRegion)"
        Write-Host ""
        Write-ColorOutput "Available Claude models:" "Yellow"
        Write-Host $models
        return $true
    } else {
        Write-Error "Bedrock access failed in $($Global:Config.AwsRegion)"
        Write-Warning "Please ensure:"
        Write-Host "  1. AWS profile has Bedrock permissions"
        Write-Host "  2. Bedrock is available in $($Global:Config.AwsRegion)"
        Write-Host "  3. Your account has access to Claude models"
        return $false
    }
}

function Test-ClaudeAccess {
    Write-Header "Claude Sonnet 4.5 Inference Profile Test (eu-west-1)"
    Set-AwsEnvironment
    
    Write-Step "Testing Claude Sonnet 4.5 via inference profile in $($Global:Config.AwsRegion)..."
    Write-Host "  Inference Profile: $($Global:Config.ClaudeModel)"
    
    $body = @{
        messages = @(
            @{
                role = "user"
                content = "Hello! This is a test from the ODCS Agent. Please respond with exactly: 'Claude Sonnet 4.5 is working perfectly via inference profile in eu-west-1 Ireland!'"
            }
        )
        max_tokens = 100
        anthropic_version = "bedrock-2023-05-31"
    } | ConvertTo-Json -Depth 3 -Compress
    
    try {
        Write-Step "Invoking Claude via inference profile..."
        $tempFile = "claude_test_response.json"
        
        # Use inference profile instead of direct model invocation
        aws bedrock-runtime invoke-model --profile $Global:Config.AwsProfile --region $Global:Config.AwsRegion --model-id $Global:Config.ClaudeModel --body $body $tempFile 2>$null
        
        if ($LASTEXITCODE -eq 0 -and (Test-Path $tempFile)) {
            $responseContent = Get-Content $tempFile | ConvertFrom-Json
            $decodedBody = [System.Text.Encoding]::UTF8.GetString([System.Convert]::FromBase64String($responseContent.body))
            $parsedBody = $decodedBody | ConvertFrom-Json
            
            Write-Success "Claude Sonnet 4.5 response via inference profile:"
            Write-Host "  $($parsedBody.content[0].text)" -ForegroundColor Green
            
            # Show usage statistics
            if ($parsedBody.usage) {
                Write-Host ""
                Write-Host "Usage Statistics:" -ForegroundColor Yellow
                Write-Host "  Input tokens:  $($parsedBody.usage.input_tokens)"
                Write-Host "  Output tokens: $($parsedBody.usage.output_tokens)"
            }
            
            Remove-Item $tempFile -ErrorAction SilentlyContinue
            Write-Success "Claude Sonnet 4.5 is fully accessible via inference profile in $($Global:Config.AwsRegion)"
            return $true
        } else {
            Write-Error "Claude Sonnet 4.5 inference profile test failed - no response received"
            Remove-Item $tempFile -ErrorAction SilentlyContinue
            return $false
        }
    } catch {
        Write-Error "Claude Sonnet 4.5 inference profile test failed: $_"
        Remove-Item "claude_test_response.json" -ErrorAction SilentlyContinue
        return $false
    }
}

function Test-UvInstallation {
    Write-Header "UV Package Manager Check"
    
    Write-Step "Checking UV installation..."
    try {
        $uvVersion = & $Global:Config.UvCmd --version 2>$null
        if ($LASTEXITCODE -eq 0) {
            Write-Success "UV installed: $uvVersion"
            return $true
        } else {
            Write-Error "UV not installed"
            Write-Warning "Install UV: https://docs.astral.sh/uv/getting-started/installation/"
            Write-Host ""
            Write-Host "Quick install options:" -ForegroundColor Cyan
            Write-Host "  PowerShell: irm https://astral.sh/uv/install.ps1 | iex"
            Write-Host "  Pip:        pip install uv"
            Write-Host "  Homebrew:   brew install uv"
            return $false
        }
    } catch {
        Write-Error "UV not installed or not in PATH"
        Write-Warning "Install UV: https://docs.astral.sh/uv/getting-started/installation/"
        return $false
    }
}

function Install-Uv {
    Write-Header "Installing UV Package Manager"
    
    Write-Step "Installing UV via PowerShell installer..."
    try {
        irm https://astral.sh/uv/install.ps1 | iex
        
        if ($LASTEXITCODE -eq 0) {
            Write-Success "UV installed successfully"
            Write-Warning "Please restart your terminal or run: refreshenv"
            return $true
        } else {
            Write-Error "UV installation failed"
            return $false
        }
    } catch {
        Write-Error "Failed to install UV: $_"
        Write-Warning "Try manual installation: https://docs.astral.sh/uv/getting-started/installation/"
        return $false
    }
}

function New-VirtualEnvironment {
    Write-Header "Creating Virtual Environment with UV"
    
    if (-not (Test-UvInstallation)) {
        Write-Error "UV not installed. Run: .\make.ps1 uv-install"
        return $false
    }
    
    Write-Step "Creating virtual environment at $($Global:Config.VenvPath)..."
    & $Global:Config.UvCmd venv $Global:Config.VenvPath
    
    if ($LASTEXITCODE -eq 0) {
        Write-Success "Virtual environment created successfully"
        Write-Host ""
        Write-ColorOutput "Activate with:" "Cyan"
        Write-Host "  $($Global:Config.VenvPath)\Scripts\Activate.ps1"
        return $true
    } else {
        Write-Error "Failed to create virtual environment"
        return $false
    }
}

function Show-VenvActivation {
    Write-Header "Virtual Environment Activation"
    
    if (Test-Path $Global:Config.VenvPath) {
        Write-Success "Virtual environment exists at: $($Global:Config.VenvPath)"
        Write-Host ""
        Write-ColorOutput "Activate with:" "Cyan"
        Write-Host "  $($Global:Config.VenvPath)\Scripts\Activate.ps1"
        Write-Host ""
        Write-ColorOutput "Or use UV to run commands directly:" "Cyan"
        Write-Host "  uv run streamlit run streamlit_entry.py"
    } else {
        Write-Warning "Virtual environment not found"
        Write-Host "Create one with: .\make.ps1 venv-create"
    }
}

function Install-Dependencies {
    Write-Header "Installing Dependencies with UV"
    
    if (-not (Test-UvInstallation)) {
        Write-Error "UV not installed. Run: .\make.ps1 uv-install"
        return $false
    }
    
    Write-Step "Checking Python installation..."
    try {
        $pythonVersion = & $Global:Config.PythonCmd --version 2>$null
        if ($LASTEXITCODE -eq 0) {
            Write-Success "Python installed: $pythonVersion"
        } else {
            Write-Error "Python not found"
            return $false
        }
    } catch {
        Write-Error "Python not installed or not in PATH"
        return $false
    }
    
    Write-Step "Installing dependencies with UV..."
    & $Global:Config.UvCmd pip install -r requirements.txt
    
    if ($LASTEXITCODE -eq 0) {
        Write-Success "Dependencies installed successfully"
        
        # Verify key dependencies
        Write-Step "Verifying key dependencies..."
        $keyPackages = @("boto3", "pydantic", "fastapi", "hypothesis")
        foreach ($package in $keyPackages) {
            $version = & $Global:Config.UvCmd pip show $package 2>$null | Select-String "Version:"
            if ($version) {
                Write-Host "  + $package $($version.ToString().Split(':')[1].Trim())"
            } else {
                Write-Warning "  ? $package - version check failed"
            }
        }
        return $true
    } else {
        Write-Error "Failed to install dependencies"
        return $false
    }
}

function Sync-Dependencies {
    Write-Header "Syncing Dependencies with UV"
    
    if (-not (Test-UvInstallation)) {
        Write-Error "UV not installed. Run: .\make.ps1 uv-install"
        return $false
    }
    
    Write-Step "Syncing dependencies from pyproject.toml..."
    & $Global:Config.UvCmd sync
    
    if ($LASTEXITCODE -eq 0) {
        Write-Success "Dependencies synced successfully"
        return $true
    } else {
        Write-Error "Failed to sync dependencies"
        return $false
    }
}

function Add-Dependency {
    param([string]$Package)
    
    Write-Header "Adding Dependency with UV"
    
    if (-not (Test-UvInstallation)) {
        Write-Error "UV not installed. Run: .\make.ps1 uv-install"
        return $false
    }
    
    if (-not $Package) {
        Write-Error "Package name required"
        Write-Host "Usage: .\make.ps1 add package-name"
        return $false
    }
    
    Write-Step "Adding package: $Package..."
    & $Global:Config.UvCmd add $Package
    
    if ($LASTEXITCODE -eq 0) {
        Write-Success "Package $Package added successfully"
        return $true
    } else {
        Write-Error "Failed to add package $Package"
        return $false
    }
}

function Start-Application {
    Write-Header "Starting ODCS Agent with Bedrock (eu-west-1)"
    Set-AwsEnvironment
    
    Write-Step "Configuring application environment..."
    Write-Host "  AWS Profile:    $($Global:Config.AwsProfile)"
    Write-Host "  AWS Region:     $($Global:Config.AwsRegion) (Ireland)"
    Write-Host "  Claude Model:   $($Global:Config.ClaudeModel)"
    Write-Host "  Streamlit Port: $($Global:Config.StreamlitPort)"
    Write-Host "  App URL:        http://localhost:$($Global:Config.StreamlitPort)"
    
    # Verify AWS access before starting
    Write-Step "Verifying AWS access..."
    $identity = aws sts get-caller-identity --profile $Global:Config.AwsProfile 2>$null
    if ($LASTEXITCODE -ne 0) {
        Write-Error "AWS access verification failed"
        Write-Warning "Please run: .\make.ps1 aws-login"
        return $false
    }
    
    Write-Step "Starting Streamlit application..."
    Write-Success "ODCS Agent starting with full Bedrock integration..."
    Write-Host ""
    Write-ColorOutput "Press Ctrl+C to stop the application" "Yellow"
    Write-Host ""
    
    try {
        # Use python -m streamlit for better compatibility
        Write-Step "Running with streamlit..."
        python -m streamlit run run_ide.py --server.port $Global:Config.StreamlitPort
    } catch {
        Write-Error "Failed to start Streamlit application: $_"
        return $false
    }
}

function Find-AvailablePort {
    param([int]$StartPort = 8501)
    
    $port = $StartPort
    $maxAttempts = 10
    $attempts = 0
    
    while ($attempts -lt $maxAttempts) {
        $connection = Get-NetTCPConnection -LocalPort $port -ErrorAction SilentlyContinue
        if (-not $connection) {
            return $port
        }
        Write-Warning "Port $port is in use, trying next port..."
        $port++
        $attempts++
    }
    
    Write-Error "Could not find available port after $maxAttempts attempts"
    return $null
}

function Stop-ProcessOnPort {
    param([int]$Port)
    
    Write-Step "Checking for processes on port $Port..."
    $connection = Get-NetTCPConnection -LocalPort $Port -ErrorAction SilentlyContinue
    
    if ($connection) {
        $processId = $connection[0].OwningProcess
        $process = Get-Process -Id $processId -ErrorAction SilentlyContinue
        
        if ($process) {
            Write-Warning "Found process '$($process.ProcessName)' (PID: $processId) using port $Port"
            Write-Step "Automatically stopping process to free port..."
            Stop-Process -Id $processId -Force -ErrorAction SilentlyContinue
            Start-Sleep -Seconds 2
            Write-Success "Process stopped, port $Port is now available"
            return $true
        }
    } else {
        Write-Success "Port $Port is available"
        return $true
    }
    
    return $false
}

function Start-IDEApplication {
    Write-Header "Starting ODCS IDE with Bedrock (eu-west-1)"
    Set-AwsEnvironment
    
    Write-Step "Configuring IDE environment..."
    Write-Host "  AWS Profile:    $($Global:Config.AwsProfile)"
    Write-Host "  AWS Region:     $($Global:Config.AwsRegion) (Ireland)"
    Write-Host "  Claude Model:   $($Global:Config.ClaudeModel)"
    
    # Skip AWS verification for faster startup
    Write-Step "Skipping AWS verification (will verify on first use)..."
    
    # Handle port conflicts
    $port = $Global:Config.StreamlitPort
    $portAvailable = Stop-ProcessOnPort -Port $port
    
    if (-not $portAvailable) {
        Write-Step "Finding alternative port..."
        $port = Find-AvailablePort -StartPort $port
        
        if (-not $port) {
            Write-Error "Could not find available port"
            return $false
        }
        
        Write-Success "Using port $port instead"
    }
    
    Write-Host "  Streamlit Port: $port"
    Write-Host "  IDE URL:        http://localhost:$port"
    
    Write-Step "Starting ODCS IDE..."
    Write-Success "Professional IDE starting with AI assistance..."
    Write-Host ""
    Write-ColorOutput "Press Ctrl+C to stop the IDE" "Yellow"
    Write-Host ""
    
    try {
        # Use python -m streamlit for better compatibility
        Write-Step "Running with streamlit..."
        python -m streamlit run run_ide.py --server.port $port
    } catch {
        Write-Error "Failed to start ODCS IDE: $_"
        return $false
    }
}

function Start-ApplicationDebug {
    Write-Header "Starting ODCS Agent in Debug Mode"
    Set-AwsEnvironment
    
    # Enable debug logging
    $env:ODCS_LOG_LEVEL = "DEBUG"
    $env:AWS_SDK_LOAD_CONFIG = "1"
    
    Write-Step "Debug mode enabled with verbose logging..."
    Write-Host "  Log Level: DEBUG"
    Write-Host "  AWS Tracing: Enabled"
    Write-Host ""
    
    Start-Application
}

function Invoke-Tests {
    Write-Header "Running All Tests"
    
    if (-not (Test-UvInstallation)) {
        Write-Warning "UV not installed, using pytest directly"
        pytest
    } else {
        Write-Step "Running tests with UV..."
        & $Global:Config.UvCmd run pytest
    }
    
    if ($LASTEXITCODE -eq 0) {
        Write-Success "All tests passed"
        return $true
    } else {
        Write-Error "Some tests failed"
        return $false
    }
}

function Invoke-UnitTests {
    Write-Header "Running Unit Tests"
    
    if (-not (Test-UvInstallation)) {
        Write-Warning "UV not installed, using pytest directly"
        pytest backend/tests/unit
    } else {
        Write-Step "Running unit tests with UV..."
        & $Global:Config.UvCmd run pytest backend/tests/unit
    }
    
    if ($LASTEXITCODE -eq 0) {
        Write-Success "Unit tests passed"
        return $true
    } else {
        Write-Error "Some unit tests failed"
        return $false
    }
}

function Invoke-IntegrationTests {
    Write-Header "Running Integration Tests"
    
    if (-not (Test-UvInstallation)) {
        Write-Warning "UV not installed, using pytest directly"
        pytest backend/tests/integration
    } else {
        Write-Step "Running integration tests with UV..."
        & $Global:Config.UvCmd run pytest backend/tests/integration
    }
    
    if ($LASTEXITCODE -eq 0) {
        Write-Success "Integration tests passed"
        return $true
    } else {
        Write-Error "Some integration tests failed"
        return $false
    }
}

function Invoke-TestCoverage {
    Write-Header "Running Tests with Coverage"
    
    if (-not (Test-UvInstallation)) {
        Write-Warning "UV not installed, using pytest directly"
        pytest --cov=backend --cov-report=html --cov-report=term
    } else {
        Write-Step "Running tests with coverage using UV..."
        & $Global:Config.UvCmd run pytest --cov=backend --cov-report=html --cov-report=term
    }
    
    if ($LASTEXITCODE -eq 0) {
        Write-Success "Coverage report generated"
        Write-Host ""
        Write-ColorOutput "View HTML report: htmlcov/index.html" "Cyan"
        return $true
    } else {
        Write-Error "Coverage generation failed"
        return $false
    }
}

function Invoke-Lint {
    Write-Header "Running Code Quality Checks"
    
    $allPassed = $true
    
    # Black check
    Write-Step "Checking code formatting with Black..."
    if (Test-UvInstallation) {
        & $Global:Config.UvCmd run black --check backend
    } else {
        black --check backend
    }
    if ($LASTEXITCODE -ne 0) {
        Write-Warning "Black formatting issues found"
        $allPassed = $false
    } else {
        Write-Success "Black check passed"
    }
    
    # isort check
    Write-Step "Checking import sorting with isort..."
    if (Test-UvInstallation) {
        & $Global:Config.UvCmd run isort --check-only backend
    } else {
        isort --check-only backend
    }
    if ($LASTEXITCODE -ne 0) {
        Write-Warning "isort issues found"
        $allPassed = $false
    } else {
        Write-Success "isort check passed"
    }
    
    # Flake8 check
    Write-Step "Running flake8 linter..."
    if (Test-UvInstallation) {
        & $Global:Config.UvCmd run flake8 backend
    } else {
        flake8 backend
    }
    if ($LASTEXITCODE -ne 0) {
        Write-Warning "Flake8 issues found"
        $allPassed = $false
    } else {
        Write-Success "Flake8 check passed"
    }
    
    # Mypy check
    Write-Step "Running mypy type checker..."
    if (Test-UvInstallation) {
        & $Global:Config.UvCmd run mypy backend
    } else {
        mypy backend
    }
    if ($LASTEXITCODE -ne 0) {
        Write-Warning "Mypy type issues found"
        $allPassed = $false
    } else {
        Write-Success "Mypy check passed"
    }
    
    Write-Host ""
    if ($allPassed) {
        Write-Success "All code quality checks passed"
    } else {
        Write-Warning "Some code quality checks failed - run: .\make.ps1 format"
    }
    
    return $allPassed
}

function Invoke-Format {
    Write-Header "Auto-formatting Code"
    
    # Black format
    Write-Step "Formatting code with Black..."
    if (Test-UvInstallation) {
        & $Global:Config.UvCmd run black backend
    } else {
        black backend
    }
    if ($LASTEXITCODE -eq 0) {
        Write-Success "Black formatting complete"
    }
    
    # isort format
    Write-Step "Sorting imports with isort..."
    if (Test-UvInstallation) {
        & $Global:Config.UvCmd run isort backend
    } else {
        isort backend
    }
    if ($LASTEXITCODE -eq 0) {
        Write-Success "Import sorting complete"
    }
    
    Write-Success "Code formatting complete"
}

function Invoke-Clean {
    Write-Header "Cleaning Temporary Files"
    
    Write-Step "Removing Python cache files..."
    Get-ChildItem -Path . -Include __pycache__,*.pyc,*.pyo -Recurse -Force | Remove-Item -Force -Recurse -ErrorAction SilentlyContinue
    Write-Success "Python cache cleaned"
    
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
    
    Write-Step "Removing temporary files..."
    Remove-Item -Path claude_test_*.json -Force -ErrorAction SilentlyContinue
    Write-Success "Temporary files cleaned"
    
    Write-Success "Cleanup complete"
}

function Invoke-Setup {
    Write-Header "Complete Environment Setup"
    
    $success = $true
    
    # Check UV
    Write-Step "1/4 Checking UV installation..."
    if (-not (Test-UvInstallation)) {
        Write-Warning "UV not installed - attempting installation..."
        if (-not (Install-Uv)) {
            $success = $false
        }
    }
    
    # Create venv if needed
    Write-Step "2/4 Checking virtual environment..."
    if (-not (Test-Path $Global:Config.VenvPath)) {
        Write-Warning "Virtual environment not found - creating..."
        if (-not (New-VirtualEnvironment)) {
            $success = $false
        }
    } else {
        Write-Success "Virtual environment exists"
    }
    
    # Install dependencies
    Write-Step "3/4 Installing dependencies..."
    if (-not (Install-Dependencies)) {
        $success = $false
    }
    
    # Check AWS
    Write-Step "4/4 Checking AWS configuration..."
    if (-not (Test-AwsCheck)) {
        Write-Warning "AWS not configured - please run: .\make.ps1 aws-login"
        $success = $false
    }
    
    Write-Host ""
    if ($success) {
        Write-Success "Setup complete!"
        Write-Host ""
        Write-ColorOutput "Next steps:" "Cyan"
        Write-Host "  1. Activate venv: $($Global:Config.VenvPath)\Scripts\Activate.ps1"
        Write-Host "  2. Login to AWS: .\make.ps1 aws-login"
        Write-Host "  3. Validate setup: .\make.ps1 validate"
        Write-Host "  4. Run application: .\make.ps1 run"
    } else {
        Write-Error "Setup encountered issues - please review errors above"
    }
    
    return $success
}

function Invoke-Validate {
    Write-Header "Complete Environment Validation"
    
    $success = $true
    $results = @()
    
    # Test 1: UV Installation
    Write-Step "1/6 UV Package Manager..."
    if (Test-UvInstallation) {
        $results += "PASS: UV package manager installed"
    } else {
        $results += "WARN: UV not installed (optional but recommended)"
    }
    
    # Test 2: AWS CLI Check
    Write-Step "2/6 AWS CLI Configuration..."
    if (Test-AwsCheck) {
        $results += "PASS: AWS CLI configured"
    } else {
        $results += "FAIL: AWS CLI configuration failed"
        $success = $false
    }
    
    # Test 3: AWS Identity
    Write-Step "3/6 AWS Identity Verification..."
    if (Show-AwsWhoami) {
        $results += "PASS: AWS identity confirmed"
    } else {
        $results += "FAIL: AWS identity verification failed"
        $success = $false
    }
    
    # Test 4: Bedrock Access
    Write-Step "4/6 Bedrock Service Access..."
    if (Test-BedrockAccess) {
        $results += "PASS: Bedrock access confirmed"
    } else {
        $results += "FAIL: Bedrock access failed"
        $success = $false
    }
    
    # Test 5: Claude Model Test
    Write-Step "5/6 Claude Sonnet 4.5 Inference Profile Test..."
    if (Test-ClaudeAccess) {
        $results += "PASS: Claude Sonnet 4.5 working via inference profile"
    } else {
        $results += "FAIL: Claude Sonnet 4.5 inference profile test failed"
        $success = $false
    }
    
    # Test 6: Python Dependencies
    Write-Step "6/6 Python Dependencies..."
    try {
        & $Global:Config.PythonCmd -c "import boto3, pydantic, fastapi; print('All key dependencies available')" 2>$null
        if ($LASTEXITCODE -eq 0) {
            $results += "PASS: Python dependencies available"
        } else {
            $results += "FAIL: Python dependencies missing"
            $success = $false
        }
    } catch {
        $results += "FAIL: Python dependencies check failed"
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
        Write-ColorOutput "Your ODCS Agent is ready to run with Bedrock in eu-west-1" "Green"
        Write-Host ""
        Write-ColorOutput "Start the application: .\make.ps1 run" "Cyan"
    } else {
        Write-Error "Environment validation failed"
        Write-ColorOutput "Please fix the issues above before running the application" "Yellow"
        Write-Host ""
        Write-ColorOutput "Get help: .\make.ps1 help" "Cyan"
    }
    
    return $success
}

# ============================================================================
# React Web App Commands
# ============================================================================

function Test-PnpmInstallation {
    Write-Step "Checking pnpm installation..."
    try {
        $pnpmVersion = & $Global:Config.PnpmCmd --version 2>$null
        if ($LASTEXITCODE -eq 0) {
            Write-Success "pnpm installed: $pnpmVersion"
            return $true
        } else {
            Write-Error "pnpm not installed"
            Write-Warning "Install pnpm: npm install -g pnpm"
            return $false
        }
    } catch {
        Write-Error "pnpm not installed or not in PATH"
        Write-Warning "Install pnpm: npm install -g pnpm"
        return $false
    }
}

function Install-WebDependencies {
    Write-Header "Installing Node.js Dependencies"
    
    if (-not (Test-PnpmInstallation)) {
        return $false
    }
    
    Write-Step "Installing dependencies with pnpm..."
    & $Global:Config.PnpmCmd install
    
    if ($LASTEXITCODE -eq 0) {
        Write-Success "Node.js dependencies installed successfully"
        return $true
    } else {
        Write-Error "Failed to install Node.js dependencies"
        return $false
    }
}

function Start-WebDev {
    Write-Header "Starting React Web App"
    
    if (-not (Test-PnpmInstallation)) {
        return $false
    }
    
    Write-Step "Starting Vite development server..."
    Write-Host "  Web URL: http://localhost:$($Global:Config.WebPort)"
    Write-Host ""
    Write-ColorOutput "Press Ctrl+C to stop" "Yellow"
    Write-Host ""
    
    & $Global:Config.PnpmCmd --filter web dev
}

function Start-ApiDev {
    Write-Header "Starting Node.js API Server"
    Set-AwsEnvironment
    
    if (-not (Test-PnpmInstallation)) {
        return $false
    }
    
    Write-Step "Starting Fastify API server..."
    Write-Host "  API URL: http://localhost:$($Global:Config.ApiPort)"
    Write-Host "  Health: http://localhost:$($Global:Config.ApiPort)/health"
    Write-Host ""
    Write-ColorOutput "Press Ctrl+C to stop" "Yellow"
    Write-Host ""
    
    $env:PORT = $Global:Config.ApiPort
    & $Global:Config.PnpmCmd --filter api dev
}

function Start-PythonBridge {
    Write-Header "Starting Python Bridge"
    Set-AwsEnvironment
    
    Write-Step "Starting FastAPI Python bridge..."
    Write-Host "  Bridge URL: http://localhost:$($Global:Config.PythonBridgePort)"
    Write-Host "  Health: http://localhost:$($Global:Config.PythonBridgePort)/health"
    Write-Host ""
    Write-ColorOutput "Press Ctrl+C to stop" "Yellow"
    Write-Host ""
    
    if (Test-UvInstallation) {
        & $Global:Config.UvCmd run python apps/api/python_bridge.py
    } else {
        & $Global:Config.PythonCmd apps/api/python_bridge.py
    }
}

function Start-WebFull {
    Write-Header "Starting Full Stack Application"
    Set-AwsEnvironment
    
    # Check AWS credentials first
    Write-Step "Verifying AWS credentials..."
    $identity = aws sts get-caller-identity --profile $Global:Config.AwsProfile 2>$null
    if ($LASTEXITCODE -ne 0) {
        Write-Warning "AWS credentials not found or expired"
        Write-Step "Attempting AWS SSO login..."
        
        aws sso login --profile $Global:Config.AwsSSoProfile
        if ($LASTEXITCODE -ne 0) {
            Write-Error "AWS SSO login failed"
            return $false
        }
        
        Write-Success "AWS SSO login successful"
        
        # Verify credentials again
        $identity = aws sts get-caller-identity --profile $Global:Config.AwsProfile 2>$null
        if ($LASTEXITCODE -ne 0) {
            Write-Error "AWS credentials still invalid after login"
            return $false
        }
    }
    
    Write-Success "AWS credentials verified"
    
    Write-Step "Starting all services..."
    Write-Host "  Python Bridge: http://localhost:$($Global:Config.PythonBridgePort)"
    Write-Host "  API Server:    http://localhost:$($Global:Config.ApiPort)"
    Write-Host "  Web App:       http://localhost:$($Global:Config.WebPort)"
    Write-Host ""
    Write-ColorOutput "This will start 3 processes. Press Ctrl+C to stop all." "Yellow"
    Write-Host ""
    
    # Start Python bridge in background
    Write-Step "1/3 Starting Python bridge..."
    $pythonJob = Start-Job -ScriptBlock {
        param($config, $awsProfile, $awsRegion)
        $env:AWS_PROFILE = $awsProfile
        $env:AWS_REGION = $awsRegion
        $env:AWS_DEFAULT_REGION = $awsRegion
        
        if (Get-Command uv -ErrorAction SilentlyContinue) {
            & uv run python apps/api/python_bridge.py
        } else {
            & python apps/api/python_bridge.py
        }
    } -ArgumentList $Global:Config, $Global:Config.AwsProfile, $Global:Config.AwsRegion
    
    Start-Sleep -Seconds 3
    Write-Success "Python bridge started (Job ID: $($pythonJob.Id))"
    
    # Start API server in background
    Write-Step "2/3 Starting API server..."
    $apiJob = Start-Job -ScriptBlock {
        param($port)
        $env:PORT = $port
        & pnpm --filter api dev
    } -ArgumentList $Global:Config.ApiPort
    
    Start-Sleep -Seconds 3
    Write-Success "API server started (Job ID: $($apiJob.Id))"
    
    # Start web app in foreground
    Write-Step "3/3 Starting web app..."
    Write-Success "All services running!"
    Write-Host ""
    Write-ColorOutput "Open browser: http://localhost:$($Global:Config.WebPort)" "Cyan"
    Write-Host ""
    
    try {
        & $Global:Config.PnpmCmd --filter web dev
    } finally {
        Write-Host ""
        Write-Step "Stopping background services..."
        Stop-Job -Job $pythonJob, $apiJob
        Remove-Job -Job $pythonJob, $apiJob
        Write-Success "All services stopped"
    }
}

function Invoke-WebBuild {
    Write-Header "Building React Web App"
    
    if (-not (Test-PnpmInstallation)) {
        return $false
    }
    
    Write-Step "Building production bundle..."
    & $Global:Config.PnpmCmd build
    
    if ($LASTEXITCODE -eq 0) {
        Write-Success "Build complete!"
        Write-Host ""
        Write-ColorOutput "Output directories:" "Cyan"
        Write-Host "  Web:  apps/web/dist"
        Write-Host "  API:  apps/api/dist"
        return $true
    } else {
        Write-Error "Build failed"
        return $false
    }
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

function Invoke-WebLint {
    Write-Header "Linting Frontend Code with Biome"
    
    if (-not (Test-PnpmInstallation)) {
        return $false
    }
    
    Write-Step "Running Biome linter on frontend code..."
    Set-Location "apps/web"
    & $Global:Config.PnpmCmd lint
    $result = $LASTEXITCODE
    Set-Location "../.."
    
    if ($result -eq 0) {
        Write-Success "Frontend linting passed"
        return $true
    } else {
        Write-Warning "Frontend linting found issues"
        return $false
    }
}

function Invoke-WebFormat {
    Write-Header "Formatting Frontend Code with Biome"
    
    if (-not (Test-PnpmInstallation)) {
        return $false
    }
    
    Write-Step "Running Biome formatter on frontend code..."
    Set-Location "apps/web"
    & $Global:Config.PnpmCmd format
    $result = $LASTEXITCODE
    Set-Location "../.."
    
    if ($result -eq 0) {
        Write-Success "Frontend formatting complete"
        return $true
    } else {
        Write-Error "Frontend formatting failed"
        return $false
    }
}

function Invoke-WebCheck {
    Write-Header "Checking and Fixing Frontend Code with Biome"
    
    if (-not (Test-PnpmInstallation)) {
        return $false
    }
    
    Write-Step "Running Biome check with auto-fix..."
    Set-Location "apps/web"
    & $Global:Config.PnpmCmd check:fix
    $result = $LASTEXITCODE
    Set-Location "../.."
    
    if ($result -eq 0) {
        Write-Success "Frontend check complete"
        return $true
    } else {
        Write-Warning "Frontend check found issues that couldn't be auto-fixed"
        return $false
    }
}

# ============================================================================
# Main Command Dispatcher
# ============================================================================
# ============================================================================
# Main Command Dispatcher
# ============================================================================
switch ($Command.ToLower()) {
    "help" { Show-Help }
    
    # AWS Commands
    "aws-check" { Test-AwsCheck }
    "aws-login" { Invoke-AwsLogin }
    "aws-whoami" { Show-AwsWhoami }
    "aws-test-bedrock" { Test-BedrockAccess }
    "aws-test-claude" { Test-ClaudeAccess }
    
    # React Web App Commands
    "web-install" { Install-WebDependencies }
    "web-dev" { Start-WebDev }
    "web-build" { Invoke-WebBuild }
    "web-lint" { Invoke-WebLint }
    "web-format" { Invoke-WebFormat }
    "web-check" { Invoke-WebCheck }
    "api-dev" { Start-ApiDev }
    "python-bridge" { Start-PythonBridge }
    "web-full" { Start-WebFull }
    "server" { Start-WebFull }
    "web-clean" { Invoke-WebClean }
    
    # UV Commands
    "uv-check" { Test-UvInstallation }
    "uv-install" { Install-Uv }
    "venv-create" { New-VirtualEnvironment }
    "venv-activate" { Show-VenvActivation }
    
    # Development Commands
    "setup" { Invoke-Setup }
    "install" { Install-Dependencies }
    "sync" { Sync-Dependencies }
    "add" { 
        if ($args.Count -gt 0) {
            Add-Dependency -Package $args[0]
        } else {
            Write-Error "Package name required"
            Write-Host "Usage: .\make.ps1 add package-name"
        }
    }
    
    # Testing Commands
    "test" { Invoke-Tests }
    "test-unit" { Invoke-UnitTests }
    "test-integration" { Invoke-IntegrationTests }
    "test-coverage" { Invoke-TestCoverage }
    
    # Code Quality Commands
    "lint" { Invoke-Lint }
    "format" { Invoke-Format }
    "clean" { Invoke-Clean }
    
    # Validation
    "validate" { Invoke-Validate }
    
    default { 
        Write-Error "Unknown command: $Command"
        Write-Host ""
        Show-Help 
        exit 1
    }
}

# Exit with appropriate code
if ($LASTEXITCODE -ne 0) {
    exit $LASTEXITCODE
}