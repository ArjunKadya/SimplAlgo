"""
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
        print("API credentials not found in .env files")
        return False
    
    print(f"Using API Key: {api_key}")
    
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
        print("Requesting access token from Zerodha...")
        response = requests.post(url, data=data)
        
        if response.status_code == 200:
            result = response.json()
            access_token = result['data']['access_token']
            user_name = result['data']['user_name']
            user_id = result['data']['user_id']
            
            print(f"Token generated successfully!")
            print(f"   User: {user_name} ({user_id})")
            print(f"   Token: {access_token[:20]}...")
            
            # Update environment files
            updated_files = []
            for env_file in env_files:
                if Path(env_file).exists():
                    update_env_file(env_file, access_token)
                    updated_files.append(env_file)
            
            print(f"Updated files: {', '.join(updated_files)}")
            print(f"Token refresh complete! You can now use all trading features.")
            
            return True
            
        else:
            print(f"Token generation failed: {response.text}")
            return False
            
    except Exception as e:
        print(f"Error generating token: {e}")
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
            lines[i] = f'KITE_ACCESS_TOKEN={new_token}\n'
            updated = True
            break
    
    if not updated:
        lines.append(f'KITE_ACCESS_TOKEN={new_token}\n')
    
    # Write back
    with open(env_file, 'w') as f:
        f.writelines(lines)

if __name__ == "__main__":
    if len(sys.argv) != 2:
        print("Usage: python update_token.py <request_token>")
        print("Example: python update_token.py H06I6Ydv95y23D2Dp7NbigFjKweGwRP7")
        sys.exit(1)
    
    request_token = sys.argv[1]
    print(f"Processing request token: {request_token}")
    
    success = update_token_from_request_token(request_token)
    
    if success:
        print("\nNext steps:")
        print("1. Test your token: python test_token_simple.py")
        print("2. Start using enhanced token management")
    else:
        print("\nToken update failed. Please check your request token and try again.")
