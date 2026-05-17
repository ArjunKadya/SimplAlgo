#!/usr/bin/env python3

"""
Test Real API Authentication
Debug why we're getting sample data instead of real data
"""

import asyncio
import httpx
import sys

async def test_real_api():
    # Get credentials from .env
    env_config = {}
    with open('.env', 'r') as f:
        for line in f:
            line = line.strip()
            if line and not line.startswith('#') and '=' in line:
                key, value = line.split('=', 1)
                env_config[key] = value

    access_token = env_config.get('ZERODHA_ACCESS_TOKEN') or env_config.get('KITE_ACCESS_TOKEN')
    api_key = env_config.get('KITE_API_KEY') or env_config.get('ZERODHA_API_KEY')

    print('🔍 Testing Real Zerodha Kite API...')
    print(f'API Key: {api_key}')
    print(f'Token: {access_token[:10]}...')
    
    async with httpx.AsyncClient(verify=False) as client:
        headers = {
            'X-Kite-Version': '3',
            'Authorization': f'token {api_key}:{access_token}',
            'User-Agent': 'SimplAlgo/1.0'
        }
        
        # Test 1: Profile API (should work)
        print('\n📊 Testing Profile API...')
        try:
            response = await client.get('https://api.kite.trade/user/profile', headers=headers)
            print(f'Status: {response.status_code}')
            if response.status_code == 200:
                data = response.json()
                user_name = data.get('data', {}).get('user_name', 'Unknown')
                print(f'✅ Profile API works - User: {user_name}')
            else:
                print(f'❌ Profile API failed: {response.text[:200]}')
        except Exception as e:
            print(f'❌ Profile API error: {e}')
        
        # Test 2: Historical Data API (the failing one)
        print('\n📈 Testing Historical Data API...')
        try:
            url = 'https://api.kite.trade/instruments/historical/256265/day'
            params = {'from': '2024-08-01', 'to': '2024-08-26', 'continuous': 0, 'oi': 0}
            response = await client.get(url, params=params, headers=headers)
            print(f'Status: {response.status_code}')
            if response.status_code == 200:
                data = response.json()
                candles = data.get('data', {}).get('candles', [])
                print(f'✅ Historical API works - Got {len(candles)} candles')
                if candles:
                    print(f'First candle: {candles[0]}')
            else:
                print(f'❌ Historical API failed: {response.text[:300]}')
        except Exception as e:
            print(f'❌ Historical API error: {e}')
        
        # Test 3: Check token validity with margins
        print('\n💰 Testing Margins API...')
        try:
            response = await client.get('https://api.kite.trade/user/margins', headers=headers)
            print(f'Status: {response.status_code}')
            if response.status_code == 200:
                print('✅ Margins API works - Token is valid')
            else:
                print(f'❌ Margins API failed: {response.text[:200]}')
        except Exception as e:
            print(f'❌ Margins API error: {e}')

        # Test 4: Try different date range for historical data
        print('\n📈 Testing Historical Data with different date range...')
        try:
            url = 'https://api.kite.trade/instruments/historical/256265/day'
            params = {'from': '2024-01-01', 'to': '2024-01-31', 'continuous': 0, 'oi': 0}
            response = await client.get(url, params=params, headers=headers)
            print(f'Status: {response.status_code}')
            if response.status_code == 200:
                data = response.json()
                candles = data.get('data', {}).get('candles', [])
                print(f'✅ Historical API works with Jan 2024 - Got {len(candles)} candles')
            else:
                print(f'❌ Historical API failed: {response.text[:300]}')
        except Exception as e:
            print(f'❌ Historical API error: {e}')

if __name__ == "__main__":
    asyncio.run(test_real_api())
