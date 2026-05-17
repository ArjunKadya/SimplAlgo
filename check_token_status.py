#!/usr/bin/env python3

import os
import sys
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

def check_token_status():
    """Check current token configuration"""
    print("=" * 50)
    print("ZERODHA TOKEN STATUS CHECK")
    print("=" * 50)
    
    # Check API credentials
    api_key = os.getenv('KITE_API_KEY') or os.getenv('ZERODHA_API_KEY')
    api_secret = os.getenv('KITE_API_SECRET') or os.getenv('ZERODHA_API_SECRET')
    access_token = os.getenv('KITE_ACCESS_TOKEN')
    
    print(f"API Key: {'✅ Set' if api_key else '❌ Not Set'}")
    if api_key:
        print(f"  Value: {api_key[:10]}...")
    
    print(f"API Secret: {'✅ Set' if api_secret else '❌ Not Set'}")
    if api_secret:
        print(f"  Value: {api_secret[:10]}...")
    
    print(f"Access Token: {'✅ Set' if access_token else '❌ Not Set'}")
    if access_token:
        print(f"  Value: {access_token[:15]}...")
        print(f"  Length: {len(access_token)} characters")
    
    print("\n" + "=" * 50)
    print("RECOMMENDATIONS:")
    print("=" * 50)
    
    if not access_token:
        print("❌ No access token found!")
        print("   You need to generate a new access token from Zerodha Kite.")
    else:
        print("⚠️  Access token exists but may be expired.")
        print("   Current 403 errors suggest token needs refresh.")
    
    print("\nTo refresh token:")
    print("1. Visit: https://kite.zerodha.com/connect/login")
    print("2. Login with your Zerodha credentials")
    print("3. Allow app access")
    print("4. Copy the 'request_token' from callback URL")
    print("5. Use the token refresh utility in the system")

if __name__ == "__main__":
    check_token_status()
