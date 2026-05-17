"""
User-Friendly Token Management Utility
Simple interface for managing Zerodha tokens
"""

import asyncio
import os
import sys
from pathlib import Path
from datetime import datetime
import json

# Add backend to path
backend_path = Path(__file__).parent / "backend"
sys.path.append(str(backend_path))

class SimplAlgoTokenManager:
    """
    User-friendly interface for token management
    """
    
    def __init__(self):
        self.env_file = Path(".env")
        self.config = self.load_config()
        
    def load_config(self):
        """Load configuration from .env file"""
        config = {}
        if self.env_file.exists():
            with open(self.env_file, 'r') as f:
                for line in f:
                    line = line.strip()
                    if line and not line.startswith('#') and '=' in line:
                        key, value = line.split('=', 1)
                        config[key] = value
        return config
    
    def check_setup(self):
        """Check if API credentials are properly configured"""
        print("🔍 Checking SimplAlgo Configuration...")
        print("=" * 50)
        
        # Check API Key
        api_key = self.config.get('ZERODHA_API_KEY') or self.config.get('KITE_API_KEY')
        if api_key:
            print(f"✅ API Key: {api_key[:8]}...{api_key[-4:]} (configured)")
        else:
            print("❌ API Key: Not configured")
            return False
        
        # Check API Secret
        api_secret = self.config.get('ZERODHA_API_SECRET') or self.config.get('KITE_API_SECRET')
        if api_secret:
            print(f"✅ API Secret: {api_secret[:8]}...{api_secret[-4:]} (configured)")
        else:
            print("❌ API Secret: Not configured")
            return False
        
        # Check Access Token
        access_token = self.config.get('KITE_ACCESS_TOKEN')
        if access_token and len(access_token) > 10:
            print(f"✅ Access Token: {access_token[:8]}...{access_token[-4:]} (configured)")
            token_status = "✅ READY"
        else:
            print("⚠️ Access Token: Not configured or expired")
            token_status = "❌ NEEDS TOKEN"
        
        print(f"\n🎯 Status: {token_status}")
        return bool(api_key and api_secret)
    
    def get_login_url(self):
        """Generate login URL for token generation"""
        api_key = self.config.get('ZERODHA_API_KEY') or self.config.get('KITE_API_KEY')
        if not api_key:
            print("❌ API Key not found. Please check your .env file")
            return None
        
        timestamp = int(datetime.now().timestamp())
        login_url = f"https://kite.trade/connect/login?api_key={api_key}&v=3&state={timestamp}"
        
        print("🔗 Fresh Login URL Generated:")
        print("=" * 50)
        print(f"URL: {login_url}")
        print("\n📋 Steps to get new token:")
        print("1. Click the URL above or copy-paste into browser")
        print("2. Login with your Zerodha credentials")
        print("3. Complete TOTP (6-digit code from authenticator)")
        print("4. Copy the 'request_token' from the callback URL")
        print("5. Use the 'update_token' command with the request token")
        
        return login_url
    
    def update_token_from_request_token(self, request_token):
        """Generate access token from request token"""
        try:
            import hashlib
            
            api_key = self.config.get('ZERODHA_API_KEY') or self.config.get('KITE_API_KEY')
            api_secret = self.config.get('ZERODHA_API_SECRET') or self.config.get('KITE_API_SECRET')
            
            if not api_key or not api_secret:
                print("❌ API credentials not found in .env file")
                return False
            
            # Generate checksum
            checksum_string = f"{api_key}{request_token}{api_secret}"
            checksum = hashlib.sha256(checksum_string.encode()).hexdigest()
            
            print("🔄 Generating access token...")
            print(f"API Key: {api_key[:8]}...")
            print(f"Request Token: {request_token[:8]}...")
            
            # Make API call to generate session
            import httpx
            
            data = {
                'api_key': api_key,
                'request_token': request_token,
                'checksum': checksum
            }
            
            response = httpx.post(
                "https://api.kite.trade/session/token",
                data=data,
                headers={'X-Kite-Version': '3'}
            )
            
            if response.status_code == 200:
                session_data = response.json()
                access_token = session_data['data']['access_token']
                
                # Update .env file
                self.update_env_token(access_token)
                
                print("✅ Token generated and saved successfully!")
                print(f"Access Token: {access_token[:8]}...{access_token[-4:]}")
                print(f"User: {session_data['data'].get('user_name', 'Unknown')}")
                
                return True
            else:
                print(f"❌ Token generation failed: {response.text}")
                return False
                
        except Exception as e:
            print(f"❌ Error generating token: {e}")
            return False
    
    def update_env_token(self, new_token):
        """Update access token in .env file"""
        if not self.env_file.exists():
            print("❌ .env file not found")
            return False
        
        # Read current content
        with open(self.env_file, 'r') as f:
            lines = f.readlines()
        
        # Update or add KITE_ACCESS_TOKEN
        updated = False
        for i, line in enumerate(lines):
            if line.startswith('KITE_ACCESS_TOKEN='):
                lines[i] = f'KITE_ACCESS_TOKEN={new_token}\n'
                updated = True
                break
        
        if not updated:
            lines.append(f'KITE_ACCESS_TOKEN={new_token}\n')
        
        # Write back
        with open(self.env_file, 'w') as f:
            f.writelines(lines)
        
        print(f"✅ Token updated in {self.env_file}")
        return True
    
    def test_token(self):
        """Test if current token is working"""
        try:
            from api.kite_v3_client import initialize_kite_v3_client, get_kite_v3_client, KiteV3Config
            
            api_key = self.config.get('ZERODHA_API_KEY') or self.config.get('KITE_API_KEY')
            api_secret = self.config.get('ZERODHA_API_SECRET') or self.config.get('KITE_API_SECRET')
            access_token = self.config.get('KITE_ACCESS_TOKEN')
            
            if not all([api_key, api_secret, access_token]):
                print("❌ Missing credentials. Run 'check_setup' first.")
                return False
            
            print("🧪 Testing current token...")
            
            # Initialize client
            config = KiteV3Config(
                api_key=api_key,
                api_secret=api_secret,
                access_token=access_token
            )
            
            initialize_kite_v3_client(config)
            
            async def test_api():
                kite = get_kite_v3_client()
                try:
                    profile = await kite.get_profile()
                    if profile and profile.get('data'):
                        user_data = profile['data']
                        print("✅ Token is VALID!")
                        print(f"   User: {user_data.get('user_name', 'Unknown')}")
                        print(f"   User ID: {user_data.get('user_id', 'Unknown')}")
                        print(f"   Broker: {user_data.get('broker', 'Unknown')}")
                        return True
                    else:
                        print("❌ Token response invalid")
                        return False
                except Exception as e:
                    error_msg = str(e).lower()
                    if any(word in error_msg for word in ['token', 'auth', '401', '403', 'unauthorized']):
                        print(f"🚨 Token is EXPIRED/INVALID: {e}")
                    else:
                        print(f"⚠️ API Error: {e}")
                    return False
            
            return asyncio.run(test_api())
            
        except Exception as e:
            print(f"❌ Test failed: {e}")
            return False
    
    def setup_enhanced_monitoring(self):
        """Setup enhanced token monitoring"""
        try:
            from services.enhanced_token_manager import get_enhanced_token_manager, TokenExpiryConfig, NotificationChannel
            
            async def setup_monitoring():
                print("🔧 Setting up Enhanced Token Monitoring...")
                
                config = TokenExpiryConfig(
                    check_interval_minutes=30,
                    notification_channels=[
                        NotificationChannel.CONSOLE,
                        NotificationChannel.FILE
                    ],
                    fallback_to_offline_mode=True
                )
                
                token_manager = await get_enhanced_token_manager(config)
                
                print("✅ Enhanced monitoring configured!")
                print("📊 Features enabled:")
                print("   - Automatic token validation every 30 minutes")
                print("   - Console and file notifications")
                print("   - Offline mode fallback")
                print("   - Comprehensive logging")
                
                # Test initial validation
                validation = await token_manager.validate_token()
                print(f"\n🔍 Initial validation: {validation.status.value}")
                print(f"   Message: {validation.message}")
                
                return token_manager
            
            return asyncio.run(setup_monitoring())
            
        except Exception as e:
            print(f"❌ Enhanced monitoring setup failed: {e}")
            return None

def main():
    """Main CLI interface"""
    print("🚀 SimplAlgo Token Manager")
    print("=" * 50)
    
    manager = SimplAlgoTokenManager()
    
    if len(sys.argv) < 2:
        print("📋 Available commands:")
        print("  python token_manager.py check          - Check current setup")
        print("  python token_manager.py login          - Get login URL")
        print("  python token_manager.py update TOKEN   - Update with request token")
        print("  python token_manager.py test           - Test current token")
        print("  python token_manager.py monitor        - Setup enhanced monitoring")
        print("  python token_manager.py status         - Full status report")
        return
    
    command = sys.argv[1].lower()
    
    if command == "check":
        manager.check_setup()
        
    elif command == "login":
        manager.get_login_url()
        
    elif command == "update":
        if len(sys.argv) < 3:
            print("❌ Usage: python token_manager.py update REQUEST_TOKEN")
            return
        request_token = sys.argv[2]
        manager.update_token_from_request_token(request_token)
        
    elif command == "test":
        manager.test_token()
        
    elif command == "monitor":
        manager.setup_enhanced_monitoring()
        
    elif command == "status":
        print("📊 Full Status Report")
        print("=" * 30)
        manager.check_setup()
        print("\n🧪 Token Test:")
        if manager.test_token():
            print("\n🔧 Enhanced Monitoring:")
            manager.setup_enhanced_monitoring()
        
    else:
        print(f"❌ Unknown command: {command}")

if __name__ == "__main__":
    main()
