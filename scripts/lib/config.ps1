# Configuration loader for ODCS Agent
# Loads configuration from .env file and provides global config object

function Load-EnvFile {
    param([string]$EnvPath = ".env")
    
    if (-not (Test-Path $EnvPath)) {
        Write-Warning ".env file not found at $EnvPath"
        Write-Host "Copy .env.example to .env and configure your settings"
        return $false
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
    
    return $true
}

function Get-OdcsConfig {
    # Always load .env to ensure latest configuration
    Load-EnvFile | Out-Null
    
    return @{
        # AWS Configuration - MUST be set in .env file
        AwsProfile = if ($env:AWS_PROFILE) { $env:AWS_PROFILE } else { "default" }
        AwsSsoProfile = if ($env:AWS_SSO_PROFILE) { $env:AWS_SSO_PROFILE } else { "default" }
        AwsRegion = if ($env:AWS_REGION) { $env:AWS_REGION } else { "us-east-1" }
        
        # LLM Configuration
        ClaudeModel = if ($env:ODCS_LLM_MODEL_ID) { $env:ODCS_LLM_MODEL_ID } else { "eu.anthropic.claude-sonnet-4-5-20250929-v1:0" }
        
        # Service Ports
        WebPort = if ($env:WEB_PORT) { [int]$env:WEB_PORT } else { 5173 }
        ApiPort = if ($env:API_PORT) { [int]$env:API_PORT } else { 3000 }
        PythonBridgePort = if ($env:PYTHON_BRIDGE_PORT) { [int]$env:PYTHON_BRIDGE_PORT } else { 8000 }
        
        # Tools
        PythonCmd = "python"
        UvCmd = "uv"
        PnpmCmd = "pnpm"
        VenvPath = ".venv"
    }
}
