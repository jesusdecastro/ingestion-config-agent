# Quick SSL Certificate Fix

## TL;DR

```powershell
# 1. Export certificate from browser
# Chrome/Edge → https://pypi.org → Padlock → Certificate → Export as PEM
# Save to: C:\certs\corporate-cert.pem

# 2. Set environment variable
$env:REQUESTS_CA_BUNDLE = "C:\certs\corporate-cert.pem"

# 3. Run reingestion
.\make.ps1 reingest-kb

# 4. Restart server
.\make.ps1 server
```

## Make It Permanent

```powershell
# Set for all future sessions
[Environment]::SetEnvironmentVariable("REQUESTS_CA_BUNDLE", "C:\certs\corporate-cert.pem", "User")

# Restart PowerShell, then:
.\make.ps1 reingest-kb
```

## Still Not Working?

See full guide: `docs/development/ssl-certificate-setup.md`

Or ask IT for: "Corporate SSL certificate for Python/pip in PEM format"
