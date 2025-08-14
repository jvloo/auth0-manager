# Security Policy

## Overview

Auth0 Manager takes security seriously. This document outlines security practices, vulnerability reporting, and safe usage guidelines.

## Security Features

### Credential Protection
- ✅ **No hardcoded credentials** - All sensitive data must be provided at runtime
- ✅ **No credential storage** - Client secrets are never saved to disk
- ✅ **Memory-only secrets** - Sensitive data exists only in memory during session
- ✅ **Token auto-refresh** - Tokens are refreshed automatically without storing credentials

### Safe Operations
- ✅ **Confirmation dialogs** - All destructive operations require explicit confirmation
- ✅ **Dry-run mode** - Preview changes before applying them
- ✅ **Audit logging** - All operations are logged for review
- ✅ **Scope validation** - Operations are limited by granted Auth0 scopes

## Best Practices

### For Users

#### DO:
- ✅ Use environment variables for credentials
- ✅ Rotate client secrets regularly
- ✅ Use separate M2M apps for different environments
- ✅ Limit scopes to minimum required
- ✅ Enable MFA on your Auth0 account
- ✅ Review operation logs regularly
- ✅ Export data before bulk deletions

#### DON'T:
- ❌ Share client secrets with anyone
- ❌ Commit credentials to version control
- ❌ Use production credentials in development
- ❌ Grant unnecessary scopes
- ❌ Leave test accounts with admin privileges
- ❌ Ignore security warnings

### Secure Credential Management

#### Using Environment Variables (Recommended)
```bash
# Linux/Mac
export AUTH0_DOMAIN="your-tenant.auth0.com"
export AUTH0_CLIENT_ID="your_client_id"
export AUTH0_CLIENT_SECRET="your_client_secret"
python run.py

# Windows Command Prompt
set AUTH0_DOMAIN=your-tenant.auth0.com
set AUTH0_CLIENT_ID=your_client_id
set AUTH0_CLIENT_SECRET=your_client_secret
python run.py

# Windows PowerShell
$env:AUTH0_DOMAIN="your-tenant.auth0.com"
$env:AUTH0_CLIENT_ID="your_client_id"
$env:AUTH0_CLIENT_SECRET="your_client_secret"
python run.py
```

#### Using .env File (Development Only)
```bash
# Create .env file (NEVER commit this)
cp .env.example .env
# Edit .env with your credentials

# Add to .gitignore
echo ".env" >> .gitignore
```

#### Using Password Managers
- Store credentials in password manager
- Copy/paste when needed
- Clear clipboard after use

## Vulnerability Reporting

### Reporting Security Issues

⚠️ **IMPORTANT**: Do NOT report security vulnerabilities through public GitHub issues.

#### How to Report
1. **Email**: Send details to projects@xavierloo.com
2. **Subject**: Include "SECURITY" in the subject line
3. **Include**:
   - Description of the vulnerability
   - Steps to reproduce
   - Potential impact
   - Suggested fix (if any)

#### What to Expect
- **Acknowledgment**: Within 48 hours
- **Initial Assessment**: Within 1 week
- **Resolution Timeline**: Depends on severity
- **Credit**: Security researchers will be credited (unless anonymity requested)

### Security Update Process
1. Vulnerability reported and validated
2. Fix developed and tested
3. Security advisory prepared
4. Update released
5. Users notified via email/GitHub

## Known Security Considerations

### Rate Limiting
- Auth0 enforces rate limits
- Free tier: 1,000 requests/minute
- Bulk operations may hit limits
- Implement delays between operations

### Token Expiration
- Tokens expire after 24 hours (default)
- Auto-refresh implemented
- Manual reconnection may be needed

### Scope Limitations
- Operations limited by granted scopes
- Some features may be disabled
- Review required scopes in documentation

## Compliance

### GDPR Considerations
- Export user data for compliance
- Delete user data when required
- Audit trail for operations
- No unnecessary data retention

### Data Protection
- All API communications use HTTPS
- No local caching of sensitive data
- Minimal data exposure in logs
- Configurable log levels

## Security Checklist

### Before First Use
- [ ] Review Auth0 security best practices
- [ ] Create dedicated M2M application
- [ ] Grant minimum required scopes
- [ ] Set up secure credential storage
- [ ] Enable Auth0 audit logs

### Regular Security Tasks
- [ ] Rotate client secrets quarterly
- [ ] Review granted scopes monthly
- [ ] Audit operation logs weekly
- [ ] Update Auth0 Manager regularly
- [ ] Monitor for security advisories

### Before Major Operations
- [ ] Backup data (export)
- [ ] Test in non-production first
- [ ] Review operation scope
- [ ] Confirm correct environment
- [ ] Have rollback plan ready

## Secure Development

### For Contributors
- Never commit real credentials
- Use placeholders in examples
- Sanitize error messages
- Validate all inputs
- Follow OWASP guidelines

### Code Review Focus
- Credential handling
- Input validation
- Error message content
- Logging practices
- Dependency updates

## Dependencies

### Security Updates
Regular dependency updates for security:
```bash
# Check for updates
pip list --outdated

# Update specific package
pip install --upgrade package_name

# Update all packages
pip install --upgrade -r requirements.txt
```

### Known Dependencies
- `requests` - HTTP library (regularly updated)
- `tkinter` - GUI framework (built-in)
- Python 3.8+ - Language runtime

## Contact

### Security Team
**Email**: projects@xavierloo.com  
**Response Time**: 24-48 hours for security issues

### Resources
- [Auth0 Security](https://auth0.com/security)
- [OWASP Top 10](https://owasp.org/www-project-top-ten/)
- [Python Security](https://python.org/dev/security/)

## Acknowledgments

We thank the security researchers who help keep Auth0 Manager secure:
- (List will be updated as vulnerabilities are reported and fixed)

---

**Last Updated**: January 2025  
**Version**: 1.0.0  
**Author**: Xavier Loo  

Copyright © 2025 Xavier Loo | Licensed under MIT