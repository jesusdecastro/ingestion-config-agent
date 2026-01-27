---
inclusion: manual
---

# AWS and Terraform Setup Guide

This steering document provides essential AWS authentication and Terraform commands for the ODCS Agent project.

## AWS SSO Authentication

### Initial SSO Login

```bash
aws sso login --profile odcs-agent-dev
```

This command authenticates you with AWS SSO. You'll be redirected to a browser to complete the authentication.

### Set AWS Profile

After SSO login, set the AWS profile for your current session:

```bash
export AWS_PROFILE=odcs-agent-dev
```

This ensures all AWS CLI commands use the correct profile.

## Terraform Authentication

### Terraform Login Alias

The project includes a convenient alias for Terraform authentication:

```bash
tflogin
```

This alias is defined in your `.zshrc` and executes:

```bash
eval $(aws configure export-credentials --profile odcs-agent-dev --format env)
```

**Important**: You must run `tflogin` before executing any Terraform commands. This exports temporary AWS credentials as environment variables that Terraform can use.

## Complete Workflow

### For AWS CLI Operations

```bash
# 1. Login to AWS SSO
aws sso login --profile odcs-agent-dev

# 2. Set the profile
export AWS_PROFILE=odcs-agent-dev

# 3. Verify authentication
aws sts get-caller-identity
```

### For Terraform Operations

```bash
# 1. Login to AWS SSO (if not already logged in)
aws sso login --profile odcs-agent-dev

# 2. Export credentials for Terraform
tflogin

# 3. Navigate to infrastructure directory
cd infrastructure/environments/dev  # or staging, prod

# 4. Run Terraform commands
terraform init
terraform plan
terraform apply
```

## Common Issues and Solutions

### Issue: "Error loading SSO Token"

**Solution**: Your SSO session has expired. Run:

```bash
aws sso login --profile odcs-agent-dev
```

### Issue: Terraform can't authenticate

**Solution**: Run `tflogin` to export credentials:

```bash
tflogin
```

### Issue: "No valid credential sources found"

**Solution**: Ensure you've completed both steps:

```bash
aws sso login --profile odcs-agent-dev
tflogin
```

## Session Management

- **SSO sessions expire** after a period of inactivity (typically 8-12 hours)
- **Terraform credentials expire** after 1 hour
- When credentials expire, re-run the authentication commands

## Quick Reference

| Task            | Command                                    |
| --------------- | ------------------------------------------ |
| AWS SSO Login   | `aws sso login --profile odcs-agent-dev`  |
| Set AWS Profile | `export AWS_PROFILE=odcs-agent-dev`       |
| Terraform Login | `tflogin`                                  |
| Verify AWS Auth | `aws sts get-caller-identity`              |
| Check Profile   | `echo $AWS_PROFILE`                        |

## Best Practices

1. **Always authenticate before starting work**:

   ```bash
   aws sso login --profile odcs-agent-dev
   export AWS_PROFILE=odcs-agent-dev
   tflogin
   ```

2. **Re-authenticate when switching contexts** (different terminal, after long breaks)

3. **Verify authentication** before running critical operations:

   ```bash
   aws sts get-caller-identity
   ```

4. **Keep credentials secure**: Never commit AWS credentials to version control

## Environment-Specific Profiles

The project uses the `odcs-agent-dev` profile for development. For other environments:

- **Development**: `odcs-agent-dev`
- **Staging**: `odcs-agent-staging` (if configured)
- **Production**: `odcs-agent-prod` (if configured)

Adjust the profile name in commands accordingly for different environments.

## ODCS Agent Specific Services

### Required AWS Services
- **Bedrock**: For LLM inference (Claude models)
- **S3**: For ODCS template and knowledge base storage
- **ECS Fargate**: For Streamlit application hosting
- **OpenSearch**: For vector search (production RAG)
- **CloudWatch**: For logging and monitoring

### IAM Permissions for ODCS Agent
```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Effect": "Allow",
      "Action": [
        "bedrock:InvokeModel",
        "bedrock:InvokeModelWithResponseStream"
      ],
      "Resource": "arn:aws:bedrock:*:*:foundation-model/*"
    },
    {
      "Effect": "Allow",
      "Action": [
        "s3:GetObject",
        "s3:PutObject",
        "s3:ListBucket"
      ],
      "Resource": [
        "arn:aws:s3:::odcs-agent-*",
        "arn:aws:s3:::odcs-agent-*/*"
      ]
    }
  ]
}
```
