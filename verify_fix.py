#!/usr/bin/env python3
"""Verify the Entry widget fix"""

import sys
import os

# Add current directory to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

def verify_entry_fix():
    """Check if Entry widgets have been fixed"""
    print("Verifying Entry widget fix...")
    
    with open('ui/main_window_pro.py', 'r') as f:
        content = f.read()
    
    # Check for conflicting font parameters
    import re
    pattern = r'tk\.Entry\([^)]*font=FONTS\[[^\]]+\][^)]*\*\*STYLES\[\'entry\'\]'
    
    matches = re.findall(pattern, content)
    
    if matches:
        print("❌ Found Entry widgets with conflicting font parameters:")
        for match in matches:
            print(f"  - {match[:50]}...")
        return False
    else:
        print("✅ All Entry widgets have been fixed!")
        
        # Count Entry widgets
        entry_count = content.count('tk.Entry(')
        print(f"  - Found {entry_count} Entry widgets")
        
        # Check that STYLES['entry'] is still being used
        styles_entry_count = content.count("**STYLES['entry']")
        print(f"  - {styles_entry_count} Entry widgets use STYLES['entry']")
        
        return True

def check_imports():
    """Check if imports work"""
    print("\nChecking imports...")
    
    try:
        from ui.styles import STYLES, FONTS, COLORS
        print("✅ Styles imported successfully")
        
        # Check entry style
        if 'font' in STYLES.get('entry', {}):
            print(f"  - Entry style has font: {STYLES['entry']['font']}")
        
        return True
    except ImportError as e:
        print(f"❌ Import failed: {e}")
        return False

def main():
    """Run verification"""
    print("=" * 60)
    print("Auth0 Manager - Entry Widget Fix Verification")
    print("=" * 60)
    
    success = True
    
    # Verify Entry fix
    if not verify_entry_fix():
        success = False
    
    # Check imports
    if not check_imports():
        success = False
    
    print("\n" + "=" * 60)
    if success:
        print("✅ All checks passed! The Entry widget issue is fixed.")
        print("\nYou can now run: python run.py")
    else:
        print("❌ Some checks failed. Please review the issues above.")
    print("=" * 60)

if __name__ == "__main__":
    main()