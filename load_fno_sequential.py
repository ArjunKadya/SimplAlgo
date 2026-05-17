#!/usr/bin/env python3

"""
Sequential F&O Data Loader
Load F&O data one instrument at a time to avoid API rate limits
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

sys.path.append('.')
from backend.services.historical_data_service import get_historical_service

# Key F&O Instruments (reduced list for faster testing)
KEY_FNO_INSTRUMENTS = {
    # Index Futures (Most important)
    "NIFTY": 256265,
    "BANKNIFTY": 260105,
    "FINNIFTY": 257801,
    
    # Top F&O Stocks
    "RELIANCE": 738561,
    "TCS": 2953217,
    "HDFCBANK": 341249,
    "INFY": 408065,
    "ITC": 424961,
}

# F&O Intervals
FNO_INTERVALS = ["day", "hour"]  # Start with just day and hour

async def load_fno_sequential():
    """Load F&O data sequentially to avoid rate limits"""
    
    logger.info("=" * 60)
    logger.info("🎯 SEQUENTIAL F&O DATA LOADER")
    logger.info("=" * 60)
    
    service = get_historical_service()
    
    # Use 2024 dates
    to_date = datetime(2024, 8, 26)
    from_date = datetime(2024, 5, 28)  # 3 months
    
    logger.info(f"📅 Date range: {from_date.date()} to {to_date.date()}")
    logger.info(f"📊 Instruments: {len(KEY_FNO_INSTRUMENTS)}")
    logger.info(f"⏱️  Intervals: {FNO_INTERVALS}")
    
    total_tasks = len(KEY_FNO_INSTRUMENTS) * len(FNO_INTERVALS)
    completed = 0
    successful = 0
    failed = 0
    
    logger.info(f"🎯 Total tasks: {total_tasks}")
    logger.info("-" * 60)
    
    for symbol, token in KEY_FNO_INSTRUMENTS.items():
        logger.info(f"\n📈 Processing {symbol} ({token})...")
        
        for interval in FNO_INTERVALS:
            completed += 1
            
            try:
                logger.info(f"   🔄 Loading {interval} data...")
                
                data = await service.get_historical_data(
                    instrument_token=token,
                    interval=interval,
                    from_date=from_date,
                    to_date=to_date,
                    use_cache=False  # Force fresh load
                )
                
                if data and len(data) > 0:
                    # Check if it's real data (list format) or sample data (dict format)
                    if isinstance(data[0], list):
                        logger.info(f"   ✅ {interval}: {len(data)} real candles")
                        successful += 1
                    else:
                        logger.info(f"   ⚠️  {interval}: {len(data)} sample candles")
                        failed += 1
                else:
                    logger.info(f"   ❌ {interval}: No data")
                    failed += 1
                    
                # Progress
                progress = (completed / total_tasks) * 100
                logger.info(f"   📊 Progress: {progress:.1f}% ({completed}/{total_tasks})")
                
                # Small delay between API calls
                await asyncio.sleep(1)
                
            except Exception as e:
                logger.error(f"   ❌ {interval}: Error - {str(e)}")
                failed += 1
        
        # Longer delay between instruments
        if symbol != list(KEY_FNO_INSTRUMENTS.keys())[-1]:  # Not the last one
            logger.info("   ⏳ Cooling down for 3 seconds...")
            await asyncio.sleep(3)
    
    # Final summary
    logger.info("\n" + "=" * 60)
    logger.info("🎉 SEQUENTIAL F&O LOADING COMPLETE!")
    logger.info("=" * 60)
    logger.info(f"✅ Successful: {successful}")
    logger.info(f"❌ Failed: {failed}")
    logger.info(f"📈 Success rate: {(successful/(successful+failed))*100:.1f}%")

if __name__ == "__main__":
    asyncio.run(load_fno_sequential())
