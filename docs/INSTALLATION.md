# Installation Guide

Complete installation instructions for Auth0 Manager on all platforms.

## Table of Contents
1. [System Requirements](#system-requirements)
2. [Windows Installation](#windows-installation)
3. [macOS Installation](#macos-installation)
4. [Linux Installation](#linux-installation)
5. [Verifying Installation](#verifying-installation)
6. [Troubleshooting](#troubleshooting)

---

## System Requirements

### Minimum Requirements
- **Python**: 3.8 or higher
- **Memory**: 512 MB RAM
- **Storage**: 100 MB free space
- **Display**: 1200x700 minimum resolution
- **Network**: Internet connection for Auth0 API

### Recommended Requirements
- **Python**: 3.10 or higher
- **Memory**: 2 GB RAM
- **Storage**: 500 MB free space
- **Display**: 1600x900 or higher
- **Network**: Stable broadband connection

## Windows Installation

### Step 1: Install Python

1. **Download Python:**
   - Go to [python.org/downloads](https://python.org/downloads)
   - Download Python 3.10 or later
   - Choose "Windows installer (64-bit)"

2. **Install Python:**
   - Run the installer
   - ✅ **CHECK** "Add Python to PATH" (Important!)
   - Click "Install Now"
   - Verify: Open Command Prompt and run:
   ```cmd
   python --version
   ```

### Step 2: Install Tkinter (if needed)

Tkinter usually comes with Python on Windows, but if missing:

```cmd
# Check if tkinter is installed
python -m tkinter

# If not installed, reinstall Python with tkinter
# Or install via pip:
pip install tk
```

### Step 3: Download Auth0 Manager

**Option A: Download ZIP**
1. Download from GitHub Releases
2. Extract to desired location (e.g., `C:\Auth0Manager`)

**Option B: Clone with Git**
```cmd
git clone https://github.com/xavierloo/auth0-manager.git
cd auth0-manager
```

### Step 4: Install Dependencies

```cmd
# Navigate to Auth0 Manager directory
cd C:\Path\To\auth0-manager

# Install required packages
pip install -r requirements.txt
```

### Step 5: Run Auth0 Manager

```cmd
# Run the application
python run.py
```

### Creating Desktop Shortcut (Windows)

1. Right-click on desktop → New → Shortcut
2. Location: `C:\Python310\python.exe "C:\Auth0Manager\run.py"`
3. Name: Auth0 Manager
4. Right-click shortcut → Properties → Change Icon (optional)

## macOS Installation

### Step 1: Install Python

**Option A: Using Homebrew (Recommended)**
```bash
# Install Homebrew if not installed
/bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"

# Install Python
brew install python@3.10

# Verify installation
python3 --version
```

**Option B: Download from Python.org**
1. Go to [python.org/downloads](https://python.org/downloads)
2. Download macOS installer
3. Run the installer

### Step 2: Install Tkinter

Tkinter is included with Python on macOS. If issues arise:

```bash
# For Homebrew Python
brew install python-tk@3.10

# Verify tkinter
python3 -m tkinter
```

### Step 3: Download Auth0 Manager

```bash
# Clone repository
git clone https://github.com/xavierloo/auth0-manager.git
cd auth0-manager
```

### Step 4: Install Dependencies

```bash
# Create virtual environment (recommended)
python3 -m venv venv
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

### Step 5: Run Auth0 Manager

```bash
python3 run.py
```

### Creating Application Bundle (macOS)

Create `Auth0Manager.command`:
```bash
#!/bin/bash
cd /path/to/auth0-manager
python3 run.py
```

Make executable:
```bash
chmod +x Auth0Manager.command
```

## Linux Installation

### Step 1: Install Python and Tkinter

**Ubuntu/Debian:**
```bash
# Update package list
sudo apt update

# Install Python and Tkinter
sudo apt install python3 python3-pip python3-tk

# Verify installation
python3 --version
python3 -m tkinter
```

**Fedora/RHEL/CentOS:**
```bash
# Install Python and Tkinter
sudo dnf install python3 python3-pip python3-tkinter

# Verify installation
python3 --version
```

**Arch Linux:**
```bash
# Install Python and Tkinter
sudo pacman -S python python-pip tk

# Verify installation
python --version
```

### Step 2: Download Auth0 Manager

```bash
# Clone repository
git clone https://github.com/xavierloo/auth0-manager.git
cd auth0-manager
```

### Step 3: Install Dependencies

```bash
# Create virtual environment (recommended)
python3 -m venv venv
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

### Step 4: Run Auth0 Manager

```bash
python3 run.py
```

### Creating Desktop Entry (Linux)

Create `~/.local/share/applications/auth0-manager.desktop`:
```ini
[Desktop Entry]
Version=1.0
Type=Application
Name=Auth0 Manager
Comment=Manage Auth0 users and organizations
Exec=python3 /path/to/auth0-manager/run.py
Icon=/path/to/auth0-manager/assets/icon.png
Terminal=false
Categories=Development;Utility;
```

## Verifying Installation

### Test Python Installation

```bash
# Check Python version
python --version  # or python3 --version

# Should show: Python 3.8.0 or higher
```

### Test Tkinter

```bash
# Test tkinter installation
python -m tkinter  # or python3 -m tkinter

# A small window should appear
```

### Test Dependencies

```bash
# List installed packages
pip list

# Should include:
# - requests (2.31.0 or higher)
# - Other dependencies from requirements.txt
```

### Test Auth0 Manager

```bash
# Run the application
python run.py

# Should open the Auth0 Manager window
```

## Troubleshooting

### Python Not Found

**Windows:**
- Ensure Python is in PATH
- Reinstall Python with "Add to PATH" checked
- Use full path: `C:\Python310\python.exe run.py`

**macOS/Linux:**
- Use `python3` instead of `python`
- Check installation: `which python3`
- Update PATH in `.bashrc` or `.zshrc`

### Tkinter Not Found

**Error:** `ModuleNotFoundError: No module named 'tkinter'`

**Windows:**
- Reinstall Python from python.org (includes tkinter)
- Or: `pip install tk`

**macOS:**
- `brew install python-tk@3.10`

**Linux:**
- Ubuntu: `sudo apt install python3-tk`
- Fedora: `sudo dnf install python3-tkinter`
- Arch: `sudo pacman -S tk`

### Import Errors

**Error:** `ImportError: No module named 'requests'`

**Solution:**
```bash
# Install missing dependencies
pip install -r requirements.txt

# Or install individually
pip install requests
```

### Permission Errors

**Windows:**
- Run as Administrator
- Check file permissions

**macOS/Linux:**
- Use `sudo` if needed (not recommended)
- Fix permissions: `chmod +x run.py`
- Use virtual environment

### Display Issues

**Linux (WSL/SSH):**
- Install X11 server (VcXsrv for Windows)
- Set DISPLAY variable:
  ```bash
  export DISPLAY=:0
  ```

**Headless Server:**
- Auth0 Manager requires GUI
- Use X11 forwarding: `ssh -X user@server`
- Or use VNC/Remote Desktop

### Virtual Environment Issues

**Create clean environment:**
```bash
# Remove old environment
rm -rf venv

# Create new environment
python3 -m venv venv

# Activate
# Windows: venv\Scripts\activate
# macOS/Linux: source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

## Advanced Installation

### Using pipx (Isolated Installation)

```bash
# Install pipx
python3 -m pip install --user pipx
python3 -m pipx ensurepath

# Install Auth0 Manager
pipx install git+https://github.com/xavierloo/auth0-manager.git
```

### Docker Installation

```dockerfile
# Dockerfile
FROM python:3.10-slim

RUN apt-get update && apt-get install -y \
    python3-tk \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app
COPY . .
RUN pip install -r requirements.txt

CMD ["python", "run.py"]
```

Build and run:
```bash
docker build -t auth0-manager .
docker run -it --rm \
    -e DISPLAY=$DISPLAY \
    -v /tmp/.X11-unix:/tmp/.X11-unix \
    auth0-manager
```

## Post-Installation

### First Run Checklist

- [ ] Python installed and in PATH
- [ ] Tkinter working (test window appears)
- [ ] Dependencies installed
- [ ] Application launches
- [ ] Can enter Auth0 credentials
- [ ] Can connect to Auth0

### Next Steps

1. **Get Auth0 Credentials** - See [Auth0 Setup Guide](AUTH0_SETUP.md)
2. **Quick Start** - See [Quick Start Guide](QUICK_START.md)
3. **Learn Features** - See [User Management Guide](USER_MANAGEMENT.md)

---

**Need Help?**
- Email: projects@xavierloo.com
- Documentation: [Full Documentation](README.md)
- Troubleshooting: [Troubleshooting Guide](TROUBLESHOOTING.md)

Copyright © 2025 Xavier Loo | [projects.xavierloo.com](https://projects.xavierloo.com)