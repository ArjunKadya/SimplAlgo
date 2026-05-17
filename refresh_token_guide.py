"""
Quick Token Refresh for SimplAlgo
Uses your existing API credentials to get a fresh login URL and refresh token
"""

import os
from datetime import datetime
from pathlib import Path

def get_login_url():
    """Generate login URL using your configured API key"""
    
    # Check for API key in environment files
    env_files = ['.env', 'backend/.env']
    api_key = None
    
    for env_file in env_files:
        if Path(env_file).exists():
            with open(env_file, 'r') as f:
                for line in f:
                    if line.startswith('ZERODHA_API_KEY='):
                        api_key = line.split('=')[1].strip()
                        break
        if api_key:
            break
    
    if not api_key:
        print("❌ API key not found in .env files")
        return None
    
    # Generate login URL with timestamp for freshness
    timestamp = int(datetime.now().timestamp())
    login_url = f"https://kite.trade/connect/login?api_key={api_key}&v=3&state={timestamp}"
    
    return login_url

def display_refresh_instructions():
    """Display step-by-step token refresh instructions"""
    
    print("🔑 ZERODHA TOKEN REFRESH GUIDE")
    print("=" * 50)
    
    login_url = get_login_url()
    
    if login_url:
        print(f"✅ Your API Key: Found and configured")
        print(f"🔗 Fresh Login URL: {login_url}")
        print()
        print("📋 STEP-BY-STEP INSTRUCTIONS:")
        print("1. Click or copy the login URL above")
        print("2. Enter your Zerodha User ID and Password")
        print("3. Complete TOTP (6-digit code from authenticator)")
        print("4. After successful login, you'll see a callback URL like:")
        print("   https://simplalgo.com/callback?request_token=XXXXXX&action=login&status=success")
        print("5. Copy the 'request_token' value from the URL")
        print("6. Run the token update command below")
        print()
        print("🔄 TOKEN UPDATE COMMAND:")
        print(f"   python update_token.py YOUR_REQUEST_TOKEN_HERE")
        print()
        print("💡 ALTERNATIVE - Manual Update:")
        print("   Edit your .env file and update KITE_ACCESS_TOKEN with the new token")
        print()
        print("⚡ QUICK TEST:")
        print("   python test_token_simple.py")
        
    else:
        print("❌ Could not generate login URL - API key not found")
    
    print("\n🛡️ ENHANCED PROTECTION:")
    print("After refreshing your token, the enhanced token management system will:")
    print("✅ Automatically monitor token validity every 30 minutes")
    print("✅ Send alerts before/when token expires")
    print("✅ Provide automatic recovery instructions")
    print("✅ Switch to offline mode to keep AI features running")
    print("✅ Track all token events for analysis")

def create_token_updater():
    """Create a simple token update script"""
    
    updater_script = '''"""
Token Updater for SimplAlgo
Updates the access token in environment files
"""

import sys
import hashlib
import requests
from pathlib import Path

def update_token_from_request_token(request_token):
    """Convert request token to access token and update env files"""
    
    # Read API credentials
    api_key = None
    api_secret = None
    
    env_files = ['.env', 'backend/.env']
    for env_file in env_files:
        if Path(env_file).exists():
            with open(env_file, 'r') as f:
                for line in f:
                    if line.startswith('ZERODHA_API_KEY='):
                        api_key = line.split('=')[1].strip()
                    elif line.startswith('ZERODHA_API_SECRET='):
                        api_secret = line.split('=')[1].strip()
    
    if not api_key or not api_secret:
        print("❌ API credentials not found in .env files")
        return False
    
    print(f"✅ Using API Key: {api_key}")
    
    # Generate checksum
    checksum_string = f"{api_key}{request_token}{api_secret}"
    checksum = hashlib.sha256(checksum_string.encode()).hexdigest()
    
    # Request access token
    url = "https://api.kite.trade/session/token"
    data = {
        'api_key': api_key,
        'request_token': request_token,
        'checksum': checksum
    }
    
    try:
        print("🔄 Requesting access token from Zerodha...")
        response = requests.post(url, data=data)
        
        if response.status_code == 200:
            result = response.json()
            access_token = result['data']['access_token']
            user_name = result['data']['user_name']
            user_id = result['data']['user_id']
            
            print(f"✅ Token generated successfully!")
            print(f"   User: {user_name} ({user_id})")
            print(f"   Token: {access_token[:20]}...")
            
            # Update environment files
            updated_files = []
            for env_file in env_files:
                if Path(env_file).exists():
                    update_env_file(env_file, access_token)
                    updated_files.append(env_file)
            
            print(f"✅ Updated files: {', '.join(updated_files)}")
            print(f"🎉 Token refresh complete! You can now use all trading features.")
            
            return True
            
        else:
            print(f"❌ Token generation failed: {response.text}")
            return False
            
    except Exception as e:
        print(f"❌ Error generating token: {e}")
        return False

def update_env_file(env_file, new_token):
    """Update access token in environment file"""
    
    # Read current content
    with open(env_file, 'r') as f:
        lines = f.readlines()
    
    # Update or add token line
    updated = False
    for i, line in enumerate(lines):
        if line.startswith('KITE_ACCESS_TOKEN='):
            lines[i] = f'KITE_ACCESS_TOKEN={new_token}\\n'
            updated = True
            break
    
    if not updated:
        lines.append(f'KITE_ACCESS_TOKEN={new_token}\\n')
    
    # Write back
    with open(env_file, 'w') as f:
        f.writelines(lines)

if __name__ == "__main__":
    if len(sys.argv) != 2:
        print("Usage: python update_token.py <request_token>")
        print("Example: python update_token.py H06I6Ydv95y23D2Dp7NbigFjKweGwRP7")
        sys.exit(1)
    
    request_token = sys.argv[1]
    print(f"🔄 Processing request token: {request_token}")
    
    success = update_token_from_request_token(request_token)
    
    if success:
        print("\\n🚀 Next steps:")
        print("1. Test your token: python test_token_simple.py")
        print("2. Start enhanced monitoring: python -c \\"from enhanced_token_integration import *; asyncio.run(test_token_management_integration())\\"")
    else:
        print("\\n❌ Token update failed. Please check your request token and try again.")
'''
    
    with open('update_token.py', 'w') as f:
        f.write(updater_script)
    
    print("✅ Created update_token.py script")

if __name__ == "__main__":
    display_refresh_instructions()
    create_token_updater()
    
    print(f"\n🎯 SUMMARY:")
    print(f"1. Your API credentials are already configured ✅")
    print(f"2. Use the login URL above to get a fresh token 🔗")
    print(f"3. Run: python update_token.py YOUR_REQUEST_TOKEN 🔄")
    print(f"4. Test with: python test_token_simple.py ✅")
    print(f"5. Enhanced token management will prevent future issues 🛡️")
