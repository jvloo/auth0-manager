"""
Auth0 Manager - A comprehensive GUI application for managing Auth0 users and organizations

Author: Xavier Loo
Email: projects@xavierloo.com
Website: projects.xavierloo.com
Copyright (c) 2025 Xavier Loo
License: MIT
"""

__version__ = "1.0.0"
__author__ = "Xavier Loo"
__email__ = "projects@xavierloo.com"
__website__ = "projects.xavierloo.com"
__copyright__ = "Copyright (c) 2025 Xavier Loo"
__license__ = "MIT"

from core.auth_manager import Auth0Client
from ui.main_window import Auth0ManagerApp

__all__ = ['Auth0Client', 'Auth0ManagerApp']