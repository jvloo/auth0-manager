# Contributing to Auth0 Manager

Thank you for your interest in contributing to Auth0 Manager! This document provides guidelines and instructions for contributing to this project.

## Author & Maintainer

**Xavier Loo**  
Email: projects@xavierloo.com  
Website: [projects.xavierloo.com](https://projects.xavierloo.com)

## How to Contribute

### Reporting Issues

1. **Check existing issues** first to avoid duplicates
2. Use the issue templates when available
3. Provide clear and detailed information:
   - Steps to reproduce
   - Expected behavior
   - Actual behavior
   - Environment details (OS, Python version, etc.)
   - Error messages and logs

### Suggesting Enhancements

1. Check if the enhancement has already been suggested
2. Open a new issue with the "enhancement" label
3. Clearly describe:
   - The problem you're trying to solve
   - Your proposed solution
   - Alternative solutions you've considered

### Pull Requests

1. **Fork the repository** and create your branch from `main`
2. **Follow the coding standards** (see below)
3. **Add tests** for new functionality
4. **Update documentation** as needed
5. **Ensure all tests pass**
6. **Submit a pull request** with a clear description

## Development Setup

### Prerequisites

```bash
# Python 3.8 or higher
python --version

# Git
git --version
```

### Setting Up Development Environment

```bash
# Clone your fork
git clone https://github.com/yourusername/auth0-manager.git
cd auth0-manager

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r auth0_manager/requirements.txt

# Install development dependencies
pip install -e auth0_manager/.[dev]
```

## Coding Standards

### Python Style Guide

- Follow [PEP 8](https://www.python.org/dev/peps/pep-0008/)
- Use meaningful variable and function names
- Add docstrings to all functions, classes, and modules
- Keep functions focused and small
- Use type hints where appropriate

### Code Formatting

```bash
# Format code with black
black auth0_manager/

# Check code style with flake8
flake8 auth0_manager/

# Type checking with mypy
mypy auth0_manager/
```

### Docstring Format

```python
def function_name(param1: str, param2: int) -> bool:
    """Brief description of function.
    
    Longer description if needed.
    
    Args:
        param1: Description of param1
        param2: Description of param2
        
    Returns:
        Description of return value
        
    Raises:
        ExceptionType: When this exception occurs
    """
    pass
```

### Commit Messages

- Use clear and descriptive commit messages
- Start with a verb in present tense (Add, Fix, Update, etc.)
- Keep the first line under 50 characters
- Add detailed description after a blank line if needed

Examples:
```
Add user verification feature

Fix progress dialog cancellation bug

Update README with new installation instructions
```

## Testing

### Running Tests

```bash
# Run all tests
pytest

# Run with coverage
pytest --cov=auth0_manager

# Run specific test file
pytest tests/test_auth_manager.py

# Run with verbose output
pytest -v
```

### Writing Tests

- Place tests in the `tests/` directory
- Mirror the source code structure
- Use descriptive test names
- Test both success and failure cases
- Mock external dependencies (Auth0 API calls)

Example:
```python
def test_user_search_with_wildcard():
    """Test user search with wildcard pattern"""
    # Arrange
    client = MockAuth0Client()
    
    # Act
    results = client.search_users("*@example.com")
    
    # Assert
    assert len(results) > 0
    assert all("@example.com" in u.email for u in results)
```

## Documentation

### Code Documentation

- Add docstrings to all public modules, classes, and functions
- Keep documentation up-to-date with code changes
- Include examples in docstrings where helpful

### README Updates

When adding new features:
1. Update the Features section
2. Add usage examples
3. Update installation instructions if dependencies change
4. Add to the API documentation if applicable

## Project Structure

```
auth0_manager/
├── core/           # Business logic
├── ui/             # User interface
├── config/         # Configuration
├── utils/          # Utilities
└── tests/          # Test files
```

## Review Process

1. All submissions require review before merging
2. Reviewers will check:
   - Code quality and style
   - Test coverage
   - Documentation updates
   - Functionality and performance
3. Address review feedback promptly
4. Be respectful and constructive in discussions

## Security

### Reporting Security Issues

**DO NOT** open public issues for security vulnerabilities. Instead:

1. Email security concerns to: projects@xavierloo.com
2. Include "SECURITY" in the subject line
3. Provide detailed information about the vulnerability
4. Allow time for the issue to be addressed before public disclosure

### Security Best Practices

- Never commit credentials or secrets
- Use environment variables for sensitive data
- Validate all user inputs
- Keep dependencies up-to-date
- Follow Auth0 security best practices

## License

By contributing to Auth0 Manager, you agree that your contributions will be licensed under the MIT License.

## Questions?

If you have questions about contributing, please contact:
- Email: projects@xavierloo.com
- Website: [projects.xavierloo.com](https://projects.xavierloo.com)

## Acknowledgments

Thank you to all contributors who help improve Auth0 Manager!

---

**Copyright © 2025 Xavier Loo**  
This project is licensed under the MIT License.