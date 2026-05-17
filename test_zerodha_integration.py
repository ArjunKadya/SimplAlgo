"""
Test script for Zerodha API integration
"""
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from backend.config.zerodha_config import zerodha_config
from backend.api.zerodha_client import create_zerodha_client

def test_zerodha_config():
    """Test Zerodha configuration"""
    print("=== Testing Zerodha Configuration ===")
    
    # Test config validation
    status = zerodha_config.validate_config()
    print(f"Config valid: {status['valid']}")
    
    if status['errors']:
        print("Errors:")
        for error in status['errors']:
            print(f"  - {error}")
    
    if status['warnings']:
        print("Warnings:")
        for warning in status['warnings']:
            print(f"  - {warning}")
    
    print(f"API Secret: {zerodha_config.API_SECRET[:10]}***")
    print(f"Client ID: {zerodha_config.CLIENT_ID}")
    print(f"Redirect URL: {zerodha_config.REDIRECT_URL}")
    print(f"Postback URL: {zerodha_config.POSTBACK_URL}")
    
    return status['valid']

def test_zerodha_client():
    """Test Zerodha client creation"""
    print("\n=== Testing Zerodha Client ===")
    
    try:
        # Create client (without access token)
        client = create_zerodha_client()
        print("✓ Client created successfully")
        
        # Test login URL generation
        if zerodha_config.API_KEY:
            login_url = zerodha_config.get_login_url()
            print(f"✓ Login URL: {login_url}")
        else:
            print("⚠ API_KEY not set - cannot generate login URL")
        
        return True
        
    except Exception as e:
        print(f"✗ Error creating client: {e}")
        return False

def main():
    """Run all tests"""
    print("SimplAlgo Zerodha API Integration Test")
    print("=" * 50)
    
    # Test configuration
    config_ok = test_zerodha_config()
    
    # Test client
    client_ok = test_zerodha_client()
    
    print("\n" + "=" * 50)
    if config_ok and client_ok:
        print("✓ All tests passed! Zerodha integration is ready.")
        print("\nNext steps:")
        print("1. Get your API_KEY from Zerodha after app approval")
        print("2. Set ZERODHA_API_KEY environment variable")
        print("3. Start the backend server: python backend/main.py")
        print("4. Visit http://localhost:8000/zerodha/login to test authentication")
    else:
        print("✗ Some tests failed. Please check the configuration.")

if __name__ == "__main__":
    main()
