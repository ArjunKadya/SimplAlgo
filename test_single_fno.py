#!/usr/bin/env python3

"""
Test Single F&O Instrument Loading
"""

import asyncio
import sys
from datetime import datetime, timedelta

sys.path.append('.')
from backend.services.historical_data_service import get_historical_service

async def test_single_fno():
    print('🔍 Testing Single F&O Instrument Loading...')
    
    service = get_historical_service()
    
    # Test with NIFTY - using 2024 dates
    print('📊 Testing NIFTY F&O data loading...')
    
    to_date = datetime(2024, 8, 26)
    from_date = datetime(2024, 5, 28)  # 3 months back
    
    print(f'📅 Date range: {from_date.date()} to {to_date.date()}')
    
    try:
        # Test day interval first
        data = await service.get_historical_data(
            instrument_token=256265,  # NIFTY
            interval='day',
            from_date=from_date,
            to_date=to_date,
            use_cache=False  # Force API call
        )
        
        if data:
            print(f'✅ Success! Got {len(data)} real candles')
            print(f'First candle: {data[0]}')
            print(f'Last candle: {data[-1]}')
            
            # Check if it's real data (list format) or sample data (dict format)
            if isinstance(data[0], list):
                print('🎯 Real API data detected!')
            else:
                print('⚠️  Sample data detected')
        else:
            print('❌ No data returned')
            
    except Exception as e:
        print(f'❌ Error: {e}')

if __name__ == "__main__":
    asyncio.run(test_single_fno())
