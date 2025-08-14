# User Management Guide

Complete guide for managing Auth0 users with Auth0 Manager.

## Table of Contents
1. [Overview](#overview)
2. [Viewing Users](#viewing-users)
3. [Searching Users](#searching-users)
4. [User Operations](#user-operations)
5. [Bulk Operations](#bulk-operations)
6. [Export & Import](#export--import)
7. [Best Practices](#best-practices)

---

## Overview

The User Management module provides comprehensive tools for:
- Viewing and searching users
- Performing bulk operations
- Exporting user data
- Managing user status (block, verify)
- Deleting users safely

## Viewing Users

### Loading Users

1. Navigate to the **Users** tab
2. Click **Refresh** button or press **F5**
3. Users load with pagination (100 per page by default)

### Understanding the User Table

| Column | Description | Visual Indicators |
|--------|-------------|-------------------|
| ✓ | Selection checkbox | Blue when selected |
| ID | Unique user identifier | - |
| Email | User's email address | - |
| Name | User's display name | - |
| Created | Account creation date | - |
| Last Login | Most recent login | - |
| Verified | Email verification status | ✓ = Verified, ✗ = Unverified |
| Blocked | Account block status | Red text if blocked |

### Visual Status Indicators

- 🔵 **Blue Background** - Selected users
- 🔴 **Red Text** - Blocked users
- 🟠 **Orange Text** - Unverified email addresses
- ⚪ **Gray Text** - Inactive or disabled accounts

## Searching Users

Auth0 Manager offers three powerful search modes:

### 1. Wildcard Search (Simplest)

Use `*` and `?` for pattern matching:

**Examples:**
- `*@gmail.com` - All Gmail users
- `john*` - Users starting with "john"
- `*smith*` - Users containing "smith"
- `test?user` - Matches "test1user", "testAuser"

**When to use:**
- Quick searches
- Domain filtering
- Partial name matches

### 2. Regex Search (Advanced)

Full regular expression support:

**Examples:**
- `^admin.*` - Users starting with "admin"
- `.*\d{4}@.*` - Emails with 4 digits
- `^[a-z]+@company\.com$` - Lowercase company emails
- `(john|jane)\.doe` - John Doe or Jane Doe

**When to use:**
- Complex pattern matching
- Validating email formats
- Finding specific patterns

### 3. Lucene Query (Most Powerful)

Field-specific searches with operators:

**Examples:**
```lucene
# Simple queries
email:john@example.com
name:"John Smith"
email:*@company.com

# Boolean operators
email:*@company.com AND email_verified:true
name:John OR name:Jane
NOT email:*test*

# Date ranges
created_at:[2024-01-01 TO 2024-12-31]
last_login:[NOW-30DAYS TO *]

# Complex queries
(email:*@company.com OR email:*@partner.com) AND email_verified:true AND NOT blocked:true
```

**Available fields:**
- `email` - Email address
- `name` - Full name
- `nickname` - Username
- `created_at` - Creation date
- `last_login` - Last login date
- `email_verified` - Verification status
- `blocked` - Block status
- `user_id` - Unique identifier

**When to use:**
- Precise filtering
- Date-based searches
- Complex boolean logic
- Multi-field queries

### Search Tips

1. **Start Simple** - Use wildcard for basic searches
2. **Preview Results** - Check count before bulk operations
3. **Use Quotes** - For exact phrases in Lucene
4. **Escape Special Characters** - In regex and Lucene
5. **Combine Filters** - Use AND/OR for complex criteria

## User Operations

### Individual User Actions

Right-click on any user for quick actions:
- View Details
- Edit Profile
- Block/Unblock
- Verify Email
- Reset Password
- Delete User

### Selecting Users

**Methods:**
- **Individual** - Click checkbox for each user
- **Range** - Shift+Click for range selection
- **All** - Click "Select All" button
- **Filtered** - Select all matching search results

### Status Management

#### Blocking Users
Prevents users from logging in:
1. Select users to block
2. Click **Block** button
3. Confirm action
4. Users marked with red indicator

#### Unblocking Users
Restore access:
1. Select blocked users
2. Click **Unblock** button
3. Confirm action
4. Red indicator removed

#### Email Verification
Mark emails as verified:
1. Select unverified users
2. Click **Verify** button
3. Confirm action
4. Verification status updated

## Bulk Operations

### Safety Features

Before any bulk operation:
1. **Preview affected users** - Review selection
2. **Confirmation dialog** - Explicit confirmation required
3. **Progress tracking** - Monitor operation progress
4. **Cancellation** - Stop operation if needed
5. **Result report** - Summary of successes/failures

### Bulk Delete

**Safe deletion process:**
1. Search/filter to find users
2. Select users to delete
3. Click **Delete** button
4. Review list in confirmation dialog
5. Type "DELETE" to confirm (for >10 users)
6. Monitor progress
7. Review results

**Important:**
- Deletions are permanent
- Cannot be undone
- Export users first as backup

### Bulk Block/Unblock

**Mass access control:**
1. Select multiple users
2. Choose Block or Unblock
3. Confirm operation
4. Progress shows "N of M processed"
5. Failed operations logged

### Bulk Email Verification

**Verify multiple emails:**
1. Select unverified users
2. Click **Verify** button
3. Confirm operation
4. Track progress
5. Review results

## Export & Import

### Exporting Users

#### Export Formats

**CSV Format:**
- Spreadsheet compatible
- Easy to edit
- Good for reports
- Smaller file size

**JSON Format:**
- Preserves all data
- Nested structures
- Good for backups
- Re-importable

#### Export Process

1. **Select Users:**
   - All users: Don't filter
   - Specific users: Select individually
   - Filtered: Apply search first

2. **Choose Export:**
   - Click **Export** button
   - Select format (CSV/JSON)
   - Choose save location
   - Name file descriptively

3. **Export Options:**
   - Include metadata
   - Include app metadata
   - Include roles
   - Include permissions

#### Export Templates

**Daily Backup:**
```
Filename: users_backup_2024_01_15.json
Format: JSON
Selection: All users
Options: Include all metadata
```

**Active Users Report:**
```
Filename: active_users_report.csv
Format: CSV
Search: last_login:[NOW-30DAYS TO *]
Fields: Email, Name, Last Login
```

**Unverified Users List:**
```
Filename: unverified_emails.csv
Format: CSV
Search: email_verified:false
Fields: Email, Name, Created Date
```

### Import Users (Via API)

While Auth0 Manager doesn't directly import, exported data can be imported via:
1. Auth0 Dashboard Import Extension
2. Management API scripts
3. Auth0 CLI tools

## Best Practices

### Daily Operations

✅ **DO:**
- Refresh data before operations
- Use filters to narrow scope
- Preview before bulk actions
- Export before deletions
- Document major changes

❌ **DON'T:**
- Delete without backup
- Ignore confirmation dialogs
- Perform bulk operations without filtering
- Share exported user data
- Leave test accounts active

### Search Optimization

1. **Start broad, then narrow:**
   ```
   *@company.com → *@company.com AND email_verified:true
   ```

2. **Use appropriate search mode:**
   - Wildcard for simple patterns
   - Regex for complex patterns
   - Lucene for field-specific queries

3. **Save common searches:**
   - Document frequently used queries
   - Create search templates
   - Share with team

### Performance Tips

**For Large Tenants (>10,000 users):**
- Use specific searches (avoid wildcards alone)
- Export in batches
- Perform operations during off-peak hours
- Monitor rate limits
- Use pagination effectively

**Query Performance:**
- ✅ Fast: `email:john@example.com`
- ✅ Fast: `user_id:auth0|123456`
- ⚠️ Slower: `email:*john*`
- ❌ Slowest: `*` (all users)

### Security Considerations

**Access Control:**
- Limit scope to necessary operations
- Rotate credentials regularly
- Audit bulk operations
- Monitor unusual patterns

**Data Protection:**
- Encrypt exported files
- Delete exports after use
- Limit export fields to necessary data
- Follow GDPR/privacy requirements

### Troubleshooting Common Issues

**Users not appearing:**
- Check search filters
- Refresh data (F5)
- Verify permissions/scopes
- Check pagination

**Search returns no results:**
- Verify search syntax
- Check field names in Lucene
- Escape special characters
- Try simpler query

**Bulk operation fails:**
- Check individual user permissions
- Verify API rate limits
- Review error messages
- Retry failed items only

## Advanced Techniques

### Custom Queries

**Find dormant accounts:**
```lucene
last_login:[* TO NOW-90DAYS] AND NOT blocked:true
```

**Find potential duplicates:**
```lucene
email:*@company.com | Group by name, look for similar names
```

**Find test accounts:**
```lucene
email:*test* OR email:*demo* OR name:*test*
```

### Automation Ideas

While Auth0 Manager is GUI-based, you can:
1. Schedule regular exports
2. Create operation templates
3. Document standard procedures
4. Build complementary scripts

## Quick Reference

### Keyboard Shortcuts
- **F5** - Refresh users
- **Ctrl+A** - Select all
- **Ctrl+D** - Deselect all
- **Ctrl+F** - Focus search
- **Delete** - Delete selected (with confirmation)

### Search Operators
| Operator | Wildcard | Regex | Lucene |
|----------|----------|-------|--------|
| Any chars | * | .* | * |
| Single char | ? | . | ? |
| Start with | pattern* | ^pattern | field:pattern* |
| End with | *pattern | pattern$ | - |
| Contains | \*pattern* | .*pattern.* | field:*pattern* |
| Exact | - | ^pattern$ | field:"exact phrase" |
| NOT | - | (?!pattern) | NOT field:value |
| OR | - | (a\|b) | field:a OR field:b |
| AND | - | - | field:a AND field:b |

---

**Need Help?** 
- Click the **Help** button in the Users tab
- Email: projects@xavierloo.com
- Website: [projects.xavierloo.com](https://projects.xavierloo.com)

Copyright © 2025 Xavier Loo