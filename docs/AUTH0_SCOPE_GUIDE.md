# Auth0 Scope Configuration Guide

A comprehensive guide for configuring Auth0 Management API scopes for Machine-to-Machine applications.

## Table of Contents
- [Overview](#overview)
- [Finding Where to Add Scopes](#finding-where-to-add-scopes)
- [Required Scopes for Auth0 Manager](#required-scopes-for-auth0-manager)
- [Visual Guide](#visual-guide)
- [Troubleshooting](#troubleshooting)
- [Alternative Methods](#alternative-methods)

## Overview

Scopes define what operations your Machine-to-Machine (M2M) application can perform via the Auth0 Management API. Without proper scopes, Auth0 Manager features will be limited or disabled.

## Finding Where to Add Scopes

### Method 1: Through the API Section (Recommended)

1. **Login to Auth0 Dashboard**
   - Navigate to: https://manage.auth0.com/
   - Select your tenant

2. **Navigate to APIs**
   - In the left sidebar: **Applications** → **APIs**
   - Not the "Applications" submenu, but the "APIs" section

3. **Select Auth0 Management API**
   - Look for **"Auth0 Management API"**
   - URL format: `https://YOUR-TENANT.auth0.com/api/v2/`
   - Click to open

4. **Open Machine to Machine Applications Tab**
   - You'll see tabs: Settings, Machine to Machine Applications, Test, etc.
   - Click **"Machine to Machine Applications"**

5. **Find Your Application**
   - Locate your M2M application in the list
   - It shows with Authorized/Not Authorized status
   - Match by name or Client ID

6. **Expand Scope Selection** ⚠️ **IMPORTANT STEP**
   - Click the **dropdown arrow** (▼, ⌄, or >) next to your application
   - This reveals the scope selection panel
   - Without expanding, you won't see scope options

7. **Select Required Scopes**
   - Check the boxes for needed scopes
   - Scroll through the list carefully
   - Multiple selections allowed

8. **Save Changes**
   - Click the **"Update"** button at the bottom
   - Wait for confirmation message
   - Changes apply immediately

### Method 2: Through the Application Settings

1. **Navigate to Applications**
   - Sidebar: **Applications** → **Applications**

2. **Open Your M2M Application**
   - Find your application by name
   - Click to open settings

3. **Access APIs Tab**
   - Navigate to the **"APIs"** tab
   - Shows authorized APIs

4. **Manage Scopes**
   - Find **"Auth0 Management API"**
   - Click expand arrow
   - Select scopes
   - Click **"Update"**

## Required Scopes for Auth0 Manager

### Essential Scopes for Full Functionality

#### User Management
| Scope | Purpose | Required |
|-------|---------|----------|
| `read:users` | View user profiles | ✅ Yes |
| `read:user_idp_tokens` | View identity provider tokens | ⚠️ Optional |
| `update:users` | Update users (block, verify) | ✅ Yes |
| `delete:users` | Delete users | ✅ Yes |
| `create:user_tickets` | Password reset tickets | ⚠️ Optional |

#### Organization Management
| Scope | Purpose | Required |
|-------|---------|----------|
| `read:organizations` | View organizations | ✅ Yes |
| `update:organizations` | Update organization settings | ⚠️ Optional |
| `delete:organizations` | Delete organizations | ✅ Yes |
| `read:organization_members` | View organization members | ✅ Yes |
| `create:organization_members` | Add members | ⚠️ Optional |
| `delete:organization_members` | Remove members | ⚠️ Optional |

#### Additional Useful Scopes
| Scope | Purpose | Required |
|-------|---------|----------|
| `read:logs` | View audit logs | ⚠️ Optional |
| `read:roles` | View user roles | ⚠️ Optional |
| `read:rules` | View rules configuration | ⚠️ Optional |
| `read:users_app_metadata` | View app metadata | ⚠️ Optional |
| `update:users_app_metadata` | Update app metadata | ⚠️ Optional |

### Minimum Scopes for Basic Operation

For basic Auth0 Manager functionality, you need at least:
- `read:users` - To view users
- `read:organizations` - To view organizations
- `read:organization_members` - To count organization members

## Visual Guide

### What to Look For

#### The Expand Arrow
The expand control appears as one of these:
- `▼` or `▲` (Triangle arrows)
- `⌄` or `˄` (Chevron arrows)  
- `>` or `<` (Angle brackets)
- `+` or `-` (Plus/minus signs)
- Text saying "Show scopes" or "Manage scopes"

#### Scope List Appearance
When expanded, you'll see checkboxes:
```
☐ create:users
☑ read:users          <- Checked
☐ update:users
☑ delete:users        <- Checked
☐ read:user_idp_tokens
... (more scopes)
```

#### Update Button Location
- Usually at the bottom of the scope list
- May say: "Update", "Save", "Apply Changes"
- Blue or green colored button
- Only enabled when changes are made

## Troubleshooting

### "I don't see the expand arrow"

**Solutions:**
1. Ensure you're in **"Machine to Machine Applications"** tab
2. Try clicking directly on the application row
3. Look for a gear/settings icon (⚙️)
4. Try a different browser
5. Clear browser cache

### "My application isn't listed"

**Solutions:**
1. Application might not be authorized yet
2. Click **"Authorize"** button first
3. Check you're viewing the correct API
4. Verify application type is Machine-to-Machine

### "Update button is disabled/missing"

**Solutions:**
1. Make at least one scope change
2. Check your Auth0 account permissions
3. Ensure you're an admin or have sufficient privileges
4. Try refreshing the page

### "Scopes don't appear after updating"

**Solutions:**
1. Wait 30 seconds for propagation
2. Disconnect and reconnect in Auth0 Manager
3. Clear Auth0 Manager's token cache
4. Generate new Client Secret if needed

### "Getting 'Insufficient Scope' errors"

**Solutions:**
1. Double-check all required scopes are selected
2. Verify scopes were saved (check again)
3. Regenerate access token
4. Check token contents at [jwt.io](https://jwt.io)

## Alternative Methods

### Using Auth0 CLI

```bash
# Install Auth0 CLI
npm install -g auth0-cli

# Login
auth0 login

# List current scopes
auth0 apps show YOUR_CLIENT_ID

# Update scopes (interactive)
auth0 apps update YOUR_CLIENT_ID
```

### Using Management API Directly

```bash
# Step 1: Get access token
curl --request POST \
  --url https://YOUR-TENANT.auth0.com/oauth/token \
  --header 'content-type: application/json' \
  --data '{
    "client_id":"YOUR_CLIENT_ID",
    "client_secret":"YOUR_CLIENT_SECRET",
    "audience":"https://YOUR-TENANT.auth0.com/api/v2/",
    "grant_type":"client_credentials"
  }'

# Step 2: Update client grant scopes
curl --request PATCH \
  --url https://YOUR-TENANT.auth0.com/api/v2/client-grants/GRANT_ID \
  --header 'authorization: Bearer YOUR_ACCESS_TOKEN' \
  --header 'content-type: application/json' \
  --data '{
    "scope": [
      "read:users",
      "update:users", 
      "delete:users",
      "read:organizations",
      "delete:organizations",
      "read:organization_members"
    ]
  }'
```

### Using Auth0 Terraform Provider

```hcl
resource "auth0_client_grant" "my_client_grant" {
  client_id = auth0_client.my_client.id
  audience  = "https://${var.auth0_domain}/api/v2/"
  
  scope = [
    "read:users",
    "update:users",
    "delete:users",
    "read:organizations",
    "delete:organizations",
    "read:organization_members"
  ]
}
```

## Best Practices

### Security Recommendations

1. **Principle of Least Privilege**
   - Only grant scopes actually needed
   - Start with read-only scopes
   - Add write scopes as needed

2. **Regular Audits**
   - Review granted scopes quarterly
   - Remove unused scopes
   - Document why each scope is needed

3. **Environment Separation**
   - Use different M2M apps for dev/staging/prod
   - Limit production scopes more strictly
   - Test with broader scopes in development

### Scope Management Tips

1. **Document Your Scopes**
   ```yaml
   # scopes.yaml
   production:
     - read:users      # View user list
     - update:users    # Block/unblock users
     - delete:users    # Remove users
   
   development:
     - all_scopes      # Full access for testing
   ```

2. **Monitor Scope Usage**
   - Check Auth0 logs for scope-related errors
   - Track which features use which scopes
   - Alert on unauthorized scope attempts

3. **Plan for Growth**
   - Consider future features when selecting scopes
   - But don't over-provision unnecessarily
   - Review scopes when adding new features

## Quick Reference

### Copy-Paste Scope Lists

**Minimum for Auth0 Manager:**
```
read:users
read:organizations
read:organization_members
```

**Recommended for Full Features:**
```
read:users
update:users
delete:users
read:user_idp_tokens
read:organizations
update:organizations
delete:organizations
read:organization_members
```

**Complete User Management:**
```
read:users
create:users
update:users
delete:users
read:user_idp_tokens
create:user_tickets
read:users_app_metadata
update:users_app_metadata
```

## Need Help?

If you're still having issues with scopes:

1. **Check Auth0 Status**: [status.auth0.com](https://status.auth0.com)
2. **Auth0 Documentation**: [auth0.com/docs/api/management/v2](https://auth0.com/docs/api/management/v2)
3. **Contact Support**: projects@xavierloo.com
4. **Community Forum**: [community.auth0.com](https://community.auth0.com)

---

**Author:** Xavier Loo  
**Email:** projects@xavierloo.com  
**Website:** [projects.xavierloo.com](https://projects.xavierloo.com)  
**Last Updated:** 2025

Copyright © 2025 Xavier Loo | Licensed under MIT