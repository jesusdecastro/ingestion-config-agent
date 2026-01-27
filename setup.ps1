# ODCS Agent PowerShell Setup Script
# Comprehensive commands for AWS setup, development, and deployment

param(
    [Parameter(Position=0)]
    [string]$Command = "help",
    
    [string]$AwsProfile = "tribu-aws",
    [string]$AwsRegion = "us-east-1",
    [string]$ClaudeModel = "anthropic.claude-3-5-sonnet-20241022-v2:0",
    [int]$StreamlitPort = 8501
)

# Colors for output
$Red = "`e[31m"
$Green = "`e[32m"
$Yellow = "`e[33m"
$Blue = "`e[34m"
$Reset = "`e[0m"

function Write-ColorOutput {
    param([string]$Message, [string]$Color = $Reset)
    Write-Host "$Color$Message$Reset"
}

function Show-Help {
    Write-ColorOutput "ODCS Agent Development Commands" $Blue
    Write-Host ""
    Write-ColorOutput "AWS Commands:" $Yellow
    Write-Host "  aws-check          Check AWS CLI installation and configuration"
    Write-Host "  aws-login          Login to AWS using SSO (if needed)"
    Write-Host "  aws-whoami         Show current AWS identity"
    Write-Host "  aws-test-bedrock   Test Bedrock access and list available models"
    Write-Host "  aws-test-claude    Test Claude 3.5 Sonnet specifically"
    Write-Host ""
    Write-ColorOutput "Development Commands:" $Yellow
    Write-Host "  setup              Set up the development environment"
    Write-Host "  install            Install Python dependencies"
    Write-Host "  run                Run the Streamlit application"
    Write-Host "  run-debug          Run with debug logging"
    Write-Host "  test               Run all tests"
    Write-Host "  clean              Clean up temporary files and caches"
    Write-Host "  validate           Validate complete environment setup"
    Write-Host "  quickstart         Complete setup and start the application"
    Write-Host ""
    Write-ColorOutput "Usage: .\setup.ps1 <command>" $Green
}

function Test-AwsCheck {
    Write-ColorOutput "Checking AWS CLI setup..." $Blue
    
    # Check AWS CLI installation
    try {
        $awsVersion = aws --version 2>$null
        if ($LASTEXITCODE -eq 0) {
            Write-ColorOutput "✓ AWS CLI installed: $awsVersion" $Green
        } else {
            Write-ColorOutput "✗ AWS CLI not installed" $Red
            return $false
        }
    } catch {
        Write-ColorOutput "✗ AWS CLI not installed" $Red
        return $false
    }
    
    # Check AWS profile configuration
    try {
        $profileCheck = aws configure list --profile $AwsProfile 2>$null
        if ($LASTEXITCODE -eq 0) {
            Write-ColorOutput "✓ AWS Profile $AwsProfile configured" $Green
            return $true
        } else {
            Write-ColorOutput "✗ Profile $AwsProfile not configured" $Red
            return $false
        }
    } catch {
        Write-ColorOutput "✗ Profile $AwsProfile not configured" $Red
        return $false
    }
}

function Invoke-AwsLogin {
    Write-ColorOutput "Checking AWS SSO login status..." $Blue
    
    # Test current credentials
    $identity = aws sts get-caller-identity --profile $AwsProfile 2>$null
    if ($LASTEXITCODE -eq 0) {
        Write-ColorOutput "✓ AWS SSO already logged in" $Green
        return $true
    }
    
    Write-ColorOutput "AWS SSO login required..." $Yellow
    aws sso login --profile $AwsProfile
    
    if ($LASTEXITCODE -eq 0) {
        Write-ColorOutput "✓ AWS SSO login successful" $Green
        return $true
    } else {
        Write-ColorOutput "✗ AWS SSO login failed" $Red
        return $false
    }
}

function Show-AwsWhoami {
    Write-ColorOutput "Current AWS Identity:" $Blue
    aws sts get-caller-identity --profile $AwsProfile
}

function Test-BedrockAccess {
    Write-ColorOutput "Testing Bedrock access..." $Blue
    
    $models = aws bedrock list-foundation-models --profile $AwsProfile --region $AwsRegion --query 'modelSummaries[?contains(modelId, `claude`)].{ModelId:modelId,ModelName:modelName,Status:modelLifecycle.status}' --output table 2>$null
    
    if ($LASTEXITCODE -eq 0) {
        Write-Host $models
        Write-ColorOutput "✓ Bedrock access confirmed" $Green
        return $true
    } else {
        Write-ColorOutput "✗ Bedrock access failed" $Red
        return $false
    }
}

function Test-ClaudeAccess {
    Write-ColorOutput "Testing Claude 3.5 Sonnet access..." $Blue
    
    $body = @{
        messages = @(
            @{
                role = "user"
                content = "Hello, this is a test. Please respond with just 'Claude 3.5 Sonnet is working!'"
            }
        )
        max_tokens = 50
        anthropic_version = "bedrock-2023-05-31"
    } | ConvertTo-Json -Depth 3
    
    try {
        $response = aws bedrock-runtime invoke-model --profile $AwsProfile --region $AwsRegion --model-id $ClaudeModel --body $body response.json 2>$null
        
        if ($LASTEXITCODE -eq 0 -and (Test-Path "response.json")) {
            $responseContent = Get-Content "response.json" | ConvertFrom-Json
            $decodedBody = [System.Text.Encoding]::UTF8.GetString([System.Convert]::FromBase64String($responseContent.body))
            $parsedBody = $decodedBody | ConvertFrom-Json
            Write-ColorOutput $parsedBody.content[0].text $Green
            Remove-Item "response.json" -ErrorAction SilentlyContinue
            Write-ColorOutput "✓ Claude 3.5 Sonnet is accessible" $Green
            return $true
        } else {
            Write-ColorOutput "✗ Claude 3.5 Sonnet test failed" $Red
            return $false
        }
    } catch {
        Write-ColorOutput "✗ Claude 3.5 Sonnet test failed: $_" $Red
        Remove-Item "response.json" -ErrorAction SilentlyContinue
        return $false
    }
}

function Install-Dependencies {
    Write-ColorOutput "Installing Python dependencies..." $Blue
    pip install -r requirements.txt
    if ($LASTEXITCODE -eq 0) {
        Write-ColorOutput "✓ Dependencies installed" $Green
    } else {
        Write-ColorOutput "✗ Failed to install dependencies" $Red
    }
}

function Start-Application {
    Write-ColorOutput "Starting ODCS Agent Streamlit app..." $Blue
    Write-ColorOutput "Using AWS Profile: $AwsProfile" $Yellow
    Write-ColorOutput "Using Claude Model: $ClaudeModel" $Yellow
    Write-ColorOutput "App will be available at: http://localhost:$StreamlitPort" $Yellow
    
    $env:AWS_PROFILE = $AwsProfile
    $env:AWS_REGION = $AwsRegion
    streamlit run run_ide.py --server.port $StreamlitPort
}

function Start-ApplicationDebug {
    Write-ColorOutput "Starting ODCS Agent with debug logging..." $Blue
    
    $env:AWS_PROFILE = $AwsProfile
    $env:AWS_REGION = $AwsRegion
    $env:PYTHONPATH = "src"
    streamlit run run_ide.py --server.port $StreamlitPort --logger.level debug
}

function Invoke-Tests {
    Write-ColorOutput "Running tests..." $Blue
    python -m pytest tests/ -v
}

function Invoke-Clean {
    Write-ColorOutput "Cleaning up..." $Blue
    
    # Remove Python cache files
    Get-ChildItem -Path . -Recurse -Name "*.pyc" | Remove-Item -Force
    Get-ChildItem -Path . -Recurse -Name "__pycache__" -Directory | Remove-Item -Recurse -Force
    Get-ChildItem -Path . -Recurse -Name "*.egg-info" -Directory | Remove-Item -Recurse -Force
    
    # Remove test artifacts
    if (Test-Path ".pytest_cache") { Remove-Item ".pytest_cache" -Recurse -Force }
    if (Test-Path "htmlcov") { Remove-Item "htmlcov" -Recurse -Force }
    if (Test-Path ".coverage") { Remove-Item ".coverage" -Force }
    
    Write-ColorOutput "✓ Cleanup complete" $Green
}

function Invoke-Setup {
    Write-ColorOutput "Setting up ODCS Agent development environment..." $Blue
    
    if (-not (Test-AwsCheck)) { return }
    Install-Dependencies
    if (-not (Invoke-AwsLogin)) { return }
    if (-not (Test-BedrockAccess)) { return }
    
    Write-ColorOutput "✓ Environment setup complete" $Green
}

function Invoke-Validate {
    Write-ColorOutput "Validating environment..." $Blue
    
    $success = $true
    
    if (-not (Test-AwsCheck)) { $success = $false }
    if ($success) { Show-AwsWhoami }
    if ($success -and -not (Test-BedrockAccess)) { $success = $false }
    if ($success -and -not (Test-ClaudeAccess)) { $success = $false }
    
    if ($success) {
        Write-ColorOutput "✓ Environment validation complete" $Green
    } else {
        Write-ColorOutput "✗ Environment validation failed" $Red
    }
    
    return $success
}

function Invoke-Quickstart {
    Write-ColorOutput "ODCS Agent Quick Start" $Blue
    
    Invoke-Setup
    if (Invoke-Validate) {
        Start-Application
    }
}

# Main command dispatcher
switch ($Command.ToLower()) {
    "help" { Show-Help }
    "aws-check" { Test-AwsCheck }
    "aws-login" { Invoke-AwsLogin }
    "aws-whoami" { Show-AwsWhoami }
    "aws-test-bedrock" { Test-BedrockAccess }
    "aws-test-claude" { Test-ClaudeAccess }
    "setup" { Invoke-Setup }
    "install" { Install-Dependencies }
    "run" { Start-Application }
    "run-debug" { Start-ApplicationDebug }
    "test" { Invoke-Tests }
    "clean" { Invoke-Clean }
    "validate" { Invoke-Validate }
    "quickstart" { Invoke-Quickstart }
    default { 
        Write-ColorOutput "Unknown command: $Command" $Red
        Show-Help 
    }
}