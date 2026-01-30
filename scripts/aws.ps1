# AWS operations for ODCS Agent
# Handles AWS CLI, SSO login, and Bedrock testing

. "$PSScriptRoot/lib/config.ps1"
. "$PSScriptRoot/lib/output.ps1"

$Config = Get-OdcsConfig

function Set-AwsEnvironment {
    Write-Step "Setting AWS environment variables..."
    $env:AWS_PROFILE = $Config.AwsProfile
    $env:AWS_REGION = $Config.AwsRegion
    $env:AWS_DEFAULT_REGION = $Config.AwsRegion
    Write-Success "AWS environment configured for $($Config.AwsProfile) in $($Config.AwsRegion)"
}

function Test-AwsCliInstalled {
    Write-Header "AWS CLI Setup Verification"
    
    Write-Step "Checking AWS CLI installation..."
    try {
        $awsVersion = aws --version 2>$null
        if ($LASTEXITCODE -eq 0) {
            Write-Success "AWS CLI installed: $awsVersion"
            return $true
        }
    } catch {}
    
    Write-ErrorMsg "AWS CLI not installed"
    Write-WarningMsg "Install AWS CLI: https://aws.amazon.com/cli/"
    return $false
}

function Test-AwsProfileConfigured {
    Write-Step "Checking AWS profile configuration..."
    try {
        $profileCheck = aws configure list --profile $Config.AwsProfile 2>$null
        if ($LASTEXITCODE -eq 0) {
            Write-Success "AWS Profile $($Config.AwsProfile) configured"
            Write-Host $profileCheck
            return $true
        }
    } catch {}
    
    Write-ErrorMsg "Profile $($Config.AwsProfile) not configured"
    Write-WarningMsg "Configure AWS SSO: aws configure sso --profile $($Config.AwsProfile)"
    return $false
}

function Test-AwsCredentials {
    Write-Step "Verifying AWS credentials..."
    $identity = aws sts get-caller-identity --profile $Config.AwsProfile 2>$null
    
    if ($LASTEXITCODE -eq 0) {
        $identityObj = $identity | ConvertFrom-Json
        Write-Success "AWS credentials valid"
        Write-Host "  Account: $($identityObj.Account)"
        Write-Host "  User: $($identityObj.Arn)"
        return $true
    }
    
    return $false
}

function Invoke-AwsSsoLogin {
    Write-Header "AWS SSO Login"
    Set-AwsEnvironment
    
    # Check if already logged in
    if (Test-AwsCredentials) {
        Write-Success "Already logged in"
        return $true
    }
    
    Write-Step "AWS SSO login required..."
    Write-WarningMsg "Opening browser for SSO authentication..."
    
    aws sso login --profile $Config.AwsSsoProfile
    
    if ($LASTEXITCODE -eq 0) {
        Write-Success "AWS SSO login successful"
        
        # Verify credentials work
        if (Test-AwsCredentials) {
            return $true
        }
    }
    
    Write-ErrorMsg "AWS SSO login failed"
    return $false
}

function Show-AwsIdentity {
    Write-Header "Current AWS Identity"
    Set-AwsEnvironment
    
    if (Test-AwsCredentials) {
        $identity = aws sts get-caller-identity --profile $Config.AwsProfile | ConvertFrom-Json
        Write-Host "  Profile:    $($Config.AwsProfile)"
        Write-Host "  Region:     $($Config.AwsRegion)"
        return $true
    }
    
    Write-ErrorMsg "Failed to get AWS identity"
    Write-WarningMsg "Run: .\make.ps1 aws-login"
    return $false
}

function Test-BedrockAccess {
    Write-Header "Bedrock Access Test ($($Config.AwsRegion))"
    Set-AwsEnvironment
    
    Write-Step "Testing Bedrock service access..."
    
    $models = aws bedrock list-foundation-models `
        --profile $Config.AwsProfile `
        --region $Config.AwsRegion `
        --query 'modelSummaries[?contains(modelId, `claude`)].{ModelId:modelId,ModelName:modelName}' `
        --output table 2>$null
    
    if ($LASTEXITCODE -eq 0) {
        Write-Success "Bedrock access confirmed"
        Write-Host ""
        Write-ColorOutput "Available Claude models:" "Yellow"
        Write-Host $models
        return $true
    }
    
    Write-ErrorMsg "Bedrock access failed"
    Write-WarningMsg "Ensure your AWS profile has Bedrock permissions"
    return $false
}

function Test-ClaudeModel {
    Write-Header "Claude Sonnet 4.5 Test ($($Config.AwsRegion))"
    Set-AwsEnvironment
    
    Write-Step "Testing Claude via inference profile..."
    Write-Host "  Model: $($Config.ClaudeModel)"
    
    $body = @{
        messages = @(
            @{
                role = "user"
                content = "Respond with: 'Claude Sonnet 4.5 working in eu-west-1!'"
            }
        )
        max_tokens = 100
        anthropic_version = "bedrock-2023-05-31"
    } | ConvertTo-Json -Depth 3 -Compress
    
    try {
        $tempFile = "claude_test_response.json"
        
        aws bedrock-runtime invoke-model `
            --profile $Config.AwsProfile `
            --region $Config.AwsRegion `
            --model-id $Config.ClaudeModel `
            --body $body `
            $tempFile 2>$null
        
        if ($LASTEXITCODE -eq 0 -and (Test-Path $tempFile)) {
            $response = Get-Content $tempFile | ConvertFrom-Json
            $decoded = [System.Text.Encoding]::UTF8.GetString([System.Convert]::FromBase64String($response.body))
            $parsed = $decoded | ConvertFrom-Json
            
            Write-Success "Claude response:"
            Write-Host "  $($parsed.content[0].text)" -ForegroundColor Green
            
            Remove-Item $tempFile -ErrorAction SilentlyContinue
            return $true
        }
    } catch {
        Write-ErrorMsg "Claude test failed: $_"
    }
    
    Remove-Item "claude_test_response.json" -ErrorAction SilentlyContinue
    return $false
}
