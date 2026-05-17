#!/usr/bin/env python3

"""
Test Real Historical Data Service
"""

import asyncio
import sys
sys.path.append('.')
from backend.services.historical_data_service import get_historical_service
from datetime import datetime, timedelta

async def test_real_data():
    print('🔍 Testing Real Historical Data Service...')
    
    service = get_historical_service()
    
    # Test with NIFTY
    print('📊 Testing NIFTY historical data...')
    
    try:
        data = await service.get_historical_data(
            instrument_token=256265,  # NIFTY
            interval='day',
            from_date=datetime(2024, 8, 1),
            to_date=datetime(2024, 8, 31),
            use_cache=False  # Force API call
        )
        
        if data:
            print(f'✅ Success! Got {len(data)} real candles')
            print(f'First candle: {data[0]}')
            print(f'Last candle: {data[-1]}')
        else:
            print('❌ No data returned')
            
    except Exception as e:
        print(f'❌ Error: {e}')

if __name__ == "__main__":
    asyncio.run(test_real_data())
