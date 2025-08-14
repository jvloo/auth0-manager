"""
Setup script for Auth0 Manager

Author: Xavier Loo
Email: projects@xavierloo.com
Website: projects.xavierloo.com
Copyright (c) 2025 Xavier Loo
License: MIT
"""

from setuptools import setup, find_packages
from pathlib import Path

# Read README
readme_file = Path(__file__).parent / "README.md"
long_description = ""
if readme_file.exists():
    long_description = readme_file.read_text(encoding="utf-8")

setup(
    name="auth0-manager",
    version="1.0.0",
    author="Xavier Loo",
    author_email="projects@xavierloo.com",
    description="A comprehensive GUI application for managing Auth0 users and organizations",
    long_description=long_description,
    long_description_content_type="text/markdown",
    url="https://projects.xavierloo.com",
    packages=find_packages(),
    classifiers=[
        "Development Status :: 4 - Beta",
        "Intended Audience :: System Administrators",
        "Intended Audience :: Developers",
        "Topic :: System :: Systems Administration",
        "Topic :: Software Development :: Libraries :: Python Modules",
        "License :: OSI Approved :: MIT License",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.8",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "Operating System :: OS Independent",
    ],
    python_requires=">=3.8",
    install_requires=[
        "requests>=2.31.0",
    ],
    extras_require={
        "secure": [
            "cryptography>=41.0.0",
            "keyring>=24.0.0",
        ],
        "dev": [
            "pytest>=7.4.0",
            "pytest-cov>=4.1.0",
            "black>=23.0.0",
            "flake8>=6.0.0",
            "mypy>=1.5.0",
        ],
        "docs": [
            "sphinx>=7.0.0",
            "sphinx-rtd-theme>=1.3.0",
        ],
    },
    entry_points={
        "console_scripts": [
            "auth0-manager=auth0_manager.__main__:main",
        ],
    },
    include_package_data=True,
    package_data={
        "auth0_manager": ["assets/*"],
    },
    zip_safe=False,
)