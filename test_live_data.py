#!/usr/bin/env python3

"""
Live Data Tester
Test the newly enabled live data functionality
"""

import asyncio
import logging
import sys
from datetime import datetime, timedelta

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Import services
from backend.services.smart_data_service import SmartDataService

async def test_live_data():
    """Test live data functionality"""
    
    logger.info("=" * 60)
    logger.info("LIVE DATA FUNCTIONALITY TEST")
    logger.info("=" * 60)
    
    # Initialize Smart Data Service
    smart_service = SmartDataService()
    
    # Test instruments
    test_instruments = [
        ("NIFTY", 256265),
        ("BANKNIFTY", 260105),
        ("RELIANCE", 738561)
    ]
    
    # Test intervals
    intervals = ["day", "hour", "5minute"]
    
    for symbol, token in test_instruments:
        logger.info(f"\n🔍 Testing {symbol} (Token: {token})")
        logger.info("-" * 40)
        
        for interval in intervals:
            try:
                # Test with force_live=True to trigger live API
                data, quality = await smart_service.get_smart_historical_data(
                    instrument_token=token,
                    symbol=symbol,
                    interval=interval,
                    days=1,  # Just get recent data
                    force_live=True
                )
                
                if data:
                    latest = data[-1]
                    logger.info(f"✅ {interval:8}: {len(data):3} records | Latest: {latest['close']:8.2f} | Source: {quality.source.value}")
                else:
                    logger.warning(f"⚠️ {interval:8}: No data returned")
                    
            except Exception as e:
                logger.error(f"❌ {interval:8}: Error - {e}")
        
        # Small delay between instruments
        await asyncio.sleep(1)
    
    logger.info(f"\n🎉 Live data test complete!")

async def test_market_session():
    """Test market session detection"""
    
    logger.info("\n📅 MARKET SESSION TEST")
    logger.info("-" * 30)
    
    smart_service = SmartDataService()
    session = smart_service.get_current_market_session()
    
    logger.info(f"Current session: {session.value}")
    
    # Test different times
    test_times = [
        ("09:00", "Pre-market"),
        ("10:30", "Live trading"),
        ("15:45", "After hours"),
        ("20:00", "Evening")
    ]
    
    for time_str, description in test_times:
        # This is just informational since we can't change system time
        logger.info(f"{time_str} - {description}")

if __name__ == "__main__":
    asyncio.run(test_live_data())
    asyncio.run(test_market_session())
