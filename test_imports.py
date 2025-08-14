#!/usr/bin/env python3
"""Test script to verify all imports and core functionality"""

import sys
import os

# Add current directory to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

def test_imports():
    """Test all critical imports"""
    print("Testing Auth0 Manager imports...\n")
    
    # Test config imports
    try:
        from config import ConfigManager, Settings
        print("✓ Config module: ConfigManager, Settings")
    except ImportError as e:
        print(f"✗ Config module failed: {e}")
        return False
    
    # Test core imports
    try:
        from core import Auth0Client
        from core.models import User, Organization, QueryBuilder
        print("✓ Core module: Auth0Client, User, Organization, QueryBuilder")
    except ImportError as e:
        print(f"✗ Core module failed: {e}")
        return False
    
    # Test utils imports
    try:
        from utils.export import ExportManager
        from utils.validators import Validators
        print("✓ Utils module: ExportManager, Validators")
    except ImportError as e:
        print(f"✗ Utils module failed: {e}")
        return False
    
    # Test rate limiting config
    try:
        from config.rate_limits import AUTH0_RATE_LIMITS
        print("✓ Rate limits configuration loaded")
        print(f"  - Free tier: {AUTH0_RATE_LIMITS['free']['requests_per_second']} req/s")
        print(f"  - Paid tier: {AUTH0_RATE_LIMITS['paid']['requests_per_second']} req/s")
    except ImportError as e:
        print(f"✗ Rate limits config failed: {e}")
        return False
    
    print("\n✅ All core imports successful!")
    return True

def test_auth_client():
    """Test Auth0Client initialization"""
    print("\nTesting Auth0Client initialization...")
    
    try:
        from core import Auth0Client
        
        # Test with dummy credentials
        client = Auth0Client(
            domain="test.auth0.com",
            client_id="test_client_id",
            client_secret="test_secret"
        )
        
        print("✓ Auth0Client created successfully")
        print(f"  - Domain: {client.domain}")
        print(f"  - Rate limit tier: {client.rate_limit_tier}")
        print(f"  - Cache enabled: {hasattr(client, '_cache')}")
        print(f"  - Request tracking enabled: {hasattr(client, 'request_history')}")
        
        # Test rate limit check
        can_proceed, message = client.can_make_requests(10)
        print(f"  - Rate limit check: {message}")
        
    except Exception as e:
        print(f"✗ Auth0Client test failed: {e}")
        return False
    
    print("\n✅ Auth0Client initialization successful!")
    return True

def main():
    """Run all tests"""
    print("=" * 60)
    print("Auth0 Manager Professional - Import Test")
    print("=" * 60)
    
    # Test imports
    if not test_imports():
        print("\n❌ Import test failed!")
        sys.exit(1)
    
    # Test Auth0Client
    if not test_auth_client():
        print("\n❌ Auth0Client test failed!")
        sys.exit(1)
    
    print("\n" + "=" * 60)
    print("✅ All tests passed! Application structure is correct.")
    print("=" * 60)
    print("\nNote: GUI components require tkinter which is not available")
    print("in this environment but would work on a desktop system.")

if __name__ == "__main__":
    main()