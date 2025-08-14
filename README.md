# Auth0 Manager

An open-source GUI application for managing Auth0 users and organizations. Simple, no-code solution for Auth0 administration.

<div align="center">
  
**Author:** Xavier Loo | **Email:** projects@xavierloo.com | **Website:** [projects.xavierloo.com](https://projects.xavierloo.com)  
**Copyright © 2025 Xavier Loo**

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Python 3.8+](https://img.shields.io/badge/Python-3.8%2B-blue.svg)](https://www.python.org/downloads/)

</div>

## About

Auth0 Manager is a simple GUI tool for managing Auth0 users and organizations without writing code. It provides an easy-to-use interface for common Auth0 administration tasks.

## Features

- **User Management**: Search, view, export, and manage users
- **Organization Management**: View and manage organizations  
- **Bulk Operations**: Process multiple items at once
- **Search**: Wildcard, regex, and Lucene query support
- **Export**: Save data as JSON or CSV
- **Rate Limiting**: Automatic API limit handling
- **Caching**: Reduces unnecessary API calls

## Quick Start

### Prerequisites

- Python 3.8 or higher
- Auth0 Management API credentials
- Supported on Windows, macOS, and Linux

### Installation

1. Clone the repository:
```bash
git clone https://github.com/yourusername/auth0-manager.git
cd auth0-manager
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

3. Run the application:
```bash
python run.py
```

### Auth0 Setup

1. Create a Machine-to-Machine application in Auth0
2. Grant necessary Management API scopes
3. Copy your domain, client ID, and client secret
4. Enter credentials when connecting in the app

## Documentation

- [Quick Start Guide](docs/QUICK_START.md)
- [Auth0 Setup Guide](docs/AUTH0_SETUP.md)
- [User Guide](docs/USER_MANAGEMENT.md)
- [API Documentation](docs/API_REFERENCE.md)

## Project Structure

```
auth0-manager/
├── run.py                 # Main entry point
├── core/                  # Core functionality
│   ├── auth_manager.py    # Auth0 API client
│   └── models.py          # Data models
├── ui/                    # User interface
│   ├── main_window_pro.py # Main window
│   ├── styles.py          # UI styles
│   └── tabs/              # UI tabs
├── utils/                 # Utilities
├── config/                # Configuration
└── docs/                  # Documentation
```

## Contributing

Contributions are welcome! Please read [CONTRIBUTING.md](CONTRIBUTING.md) for details.

## License

This project is licensed under the MIT License - see [LICENSE.md](LICENSE.md) for details.

## Support

If you find this project helpful, consider buying me a coffee!

<a href="https://www.buymeacoffee.com/xavierloo" target="_blank">
  <img src="https://cdn.buymeacoffee.com/buttons/v2/default-yellow.png" alt="Buy Me A Coffee" style="height: 60px !important;width: 217px !important;" >
</a>

## Contact

- **Author**: Xavier Loo
- **Email**: projects@xavierloo.com
- **Website**: [projects.xavierloo.com](https://projects.xavierloo.com)

---

© 2025 Xavier Loo. All rights reserved.