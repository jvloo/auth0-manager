# Quick Start Guide

Get Auth0 Manager up and running in 5 minutes!

## Prerequisites

- Python 3.8 or higher
- Auth0 account with Management API access
- Machine-to-Machine application in Auth0

## Step 1: Installation (1 minute)

```bash
# Clone the repository
git clone https://github.com/xavierloo/auth0-manager.git
cd auth0-manager

# Install dependencies
pip install -r requirements.txt
```

## Step 2: Get Auth0 Credentials (2 minutes)

1. Log in to [Auth0 Dashboard](https://manage.auth0.com)
2. Go to **Applications** → **APIs** → **Auth0 Management API**
3. Click **Machine to Machine Applications** tab
4. Find your application or create a new one
5. Note down:
   - **Domain**: `your-tenant.auth0.com`
   - **Client ID**: Found in application settings
   - **Client Secret**: Found in application settings

## Step 3: Launch Auth0 Manager (30 seconds)

```bash
python run.py
```

## Step 4: Connect to Auth0 (1 minute)

1. The connection dialog appears automatically
2. Enter your credentials:
   - **Domain**: `your-tenant.auth0.com`
   - **Client ID**: Your M2M app client ID
   - **Client Secret**: Your M2M app client secret
3. Click **Test Connection** to verify
4. Click **Connect** to establish connection

## Step 5: Start Managing (30 seconds)

Once connected, you can:

### View Users
1. Click the **Users** tab
2. Click **Refresh** to load all users
3. Use the search box to filter users

### Search for Specific Users
1. Select search type: **Wildcard**, **Regex**, or **Lucene**
2. Enter search pattern (e.g., `*@gmail.com`)
3. Click **Search**

### Perform Bulk Operations
1. Select users by clicking checkboxes
2. Choose an action:
   - **Export** - Save to CSV/JSON
   - **Block/Unblock** - Manage access
   - **Verify** - Set email verification
   - **Delete** - Remove users

### Manage Organizations
1. Click the **Organizations** tab
2. Click **Scan** to load organizations
3. Click **Find Empty** to identify empty orgs
4. Select organizations and choose actions

## 🎯 Common Tasks

### Export All Users
```
Users Tab → Select All → Export → Choose Format → Save
```

### Delete Test Accounts
```
Users Tab → Search "*test*" → Select All → Delete → Confirm
```

### Clean Empty Organizations
```
Organizations Tab → Scan → Select Empty → Delete → Confirm
```

## ⚡ Keyboard Shortcuts

- **Ctrl+K** - Connect to Auth0
- **F5** - Refresh current data
- **Ctrl+A** - Select all items
- **Ctrl+D** - Deselect all items
- **Ctrl+F** - Focus search
- **Ctrl+E** - Export data

## 🔒 Safety Features

- **Confirmation Dialogs** - All destructive operations require confirmation
- **Dry Run Mode** - Preview changes before applying
- **Progress Tracking** - Monitor operations with ability to cancel
- **Visual Indicators** - Color-coded status for users and organizations

## 📊 Visual Indicators

- 🔵 **Blue** - Selected items
- 🔴 **Red** - Blocked users or errors
- 🟠 **Orange** - Unverified users
- 🟢 **Green** - Successful operations
- ⚪ **Gray** - Excluded or disabled items

## 🆘 Need Help?

- **Search Help** - Click the Help button next to search
- **Documentation** - See [full documentation](README.md)
- **Auth0 Setup** - See [Auth0 Setup Guide](AUTH0_SETUP.md)
- **Troubleshooting** - See [Troubleshooting Guide](TROUBLESHOOTING.md)

## 🚀 Next Steps

Now that you're connected:

1. **Explore Features** - Try different search modes and filters
2. **Test Safely** - Use dry-run mode before bulk operations
3. **Export Data** - Create backups before major changes
4. **Read Guides** - Check specific guides for advanced features

---

**Pro Tip:** Start with read-only operations (search, export) before performing modifications (delete, block) to familiarize yourself with the interface.

---

Copyright © 2025 Xavier Loo | [projects.xavierloo.com](https://projects.xavierloo.com)