#!/usr/bin/env python3

"""
Test F&O Authentication Issue
"""

import asyncio
import sys
sys.path.append('.')
from backend.services.historical_data_service import get_historical_service
from datetime import datetime, timedelta

async def test_fno_auth():
    print('🔍 Testing F&O Authentication Issue...')
    
    service = get_historical_service()
    
    # Test the exact same parameters that F&O loader is using
    end_date = datetime.now()
    start_date = end_date - timedelta(days=90)  # 3 months like F&O loader
    
    print(f'📅 Testing date range: {start_date.date()} to {end_date.date()}')
    
    # Test with NIFTY (same as F&O loader)
    print('📊 Testing NIFTY with F&O loader parameters...')
    
    try:
        data = await service.get_historical_data(
            instrument_token=256265,  # NIFTY
            interval='day',
            from_date=start_date,
            to_date=end_date,
            use_cache=False  # Force API call like F&O loader
        )
        
        if data:
            print(f'✅ Success! Got {len(data)} candles')
            # Check if it's real data or sample data
            if isinstance(data[0], dict) and 'timestamp' in data[0]:
                print('📊 Data type: Sample data (dict format)')
            else:
                print('📊 Data type: Real API data (list format)')
            print(f'First candle: {data[0]}')
        else:
            print('❌ No data returned')
            
    except Exception as e:
        print(f'❌ Error: {e}')
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    asyncio.run(test_fno_auth())
