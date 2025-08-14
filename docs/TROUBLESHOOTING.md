# Troubleshooting Guide

Solutions to common issues with Auth0 Manager.

## Table of Contents
1. [Connection Issues](#connection-issues)
2. [Permission Errors](#permission-errors)
3. [Search Problems](#search-problems)
4. [Operation Failures](#operation-failures)
5. [Performance Issues](#performance-issues)
6. [UI/Display Issues](#ui-display-issues)
7. [Data Issues](#data-issues)
8. [Error Messages](#error-messages)

---

## Connection Issues

### Cannot Connect to Auth0

**Symptoms:**
- "Connection failed" error
- "Invalid credentials" message
- Timeout errors

**Solutions:**

1. **Verify Domain Format:**
   ```
   ✅ Correct: your-tenant.auth0.com
   ❌ Wrong: https://your-tenant.auth0.com
   ❌ Wrong: your-tenant.auth0.com/
   ```

2. **Check Credentials:**
   - No extra spaces in Client ID/Secret
   - Client Secret not expired
   - Application not disabled

3. **Test Connection Manually:**
   ```bash
   curl -X POST https://YOUR_DOMAIN/oauth/token \
     -H 'Content-Type: application/json' \
     -d '{
       "client_id":"YOUR_CLIENT_ID",
       "client_secret":"YOUR_CLIENT_SECRET",
       "audience":"https://YOUR_DOMAIN/api/v2/",
       "grant_type":"client_credentials"
     }'
   ```

4. **Network Issues:**
   - Check internet connection
   - Verify firewall settings
   - Test VPN if required
   - Check proxy settings

### Connection Drops/Timeouts

**Symptoms:**
- Connection lost during operations
- "Token expired" errors
- Need to reconnect frequently

**Solutions:**

1. **Token Expiration:**
   - Auth0 Manager auto-refreshes tokens
   - If failing, reconnect manually
   - Check token lifetime in Auth0 settings

2. **Network Stability:**
   - Check connection stability
   - Reduce concurrent operations
   - Use wired connection if possible

## Permission Errors

### "Insufficient Scope" Error

**Symptoms:**
- Operations fail with scope error
- Features disabled/grayed out
- "403 Forbidden" responses

**Solutions:**

1. **Add Missing Scopes:**
   ```
   Auth0 Dashboard → APIs → Management API → 
   Machine to Machine Applications → Your App → 
   Select scopes → Update
   ```

2. **Required Scopes by Feature:**
   | Feature | Required Scope |
   |---------|---------------|
   | View Users | `read:users` |
   | Delete Users | `delete:users` |
   | Block Users | `update:users` |
   | View Organizations | `read:organizations` |
   | Delete Organizations | `delete:organizations` |

3. **Verify Current Scopes:**
   - In Auth0 Manager: Settings → View Scopes
   - Compare with required scopes
   - Add missing scopes in Auth0 Dashboard

### "Access Denied" Error

**Symptoms:**
- Cannot perform any operations
- All requests return 401/403
- "Unauthorized" messages

**Solutions:**

1. **Check Application Status:**
   - Ensure M2M app is active
   - Verify not suspended
   - Check API authorization

2. **Verify API Access:**
   - Management API enabled
   - Application authorized for API
   - Correct audience in token request

## Search Problems

### No Search Results

**Symptoms:**
- Search returns empty
- Known users not found
- Filters not working

**Solutions:**

1. **Check Search Syntax:**
   ```
   Wildcard: *@domain.com (not @domain.com)
   Lucene: email:*@domain.com (not email:@domain.com)
   Regex: .*@domain\.com (escape special chars)
   ```

2. **Verify Field Names (Lucene):**
   ```
   ✅ Correct: email:john@example.com
   ❌ Wrong: mail:john@example.com
   ❌ Wrong: Email:john@example.com (case-sensitive)
   ```

3. **Clear Filters:**
   - Click "Clear" button
   - Refresh data (F5)
   - Try simpler search

### Search Too Slow

**Symptoms:**
- Long search times
- UI freezes during search
- Timeout errors

**Solutions:**

1. **Optimize Queries:**
   ```
   Fast: email:john@example.com
   Slower: email:*john*
   Slowest: *john*
   ```

2. **Use Specific Fields:**
   ```
   Better: email:*@company.com
   Worse: *@company.com
   ```

3. **Limit Results:**
   - Add more filters
   - Use date ranges
   - Search in batches

## Operation Failures

### Bulk Operations Fail

**Symptoms:**
- Some items fail in bulk operation
- "Partial success" messages
- Inconsistent results

**Solutions:**

1. **Check Individual Permissions:**
   - Some users may be protected
   - System accounts cannot be deleted
   - Check user metadata for restrictions

2. **Handle Rate Limits:**
   - Reduce batch size
   - Add delays between operations
   - Check rate limit headers

3. **Retry Failed Items:**
   - Note failed items from report
   - Select only failed items
   - Retry operation

### Delete Operations Not Working

**Symptoms:**
- Users not deleted
- Organizations remain after deletion
- No error but no effect

**Solutions:**

1. **Verify Permissions:**
   - Need `delete:users` scope
   - Need `delete:organizations` scope
   - Check token has correct scopes

2. **Check Constraints:**
   - Users may have dependencies
   - Organizations with members cannot be deleted
   - Some accounts protected by rules

3. **Use Force Delete (if available):**
   - Check for cascade options
   - Remove dependencies first
   - Try individual deletion

## Performance Issues

### Application Runs Slowly

**Symptoms:**
- Slow UI response
- Long loading times
- Freezing during operations

**Solutions:**

1. **Optimize Data Loading:**
   - Load smaller batches
   - Use pagination effectively
   - Clear old data regularly

2. **System Resources:**
   ```bash
   # Check Python version (3.8+ recommended)
   python --version
   
   # Check available memory
   # Windows: Task Manager
   # Mac/Linux: top or htop
   ```

3. **Reduce Concurrent Operations:**
   - Perform operations sequentially
   - Limit parallel API calls
   - Close unused tabs

### Large Dataset Issues

**Symptoms:**
- Cannot load all users
- Export fails for large data
- Memory errors

**Solutions:**

1. **Use Filtering:**
   - Never load all users at once
   - Filter by domain/date/status
   - Export in batches

2. **Batch Processing:**
   ```
   Instead of: Select all 50,000 users
   Better: 
   - Filter by domain: *@company.com (5,000 users)
   - Process per domain
   ```

3. **Increase Memory (if needed):**
   ```bash
   # Set Python memory limit higher
   python -X max_memory=4G run.py
   ```

## UI/Display Issues

### Elements Not Displaying

**Symptoms:**
- Missing buttons or fields
- Blank tabs
- Layout broken

**Solutions:**

1. **Refresh UI:**
   - Press F5 to refresh
   - Restart application
   - Clear and reload data

2. **Check Window Size:**
   - Minimum: 1200x700
   - Resize window
   - Check display scaling

3. **Reset Layout:**
   - View → Reset Layout
   - Delete settings file
   - Restart application

### Visual Indicators Not Working

**Symptoms:**
- No color coding
- Selection not highlighted
- Status not visible

**Solutions:**

1. **Check Display Settings:**
   - Verify color mode
   - Check contrast settings
   - Try different theme

2. **Refresh Display:**
   - Clear selection
   - Reselect items
   - Refresh data view

## Data Issues

### Missing Users/Organizations

**Symptoms:**
- Known items not showing
- Count mismatch
- Incomplete data

**Solutions:**

1. **Check Filters:**
   - Clear all filters
   - Remove search terms
   - Show all items

2. **Pagination:**
   - Check if viewing all pages
   - Increase page size
   - Use "Load All" if available

3. **Permissions:**
   - Verify read permissions
   - Check scope includes all data
   - Some items may be hidden by rules

### Data Not Updating

**Symptoms:**
- Changes not reflected
- Old data showing
- Refresh not working

**Solutions:**

1. **Force Refresh:**
   - Click Refresh button
   - Press F5
   - Disconnect and reconnect

2. **Clear Cache:**
   - Settings → Clear Cache
   - Restart application
   - Delete temp files

## Error Messages

### Common Errors and Solutions

| Error Message | Cause | Solution |
|--------------|-------|----------|
| "Invalid client" | Wrong credentials | Verify Client ID/Secret |
| "Insufficient scope" | Missing permissions | Add required scopes |
| "Rate limit exceeded" | Too many requests | Wait and retry |
| "Invalid domain" | Wrong domain format | Remove https:// prefix |
| "Token expired" | Session timeout | Reconnect to Auth0 |
| "Network error" | Connection issue | Check internet/firewall |
| "Invalid query" | Search syntax error | Check search format |
| "Access denied" | No permission | Check scopes and roles |
| "Not found" | Item doesn't exist | Refresh and verify |
| "Conflict" | Duplicate or constraint | Check for duplicates |

### Getting Error Details

1. **View Full Error:**
   - Click "Details" in error dialog
   - Check status bar for messages
   - View logs in Settings

2. **Enable Debug Mode:**
   ```bash
   # Run with debug logging
   python run.py --debug
   ```

3. **Check Logs:**
   - Location: `~/.auth0_manager/logs/`
   - Latest: `auth0_manager.log`
   - Errors: `errors.log`

## Getting Help

### Before Contacting Support

1. **Check Documentation:**
   - Read relevant guide
   - Search for error message
   - Try suggested solutions

2. **Gather Information:**
   - Error message (exact)
   - Steps to reproduce
   - Screenshot if UI issue
   - Auth0 Manager version
   - Python version
   - Operating system

3. **Test Isolation:**
   - Try different search
   - Test single operation
   - Use different credentials

### Contact Support

**Email:** projects@xavierloo.com

**Include:**
- Problem description
- Error messages
- Steps tried
- System information
- Screenshots (if applicable)

### Community Resources

- **Auth0 Community:** [community.auth0.com](https://community.auth0.com)
- **GitHub Issues:** Report bugs on GitHub
- **Auth0 Support:** For Auth0-specific issues

---

**Quick Fix Checklist:**

- [ ] Credentials correct?
- [ ] Scopes configured?
- [ ] Network connected?
- [ ] Data refreshed?
- [ ] Filters cleared?
- [ ] Application updated?
- [ ] Permissions verified?
- [ ] Rate limits checked?

---

Copyright © 2025 Xavier Loo | [projects.xavierloo.com](https://projects.xavierloo.com)