# Complete Auth0 Setup Guide

This guide walks you through setting up Auth0 for use with Auth0 Manager, from creating an account to configuring all necessary permissions.

## Table of Contents
1. [Creating an Auth0 Account](#creating-an-auth0-account)
2. [Setting Up a Machine-to-Machine Application](#setting-up-a-machine-to-machine-application)
3. [Configuring API Permissions (Scopes)](#configuring-api-permissions-scopes)
4. [Getting Your Credentials](#getting-your-credentials)
5. [Testing Your Setup](#testing-your-setup)
6. [Troubleshooting](#troubleshooting)

---

## Creating an Auth0 Account

If you don't have an Auth0 account yet:

1. Go to [auth0.com](https://auth0.com)
2. Click **Sign Up** (free tier available)
3. Choose your region (US, EU, AU, JP)
4. Create your tenant:
   - Tenant Domain: `your-company.auth0.com`
   - Region: Choose closest to your users
   - Environment: Development (for testing)

## Setting Up a Machine-to-Machine Application

Auth0 Manager requires a Machine-to-Machine (M2M) application to access the Management API.

### Step 1: Create the Application

1. Log in to [Auth0 Dashboard](https://manage.auth0.com)
2. Navigate to **Applications** in the left sidebar
3. Click **Create Application**
4. Configure:
   - **Name**: `Auth0 Manager` (or any descriptive name)
   - **Application Type**: Select **Machine to Machine Applications**
5. Click **Create**

### Step 2: Authorize the Management API

1. After creation, you'll see "Authorize Machine to Machine Application"
2. Select **Auth0 Management API**
3. Click **Authorize**

## Configuring API Permissions (Scopes)

Scopes determine what operations Auth0 Manager can perform. 

### Step 1: Access Scope Configuration

1. Go to **Applications** → **APIs**
2. Click on **Auth0 Management API**
3. Select **Machine to Machine Applications** tab
4. Find your application and click the dropdown arrow (▼)

### Step 2: Select Required Scopes

Check the following scopes for full functionality:

#### Essential User Management Scopes
- ✅ `read:users` - View user profiles
- ✅ `read:user_idp_tokens` - View user identity provider tokens
- ✅ `update:users` - Update user profiles (block, verify)
- ✅ `delete:users` - Delete users
- ✅ `create:user_tickets` - Create password reset tickets

#### Essential Organization Scopes
- ✅ `read:organizations` - View organizations
- ✅ `update:organizations` - Update organization settings
- ✅ `delete:organizations` - Delete organizations
- ✅ `read:organization_members` - View organization members
- ✅ `create:organization_members` - Add members to organizations
- ✅ `delete:organization_members` - Remove members from organizations

#### Optional but Recommended Scopes
- ✅ `read:roles` - View roles
- ✅ `read:rules` - View rules
- ✅ `read:logs` - View logs for auditing
- ✅ `read:users_app_metadata` - View user app metadata
- ✅ `update:users_app_metadata` - Update user app metadata

### Step 3: Save Scope Selection

1. After selecting all needed scopes, click **Update**
2. The scopes are now authorized for your application

### Understanding Scope Limitations

Different scopes enable different features:

| Feature | Required Scopes |
|---------|----------------|
| View Users | `read:users` |
| Search Users | `read:users` |
| Export Users | `read:users` |
| Block/Unblock Users | `update:users` |
| Verify Emails | `update:users` |
| Delete Users | `delete:users` |
| View Organizations | `read:organizations` |
| View Org Members | `read:organization_members` |
| Delete Organizations | `delete:organizations` |

## Getting Your Credentials

### Step 1: Find Your Domain

1. Look at your Auth0 Dashboard URL
2. Your domain is the first part: `your-tenant.auth0.com`
3. Or find it in **Settings** → **General**

### Step 2: Get Client Credentials

1. Go to **Applications** → Your M2M Application
2. In the **Settings** tab, find:
   - **Domain**: `your-tenant.auth0.com`
   - **Client ID**: A long alphanumeric string
   - **Client Secret**: Click to reveal (keep this secret!)

### Step 3: Save Credentials Securely

⚠️ **Security Warning**: Never share or commit your Client Secret!

Store credentials securely:
- Use a password manager
- Store in environment variables
- Never commit to version control

Example `.env` file (add to `.gitignore`):
```env
AUTH0_DOMAIN=your-tenant.auth0.com
AUTH0_CLIENT_ID=your_client_id_here
AUTH0_CLIENT_SECRET=your_client_secret_here
```

## Testing Your Setup

### Method 1: Test in Auth0 Manager

1. Launch Auth0 Manager:
   ```bash
   python run.py
   ```

2. Enter your credentials in the connection dialog

3. Click **Test Connection**

4. If successful, you'll see "Connection successful!"

### Method 2: Test with cURL

Test your credentials directly:

```bash
curl --request POST \
  --url https://YOUR_DOMAIN/oauth/token \
  --header 'content-type: application/json' \
  --data '{
    "client_id":"YOUR_CLIENT_ID",
    "client_secret":"YOUR_CLIENT_SECRET",
    "audience":"https://YOUR_DOMAIN/api/v2/",
    "grant_type":"client_credentials"
  }'
```

Success response:
```json
{
  "access_token": "eyJ0eXAi...",
  "scope": "read:users update:users ...",
  "expires_in": 86400,
  "token_type": "Bearer"
}
```

## Troubleshooting

### Common Issues and Solutions

#### 1. "Insufficient Scope" Error

**Problem**: Operation fails with insufficient scope error

**Solution**:
1. Return to Auth0 Dashboard
2. Add missing scopes to your M2M application
3. Update and reconnect

#### 2. "Invalid Client" Error

**Problem**: Authentication fails with invalid client

**Solution**:
- Verify Client ID is correct
- Ensure Client Secret is correct (no extra spaces)
- Check application is not disabled

#### 3. "Access Denied" Error

**Problem**: Cannot access Management API

**Solution**:
1. Verify M2M application is authorized for Management API
2. Check API is enabled in your tenant
3. Ensure application is active

#### 4. Rate Limiting

**Problem**: Too many requests error

**Solution**:
- Auth0 has rate limits (varies by plan)
- Free tier: 1,000 requests per minute
- Implement pagination for large datasets
- Add delays between bulk operations

### Verifying Permissions

To check what scopes your token has:

1. In Auth0 Manager, after connecting
2. Go to Settings tab
3. View "Available Scopes" section
4. Compare with required scopes

### Getting Help

If you're still having issues:

1. **Check Auth0 Status**: [status.auth0.com](https://status.auth0.com)
2. **Auth0 Documentation**: [auth0.com/docs](https://auth0.com/docs)
3. **Auth0 Community**: [community.auth0.com](https://community.auth0.com)
4. **Contact Author**: projects@xavierloo.com

## Best Practices

### Security
- ✅ Rotate Client Secret regularly
- ✅ Use separate M2M apps for different environments
- ✅ Limit scopes to minimum required
- ✅ Monitor API usage in Auth0 Dashboard
- ✅ Enable MFA on your Auth0 account

### Organization
- ✅ Name M2M apps descriptively
- ✅ Document which apps are used where
- ✅ Regular audit of permissions
- ✅ Remove unused applications

### Performance
- ✅ Use pagination for large datasets
- ✅ Implement caching where appropriate
- ✅ Batch operations when possible
- ✅ Monitor rate limit usage

## Next Steps

Now that Auth0 is configured:

1. **Connect Auth0 Manager** - Use your credentials to connect
2. **Test Operations** - Start with read-only operations
3. **Review Security** - Ensure proper access controls
4. **Plan Bulk Operations** - Use dry-run mode first

---

**Need more help?** Contact: projects@xavierloo.com

Copyright © 2025 Xavier Loo | [projects.xavierloo.com](https://projects.xavierloo.com)