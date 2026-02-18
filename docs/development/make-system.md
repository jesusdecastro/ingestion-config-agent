# Make System Documentation

## Overview

The `make.ps1` script is the central command interface for the ODCS Agent project. It provides a unified way to run all development, testing, and deployment tasks.

## Architecture

```
make.ps1                    # Main facade - command dispatcher
scripts/
├── lib/
│   ├── config.ps1         # Configuration loader (.env)
│   └── output.ps1         # Output formatting utilities
├── aws.ps1                # AWS operations (SSO, Bedrock, testing)
├── python.ps1             # Python operations (UV, venv, dependencies)
├── web.ps1                # Web operations (pnpm, React, API)
└── server.ps1             # Server startup orchestration
```

## Design Principles

1. **Facade Pattern**: `make.ps1` is a thin facade that delegates to specialized scripts
2. **Modular**: Each domain (AWS, Python, Web) has its own script
3. **Configuration-Driven**: All settings loaded from `.env` file
4. **Self-Documenting**: `.\make.ps1 help` shows all available commands
5. **Error Handling**: Validates prerequisites before running commands

## Command Categories

### AWS Commands

Manage AWS CLI, SSO authentication, and Bedrock testing.

```powershell
.\make.ps1 aws-check          # Check AWS CLI installation and configuration
.\make.ps1 aws-login          # Login to AWS using SSO
.\make.ps1 aws-whoami         # Show current AWS identity
.\make.ps1 aws-test-bedrock   # Test Bedrock access
.\make.ps1 aws-test-claude    # Test Claude Sonnet 4.5
```

**Implementation**: `scripts/aws.ps1`

### Python Commands

Manage Python environment, dependencies, and testing.

```powershell
.\make.ps1 setup              # Complete environment setup
.\make.ps1 install            # Install Python dependencies
.\make.ps1 sync               # Sync dependencies with uv.lock
.\make.ps1 add <package>      # Add a new dependency
.\make.ps1 test               # Run all tests
.\make.ps1 test-unit          # Run unit tests only
.\make.ps1 test-integration   # Run integration tests only
.\make.ps1 test-coverage      # Run tests with coverage
.\make.ps1 lint               # Run code quality checks
.\make.ps1 format             # Auto-format code
.\make.ps1 clean              # Clean temporary files
```

**Implementation**: `scripts/python.ps1`

### Web Commands

Manage Node.js dependencies, React frontend, and API server.

```powershell
.\make.ps1 web-install        # Install Node.js dependencies
.\make.ps1 web-dev            # Start React web app (frontend only)
.\make.ps1 web-build          # Build for production
.\make.ps1 web-lint           # Lint frontend code
.\make.ps1 web-format         # Format frontend code
.\make.ps1 web-check          # Check and fix frontend code
.\make.ps1 api-dev            # Start Node.js API (backend only)
.\make.ps1 python-bridge      # Start Python bridge
.\make.ps1 web-clean          # Clean Node.js artifacts
```

**Implementation**: `scripts/web.ps1`

### Server Commands

Start the full stack application.

```powershell
.\make.ps1 server             # Start full stack (recommended)
.\make.ps1 web-full           # Alias for server
```

**Implementation**: `scripts/server.ps1`

**What it does**:
1. Loads configuration from `.env`
2. Checks AWS credentials
3. Automatically attempts SSO login if credentials expired
4. Starts Python bridge, Node.js API, and React frontend
5. Displays service URLs

### UV Commands

Manage UV package manager and virtual environments.

```powershell
.\make.ps1 uv-check           # Check UV installation
.\make.ps1 uv-install         # Install UV package manager
.\make.ps1 venv-create        # Create virtual environment
.\make.ps1 venv-activate      # Show activation command
```

**Implementation**: `scripts/python.ps1`

### Validation Commands

Validate complete environment setup.

```powershell
.\make.ps1 validate           # Complete environment validation
```

**Implementation**: `scripts/python.ps1`

**Checks**:
- UV installation
- AWS CLI configuration
- AWS credentials
- Bedrock access
- Claude model access
- Python dependencies

## Configuration

All configuration is loaded from `.env` file. See `.env.example` for available options.

### Key Configuration Variables

```bash
# AWS Configuration
AWS_REGION=your-region
AWS_PROFILE=your-aws-profile          # Profile for STS/Bedrock operations
AWS_SSO_PROFILE=your-sso-profile      # Profile for SSO login

# LLM Configuration
ODCS_LLM_MODEL_ID=eu.anthropic.claude-sonnet-4-5-20250929-v1:0

# Service Ports
WEB_PORT=5173
API_PORT=3000
PYTHON_BRIDGE_PORT=8000
```

## Adding New Commands

To add a new command:

1. **Choose the right script**: Determine which domain (AWS, Python, Web, Server)
2. **Add function**: Add the function to the appropriate script
3. **Export function**: Add to `Export-ModuleMember` at end of script
4. **Update make.ps1**: Add command to dispatcher switch statement
5. **Update help**: Add command to `Show-Help` function
6. **Document**: Update this file with the new command

### Example: Adding a Database Command

```powershell
# 1. Create scripts/database.ps1
. "$PSScriptRoot/lib/config.ps1"
. "$PSScriptRoot/lib/output.ps1"

function Invoke-DatabaseMigration {
    Write-Header "Running Database Migration"
    # Implementation
}

Export-ModuleMember -Function Invoke-DatabaseMigration

# 2. Update make.ps1
. "$PSScriptRoot/scripts/database.ps1"

switch ($Command.ToLower()) {
    # ... existing commands ...
    "db-migrate" { Invoke-DatabaseMigration }
}

# 3. Update Show-Help
Write-Host "Database Commands:" -ForegroundColor Yellow
Write-Host "  db-migrate         Run database migrations"
```

## Error Handling

All scripts follow consistent error handling:

- **Return `$true`** on success
- **Return `$false`** on failure
- **Use `Write-ErrorMsg`** for errors
- **Use `Write-WarningMsg`** for warnings
- **Use `Write-Success`** for success messages

## Testing

Test commands before committing:

```powershell
# Test help
.\make.ps1 help

# Test specific command
.\make.ps1 aws-check

# Test with invalid command
.\make.ps1 invalid-command  # Should show error and help
```

## Troubleshooting

### Command Not Found

```
X Unknown command: my-command
```

**Solution**: Check spelling, run `.\make.ps1 help` to see available commands

### AWS Credentials Expired

```
X AWS credentials not found or expired
```

**Solution**: Run `.\make.ps1 aws-login`

### UV Not Installed

```
X UV not installed
```

**Solution**: Run `.\make.ps1 uv-install`

### Port Already in Use

```
! Port 5173 is in use
```

**Solution**: Stop the process using the port or change port in `.env`

## Best Practices

1. **Always use make.ps1**: Don't run commands directly (e.g., `pytest`, `pnpm dev`)
2. **Keep scripts focused**: Each script handles one domain
3. **Load config once**: Use `Get-OdcsConfig` to get configuration
4. **Consistent output**: Use output functions from `lib/output.ps1`
5. **Document changes**: Update this file when adding commands

## Migration from Old make.ps1

The old monolithic `make.ps1` (1348 lines) has been refactored into:

- **make.ps1** (200 lines) - Facade and dispatcher
- **scripts/lib/config.ps1** (60 lines) - Configuration
- **scripts/lib/output.ps1** (50 lines) - Output formatting
- **scripts/aws.ps1** (200 lines) - AWS operations
- **scripts/python.ps1** (300 lines) - Python operations
- **scripts/web.ps1** (200 lines) - Web operations
- **scripts/server.ps1** (100 lines) - Server startup

**Benefits**:
- Easier to maintain
- Easier to test
- Easier to understand
- Easier to extend
- Better separation of concerns

## References

- [Configuration Guide](../guides/configuration.md)
- [Development Setup](../SETUP.md)
- [AWS Setup](../guides/aws-setup.md)
