"""
Simple token validation test
"""
import asyncio
import sys
import os
from pathlib import Path

# Add backend to path
backend_path = Path(__file__).parent / "backend"
sys.path.append(str(backend_path))

from api.kite_v3_client import get_kite_v3_client, initialize_kite_v3_client, KiteV3Config
from config.zerodha_config import ZerodhaConfig

async def test_current_token():
    try:
        config = ZerodhaConfig()
        print(f'API Key configured: {bool(config.API_KEY)}')
        print(f'Access Token configured: {bool(config.ACCESS_TOKEN)}')
        
        if config.API_KEY and config.ACCESS_TOKEN:
            kite_config = KiteV3Config(
                api_key=config.API_KEY,
                api_secret=config.API_SECRET,
                access_token=config.ACCESS_TOKEN
            )
            
            initialize_kite_v3_client(kite_config)
            kite = get_kite_v3_client()
            
            print('Testing token with profile API...')
            try:
                profile = await kite.get_profile()
                if profile and profile.get('data'):
                    user_name = profile["data"].get("user_name", "Unknown")
                    user_id = profile["data"].get("user_id", "Unknown")
                    broker = profile["data"].get("broker", "Unknown")
                    
                    print(f'Token is VALID - User: {user_name}')
                    print(f'   User ID: {user_id}')
                    print(f'   Broker: {broker}')
                    return True
                else:
                    print('Token response invalid')
                    return False
            except Exception as e:
                error_msg = str(e).lower()
                if any(word in error_msg for word in ['token', 'auth', '401', '403', 'unauthorized']):
                    print(f'Token is EXPIRED/INVALID: {e}')
                    return False
                else:
                    print(f'API Error (may not be token-related): {e}')
                    return False
        else:
            print('API credentials not configured in environment')
            return False
            
    except Exception as e:
        print(f'Test failed: {e}')
        return False

if __name__ == "__main__":
    result = asyncio.run(test_current_token())
    if result:
        print("\nToken validation: PASSED")
    else:
        print("\nToken validation: FAILED - Enhanced token management will help!")
