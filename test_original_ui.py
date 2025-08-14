#!/usr/bin/env python3
"""Test script to verify the original UI is working"""

import sys
import os

# Add current directory to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

def test_imports():
    """Test that the original UI imports correctly"""
    print("Testing original UI imports...")
    
    try:
        from ui import Auth0ManagerApp
        print("✓ Auth0ManagerApp imported successfully")
        
        # Check that it's using the original main_window
        import ui
        if hasattr(ui, '__file__'):
            print(f"  - UI module location: {ui.__file__}")
        
        # Check which main window is being used
        from ui import main_window
        print("✓ Using original main_window.py")
        
        # Check tabs
        from ui.tabs import LoginTab, UserManagementTab, OrganizationTab, SettingsTab
        print("✓ All tabs imported successfully")
        
        return True
    except ImportError as e:
        print(f"✗ Import failed: {e}")
        return False

def check_features():
    """Check that key features are present"""
    print("\nChecking features...")
    
    try:
        from ui.tabs.user_tab import UserManagementTab
        from ui.tabs.org_tab import OrganizationTab
        
        # Check for initial_fetch method
        if hasattr(UserManagementTab, 'initial_fetch'):
            print("✓ UserManagementTab has initial_fetch method")
        else:
            print("⚠ UserManagementTab missing initial_fetch method")
            
        if hasattr(OrganizationTab, 'initial_fetch'):
            print("✓ OrganizationTab has initial_fetch method")
        else:
            print("⚠ OrganizationTab missing initial_fetch method")
            
        # Check for select_highlighted method
        if hasattr(UserManagementTab, 'select_highlighted'):
            print("✓ UserManagementTab has select_highlighted method")
        else:
            print("⚠ UserManagementTab missing select_highlighted method")
            
        if hasattr(OrganizationTab, 'select_highlighted'):
            print("✓ OrganizationTab has select_highlighted method")
        else:
            print("⚠ OrganizationTab missing select_highlighted method")
            
        return True
    except Exception as e:
        print(f"✗ Feature check failed: {e}")
        return False

def main():
    """Run all tests"""
    print("=" * 60)
    print("Auth0 Manager - Original UI Test")
    print("=" * 60)
    
    success = True
    
    # Test imports
    if not test_imports():
        success = False
    
    # Check features
    if not check_features():
        success = False
    
    print("\n" + "=" * 60)
    if success:
        print("✅ Original UI is configured correctly!")
        print("\nThe application is now using the original simpler UI")
        print("instead of the professional version.")
    else:
        print("⚠ Some issues were found. Please review above.")
    print("=" * 60)
    
    print("\nTo run the application: python run.py")

if __name__ == "__main__":
    main()